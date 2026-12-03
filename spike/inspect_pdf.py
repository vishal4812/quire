#!/usr/bin/env python3
"""Independent inspection of an interior PDF against LAYOUT_SPEC and the acceptance expectations.

    python3 spike/inspect_pdf.py BOOK.pdf [MANUSCRIPT.docx] [EXPECTED.json] [--json]

It knows nothing about the engine that made the PDF. It reads only the PDF (pdfplumber, pypdf, pdffonts), the source
DOCX (python-docx) and expected.json. It is the starting point of the Milestone 3 QA checker.
Some checks are heuristics on extracted text positions; they are marked "heuristic" in the output.
"""
import json
import re
import subprocess
import sys
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

import pdfplumber
from docx import Document
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parent.parent
PT = 72
W, H = 432, 648
INNER, OUTER, TOP, BOTTOM = 0.875 * PT, 0.625 * PT, 0.75 * PT, 0.875 * PT
MEASURE = W - INNER - OUTER                    # 324 pt
EM = 10.5
HEAD_ZONE = TOP - 4                            # anything above this is the running-head line
FOOT_ZONE = H - BOTTOM + 8                     # anything below this is the drop-folio line
ROMAN = re.compile(r"^(?=[ivxlc]+$)c{0,3}(xc|xl|l?x{0,3})(ix|iv|v?i{0,3})$")


def norm(s: str) -> str:
    """Compare text independent of spacing, case, ligatures, hyphenation and punctuation."""
    s = unicodedata.normalize("NFKC", s).lower()
    return "".join(c for c in s if c.isalnum())


def roman_value(s: str) -> int:
    vals = {"i": 1, "v": 5, "x": 10, "l": 50, "c": 100}
    total = 0
    for a, b in zip(s, s[1:] + " "):
        v = vals[a]
        total += -v if b != " " and vals.get(b, 0) > v else v
    return total


def folio_value(tok: str):
    tok = tok.strip()
    if tok.isdigit():
        return ("arabic", int(tok))
    if ROMAN.match(tok):
        return ("roman", roman_value(tok))
    return None


class Page:
    def __init__(self, n, page):
        self.n = n                                # physical page number, 1-based
        self.recto = n % 2 == 1
        self.width, self.height = float(page.width), float(page.height)
        self.chars = page.chars
        lines = page.extract_text_lines(x_tolerance=1.2, y_tolerance=5)     # 5 pt keeps raised superscripts on their line
        self.head = [l for l in lines if l["bottom"] < HEAD_ZONE]
        self.foot = [l for l in lines if l["top"] > FOOT_ZONE]
        self.body = [l for l in lines if l not in self.head and l not in self.foot]
        self.head_text = " ".join(l["text"] for l in self.head)
        self.body_text = " ".join(l["text"] for l in self.body)
        self.blank = not self.chars
        self.folio = None
        self.folio_place = None
        if self.head:
            toks = self.head_text.split()
            cand = toks[0] if not self.recto else toks[-1]
            if folio_value(cand):
                self.folio, self.folio_place = folio_value(cand), "head"
        elif self.foot and len(self.foot) == 1 and folio_value(self.foot[0]["text"]):
            self.folio, self.folio_place = folio_value(self.foot[0]["text"]), "foot"
            mid = (self.foot[0]["x0"] + self.foot[0]["x1"]) / 2
            self.foot_centred = abs(mid - (self.text_left + MEASURE / 2)) < 3     # centred on the text block

    @property
    def text_left(self):
        return INNER if self.recto else OUTER


def docx_paragraphs(path):
    doc = Document(path)
    return [(p.style.name, p.text) for p in doc.paragraphs]


def inspect(pdf_path: Path, docx_path: Path, exp_path: Path) -> dict:
    exp = json.loads(exp_path.read_text())
    res = {"pdf": str(pdf_path), "checks": [], "metrics": {}}

    def check(rule, ok, detail="", heuristic=False):
        res["checks"].append({"rule": rule, "ok": bool(ok), "detail": detail, "heuristic": heuristic})

    pdf = pdfplumber.open(pdf_path)
    pages = [Page(i + 1, p) for i, p in enumerate(pdf.pages)]
    N = len(pages)
    res["metrics"]["pages"] = N

    # G1 page size, B4 even count
    bad = [p.n for p in pages if abs(p.width - W) > 0.01 or abs(p.height - H) > 0.01]
    check("G1 page size 432×648 pt", not bad, f"wrong size: {bad[:5]}" if bad else f"{N} pages")
    check("B4 even page count", N % 2 == 0, f"{N} pages")

    # B3 consecutive blank pages
    runs, run = [], 0
    for p in pages:
        if p.blank:
            run += 1
        else:
            if run:
                runs.append(run)
            run = 0
    trailing = run
    check("B3 at most 4 consecutive blank pages (10 at the end)", max(runs or [0]) <= 4 and trailing <= 10,
          f"longest inner run {max(runs or [0])}, trailing {trailing}")
    res["metrics"]["blank_pages"] = sum(p.blank for p in pages)

    # The contents: from the page titled "Contents" through its continuation pages (headed "Contents")
    cpages = []
    for p in pages:
        if (p.body and norm(p.body[0]["text"]) == "contents") or (cpages and "contents" in norm(p.head_text) and p.n == cpages[-1].n + 1):
            cpages.append(p)

    # Openings: no running head, a centred drop folio, and the title in the first lines of the body
    def opening_for(title, start=0, display=False):
        key = norm(title)
        for p in pages[start:]:
            if p.blank or p.head or p in cpages:
                continue
            if display != (p.folio_place is None):
                continue
            if key in norm(" ".join(l["text"] for l in p.body[:4])):
                return p
        return None

    found, after = {}, 0
    for sec in exp["front_matter_sections"]:
        p = opening_for(sec, after)
        found[("front", sec)] = p
    for part in exp["parts"]:
        p = opening_for(part["title"], after, display=True)
        found[("part", part["title"])] = p
        after = p.n if p else after
        for idx in part["chapters"]:
            ch = exp["chapters"][idx - 1]
            p = opening_for(ch["title"][:60], after)
            found[("chapter", idx)] = p
            after = p.n if p else after
    for sec in exp["back_matter_sections"]:
        p = opening_for(sec, after)
        found[("back", sec)] = p
        after = p.n if p else after
    missing = [k for k, v in found.items() if v is None]
    check("Structure: every part, chapter and section opening found", not missing, f"missing {missing[:4]}" if missing else f"{len(found)} openings")
    openings = {k: v for k, v in found.items() if v}
    not_recto = [f"{k[0]} {k[1]} on p{v.n}" for k, v in openings.items() if not v.recto]
    check("S1–S4 openings and part pages on rectos", not not_recto, "; ".join(not_recto[:4]) or "all on rectos")
    check("H3 no running head on opening pages", all(not v.head for v in openings.values()))
    chap_pages = [v for k, v in openings.items() if k[0] in ("chapter", "front", "back")]
    check("F1 drop folio centred on opening pages", all(v.folio_place == "foot" and getattr(v, "foot_centred", False) for v in chap_pages),
          f"{sum(v.folio_place == 'foot' for v in chap_pages)}/{len(chap_pages)} have a centred drop folio")
    parts_pages = [v for k, v in openings.items() if k[0] == "part"]
    check("H3/F1 part pages carry no head or folio", all(not v.head and not v.foot for v in parts_pages))

    # Blank page after a part page (S2) and the intentional blank page (S5)
    s2 = [pages[v.n].blank if v.n < N else False for v in parts_pages]
    check("S2 blank verso after each part page", all(s2), f"{sum(s2)}/{len(s2)}")
    if exp.get("intentional_blank_after") == ["Copyright"]:
        cp = next((p for p in pages if "releasedunderthemitlicence" in norm(p.body_text)), None)
        ok = cp is not None and not cp.recto and cp.n + 2 <= N and pages[cp.n].blank and pages[cp.n + 1].blank
        check("S5 intentional blank page after the copyright verso (blank recto + blank verso)", ok, f"copyright on p{cp.n if cp else '?'}")

    # Folios: roman from i in front matter, arabic from 1 on a recto; odd numbers on rectos
    folios = [(p.n, p.folio) for p in pages if p.folio]
    roman = [(n, v) for n, (kind, v) in folios if kind == "roman"]
    arabic = [(n, v) for n, (kind, v) in folios if kind == "arabic"]
    check("F2 roman folios equal the physical page in front matter", all(n == v for n, v in roman), f"{len(roman)} roman folios")
    offs = {n - v for n, v in arabic}
    first_arabic_page = arabic[0][0] - arabic[0][1] + 1 if arabic else None
    check("F2 arabic folios sequential from 1", len(offs) == 1, f"offsets {sorted(offs)[:4]}; page 1 is physical p{first_arabic_page}")
    check("F3 odd folios on rectos", all((v % 2 == 1) == (n % 2 == 1) for n, (_, v) in folios))
    body_pages = [p for p in pages if p.body and p.head]
    nofolio = [p.n for p in body_pages if not p.folio]
    check("F1 folio at the outside edge of every running-head page", not nofolio, f"missing on {nofolio[:5]}")
    blanks_marked = [p.n for p in pages if not p.body and (p.head or p.foot)]
    check("B1 blank pages carry no head or folio", not blanks_marked, f"pages with only a head/folio: {blanks_marked[:5]}")

    # Running heads: verso = author (or section title); recto = running head (or section title)
    chapter_spans = []
    ordered = sorted(((v.n, k) for k, v in openings.items()), key=lambda t: t[0])
    for i, (n, k) in enumerate(ordered):
        end = ordered[i + 1][0] if i + 1 < len(ordered) else N + 1
        chapter_spans.append((k, n, end))
    head_errors = []
    for k, start, end in chapter_spans:
        if k[0] == "part":
            continue
        if k[0] == "chapter":
            ch = exp["chapters"][k[1] - 1]
            want_r, want_v = ch["running_head_expected"], exp["author"]
        else:
            want_r = want_v = k[1]
        for p in pages[start:end - 1]:
            if not p.head:
                continue
            want = want_r if p.recto else want_v
            toks = p.head_text.split()
            got = " ".join((toks[:-1] if p.recto else toks[1:]) if p.folio else toks)       # drop the folio (outside edge)
            if norm(got) != norm(want) or (p.recto and want.endswith("…") and "…" not in got):
                head_errors.append(f"p{p.n}: '{got}' (want '{want}')")
    check("H1/H2 running heads match (shortened titles end in …)", not head_errors, "; ".join(head_errors[:3]) or "all match")

    # Contents: parse entries, compare with the actual folio of each opening (C1–C4)
    entries, buf = [], ""
    for p in cpages:
        for l in p.body:
            t = l["text"]
            if norm(t) == "contents":
                continue
            m = re.match(r"^(.*?)[\s.]*([0-9]+|[ivxlc]+)$", t.strip())
            if m and folio_value(m.group(2)):
                entries.append(((buf + " " + m.group(1)).strip(), folio_value(m.group(2))))
                buf = ""
            else:
                buf = (buf + " " + t).strip()
    check("C1 contents entry count", len(entries) == exp["contents_entries"], f"{len(entries)} entries, expected {exp['contents_entries']}")
    cont_heads = [p for p in cpages[1:]]
    check("C4 contents continuation pages headed 'Contents'", all("contents" in norm(p.head_text) for p in cont_heads), f"{len(cont_heads)} continuation pages")
    wrong = []
    for name, (kind, val) in entries:
        target = None
        for k, v in openings.items():
            title = exp["chapters"][k[1] - 1]["title"] if k[0] == "chapter" else k[1]
            if norm(title) and norm(title) in norm(name):
                target = v
        if not target or target.folio is None and not (k[0] == "part"):
            if not target:
                wrong.append(f"'{name[:30]}': no such opening")
            continue
        actual = target.n if kind == "roman" else target.n - (first_arabic_page or 1) + 1
        if actual != val:
            wrong.append(f"'{name[:30]}' says {val}, is {actual}")
    check("C3 contents page numbers are the final page numbers", not wrong and entries, "; ".join(wrong[:4]) or f"all {len(entries)} correct")
    res["metrics"]["contents_pages"] = len(cpages)

    # Lyrics: each manuscript line starts an output line, at its indent; wrapped lines hang 2 em; short stanzas not split
    all_lines = [(p, i, norm(l["text"])) for p in pages if p not in cpages for i, l in enumerate(p.body)]
    lyric_fail, indent_fail, wrap_fail, justified, stanza_pages = [], [], [], [], defaultdict(set)
    for ly in exp["lyric_lines"]:
        want_n = norm(ly["text"])
        # the output line is the whole lyric line, or (if it wrapped) a prefix of it of at least 12 characters
        hits = [(p, i) for p, i, t in all_lines if t == want_n or (len(t) >= 12 and want_n.startswith(t))]
        if not hits:
            lyric_fail.append(ly["text"][:30])
            continue
        p, i = hits[0]
        line = p.body[i]
        base = min(l["x0"] for l in p.body)
        want = base + ly["indent"] * 1.5 * EM
        if abs(line["x0"] - want) > 2.5:
            indent_fail.append(f"'{ly['text'][:20]}' at +{line['x0'] - base:.1f}pt, want +{ly['indent'] * 1.5 * EM:.1f}")
        if len(norm(line["text"])) < len(norm(ly["text"])) - 1:      # wrapped
            nxt = p.body[i + 1] if i + 1 < len(p.body) else None
            if not nxt or abs(nxt["x0"] - (line["x0"] + 2 * EM)) > 2.5:
                wrap_fail.append(ly["text"][:20])
            if abs(line["x1"] - (p.text_left + MEASURE)) < 1.0:          # a ragged line almost never ends exactly at the margin
                justified.append(ly["text"][:20])
        stanza_pages[ly["stanza"]].add(p.n)
    check("L1 every lyric line starts an output line", not lyric_fail, f"not found: {lyric_fail[:3]}" if lyric_fail else f"{len(exp['lyric_lines'])} lines")
    check("L2 lyric indents 1.5 em per level", not indent_fail, "; ".join(indent_fail[:3]) or "all within 2.5 pt")
    check("L3 wrapped lyric lines hang 2 em", not wrap_fail, f"{wrap_fail}" if wrap_fail else "ok")
    check("L1 wrapped lyric lines are ragged, not justified", not justified, f"{justified}" if justified else "ok", heuristic=True)
    sizes = Counter(ly["stanza"] for ly in exp["lyric_lines"])
    split = [s for s, pgs in stanza_pages.items() if sizes[s] <= 12 and len(pgs) > 1]
    check("L5 stanzas of up to 12 lines on one page", not split, f"split stanzas {split}" if split else f"{len(sizes)} stanzas")

    # Every word of the manuscript present, in order, in the body text (headers, folios and contents excluded)
    stream = norm(" ".join(p.body_text for p in pages if p not in cpages))
    paras = docx_paragraphs(docx_path)
    skip = {"Blank Page", "Contents Here", "Running Head", "Scene Break"}
    pos, lost = 0, []
    for style, text in paras:
        if style in skip or not norm(text):
            continue
        k = norm(text)
        j = stream.find(k, pos)
        if j < 0:
            lost.append(f"{style}: {text[:40]}")
        else:
            pos = j + len(k)
    check("Q-text every manuscript paragraph present, in order", not lost, f"{len(lost)} missing, e.g. {lost[:2]}" if lost else f"{len(paras)} paragraphs")

    # Margins (G2): body text inside the text block (2 pt allowed for optical margin protrusion)
    excursions = []
    for p in pages:
        left, right = p.text_left, p.text_left + MEASURE
        for c in p.chars:
            if c["top"] < HEAD_ZONE or c["top"] > FOOT_ZONE or not c["text"].strip():
                continue
            over = max(left - c["x0"], c["x1"] - right)
            if over > 2.0:
                excursions.append((round(over, 1), p.n))
    check("G2 body text inside the text block (±2 pt)", not excursions, f"{len(excursions)} glyphs outside, worst {max(excursions) if excursions else ''}")

    # T: smallest type size (KDP ≥ 7 pt)
    smallest = min((round(c["size"], 2) for p in pages for c in p.chars if c["text"].strip()), default=None)
    check("T6/KDP smallest text ≥ 7 pt", smallest and smallest >= 7, f"{smallest} pt")

    # Fonts (P1): every font embedded
    out = subprocess.run(["pdffonts", str(pdf_path)], capture_output=True, text=True).stdout.splitlines()[2:]
    fonts = [l.split() for l in out if l.strip()]
    not_emb = [f[0] for f in fonts if "no" == f[-5]]
    check("P1 all fonts embedded", not not_emb and fonts, f"{len(fonts)} fonts; types {sorted({f[-6] if len(f) > 6 else '?' for f in fonts})}")
    res["metrics"]["fonts"] = [{"name": f[0], "type": " ".join(f[1:-5]), "emb": f[-5], "sub": f[-4]} for f in fonts]

    # P2: no bookmarks, annotations, forms or encryption
    r = PdfReader(str(pdf_path))
    annots = sum(1 for pg in r.pages if "/Annots" in pg)
    outlines = "/Outlines" in r.trailer["/Root"]
    acro = "/AcroForm" in r.trailer["/Root"]
    check("P2 no bookmarks, annotations, forms or encryption", not (annots or outlines or acro or r.is_encrypted),
          f"annots {annots}, outlines {outlines}, forms {acro}, encrypted {r.is_encrypted}")
    res["metrics"]["metadata"] = {k: str(v) for k, v in (r.metadata or {}).items()}

    # Typographic quality (heuristic): word spacing in justified lines, hyphen ladders, widows and orphans
    gaps, loose, ladders, widows, orphans, hyph = [], 0, 0, [], [], 0
    for p in pages:
        if not p.head:            # body pages only (skips openings, display, contents first page)
            continue
        lines = [l for l in p.body if l["x1"] - l["x0"] > MEASURE * 0.97 and len(l["chars"]) > 20]
        for l in lines:
            ch = [c for c in l["chars"] if c["text"].strip()]
            g = [b["x0"] - a["x1"] for a, b in zip(ch, ch[1:]) if b["x0"] - a["x1"] > 1.2]
            if g:
                gaps.extend(g)
                if sum(g) / len(g) > 0.5 * EM:
                    loose += 1
        run = 0
        for l in p.body:
            if l["text"].rstrip().endswith("-") and l["text"].rstrip()[-2:-1].isalpha():
                hyph += 1
                run += 1
                ladders += run == 3
            else:
                run = 0
        b = p.body
        if len(b) >= 2 and b[0]["x1"] - b[0]["x0"] < MEASURE * 0.6 and b[1]["x0"] - p.text_left > EM:
            widows.append(p.n)
        full = b and b[-1]["bottom"] > H - BOTTOM - 14          # the page runs to the foot of the text block
        if full and len(b) >= 2 and b[-1]["x0"] - p.text_left > EM * 0.9 and b[-1]["x0"] - p.text_left < EM * 1.6 and b[-2]["x1"] - b[-2]["x0"] < MEASURE * 0.97:
            orphans.append(p.n)
    gaps.sort()
    q = lambda f: round(gaps[int(len(gaps) * f)] / EM, 3) if gaps else None
    res["metrics"]["word_space_em"] = {"median": q(0.5), "p95": q(0.95), "p99": q(0.99), "max": round(gaps[-1] / EM, 3) if gaps else None}
    res["metrics"]["loose_lines"] = loose
    res["metrics"]["hyphenated_lines"] = hyph
    check("T1 no more than 2 consecutive hyphenated lines", ladders == 0, f"{ladders} ladders of 3+, {hyph} hyphenated lines", heuristic=True)
    check("T2 no widows (paragraph's last line alone at a page top)", not widows, f"pages {widows[:6]}", heuristic=True)
    check("T2 no orphans (paragraph's first line alone at a page foot)", not orphans, f"pages {orphans[:6]}", heuristic=True)

    res["passed"] = sum(c["ok"] for c in res["checks"])
    res["failed"] = [c["rule"] for c in res["checks"] if not c["ok"]]
    return res


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    pdf = Path(args[0])
    docx = Path(args[1]) if len(args) > 1 else ROOT / "samples/acceptance/night-ferry-songbook.docx"
    exp = Path(args[2]) if len(args) > 2 else ROOT / "samples/acceptance/expected.json"
    res = inspect(pdf, docx, exp)
    if "--json" in sys.argv:
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return
    for c in res["checks"]:
        print(f"{'PASS' if c['ok'] else 'FAIL'}  {c['rule']}{' (heuristic)' if c['heuristic'] else ''}  — {c['detail']}")
    print(json.dumps(res["metrics"], ensure_ascii=False, default=str)[:900])
    print(f"{res['passed']}/{len(res['checks'])} checks passed")
    sys.exit(1 if res["failed"] else 0)


if __name__ == "__main__":
    main()
