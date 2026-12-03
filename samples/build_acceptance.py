#!/usr/bin/env python3
"""Builds the acceptance manuscript (DOCX) and its expectations file from samples/acceptance_content.py.

    python3 samples/build_acceptance.py          # writes samples/acceptance/
    python3 samples/build_acceptance.py --check  # fails if the committed files are out of date

The DOCX follows docs/STYLE_CONTRACT.md exactly; expected.json records what a correct interior must contain,
for the automatic QA checks (structure, lyric lines, every word present).
"""
import hashlib
import io
import json
import sys
import zipfile
from pathlib import Path

from docx import Document
from docx.enum.style import WD_STYLE_TYPE
from docx.shared import Pt

sys.path.insert(0, str(Path(__file__).resolve().parent))
import acceptance_content as C  # noqa: E402

OUT = Path(__file__).resolve().parent / "acceptance"
FONT = Path("/usr/share/texmf/fonts/opentype/public/tex-gyre/texgyrepagella-regular.otf")
STYLES = ["Half Title", "Title", "Subtitle", "Author", "Publisher", "Copyright", "Dedication", "Epigraph", "Epigraph Source",
          "Contents Here", "Front Matter Heading", "Part Number", "Part Title", "Chapter Number", "Chapter Title", "Chapter Subtitle",
          "Running Head", "Body Text", "Subhead", "Block Quote", "Scene Break", "Lyric", "Lyric Credit", "Blank Page", "Back Matter Heading"]


def run_text(r) -> str:
    return r if isinstance(r, str) else r[0]


def build_docx(paragraphs) -> bytes:
    doc = Document()
    for name in STYLES:
        if name not in [s.name for s in doc.styles]:
            st = doc.styles.add_style(name, WD_STYLE_TYPE.PARAGRAPH)
            st.base_style = doc.styles["Normal"]
    doc.styles["Normal"].font.size = Pt(12)
    for style, runs in paragraphs:
        p = doc.add_paragraph(style=style)
        for r in runs:
            text, marks = (r, set()) if isinstance(r, str) else r
            run = p.add_run(text)          # python-docx turns \t into a tab and \n into a line break
            run.italic = "italic" in marks or None
            run.bold = "bold" in marks or None
            run.font.small_caps = "smallcaps" in marks or None
            run.font.superscript = "superscript" in marks or None
    doc.core_properties.author = C.AUTHOR
    doc.core_properties.title = C.TITLE
    buf = io.BytesIO()
    doc.save(buf)
    return normalise_zip(buf.getvalue())


def normalise_zip(data: bytes) -> bytes:
    """Fixed timestamps and order, and no volatile metadata, so the file is byte-identical on every build."""
    src = zipfile.ZipFile(io.BytesIO(data))
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for name in sorted(src.namelist()):
            body = src.read(name)
            if name == "docProps/core.xml":
                import re
                body = re.sub(rb"<dcterms:(created|modified)[^>]*>[^<]*</dcterms:\1>", b"", body)
            info = zipfile.ZipInfo(name, date_time=(2026, 11, 16, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(info, body)
    return out.getvalue()


def expectations(paragraphs) -> dict:
    """What a correct interior must contain (used by the QA checker)."""
    chapters, parts, front, back, lyrics = [], [], [], [], []
    current_part = None
    pending_number = None
    words = 0
    stanza, prev_style = 0, None
    for i, (style, runs) in enumerate(paragraphs):
        text = "".join(run_text(r) for r in runs)
        if style not in ("Blank Page", "Contents Here", "Scene Break"):
            words += len(text.split())
        if style == "Part Title":
            current_part = {"number": paragraphs[i - 1][1][0] if paragraphs[i - 1][0] == "Part Number" else None, "title": text, "chapters": []}
            parts.append(current_part)
        elif style == "Chapter Number":
            pending_number = text
        elif style == "Chapter Title":
            ch = {"index": len(chapters) + 1, "number": pending_number, "title": text, "running_head": None}
            chapters.append(ch)
            if current_part is not None:
                current_part["chapters"].append(ch["index"])
            pending_number = None
        elif style == "Running Head":
            chapters[-1]["running_head"] = text
        elif style == "Front Matter Heading":
            front.append(text)
        elif style == "Back Matter Heading":
            back.append(text)
        elif style == "Lyric":
            if prev_style != "Lyric" or "\n" in text:
                stanza += 1     # a new lyric, or a soft-break lyric (one paragraph per stanza)
            for line in text.split("\n"):
                if line == "":
                    lyrics.append({"chapter": len(chapters), "stanza_break": True})
                    stanza += 1
                else:
                    stripped = line.lstrip("\t")
                    lyrics.append({"chapter": len(chapters), "stanza": stanza, "indent": len(line) - len(stripped), "text": stripped})
        prev_style = style
    for ch in chapters:
        if not ch["running_head"] and len(ch["title"]) > 45:
            cut = ch["title"][:45].rsplit(" ", 1)[0].rstrip(",;:")
            ch["running_head_expected"] = cut + "…"
        else:
            ch["running_head_expected"] = ch["running_head"] or ch["title"]
    chars = sorted({c for _, runs in paragraphs for r in runs for c in run_text(r) if c not in "\t\n"})
    return {
        "title": C.TITLE, "author": C.AUTHOR, "front_matter_sections": front, "back_matter_sections": back,
        "parts": parts, "chapters": chapters, "intentional_blank_pages": sum(1 for s, _ in paragraphs if s == "Blank Page"),
        "intentional_blank_after": [paragraphs[i - 1][0] for i, (s, _) in enumerate(paragraphs) if s == "Blank Page"],
        "lyric_lines": [x for x in lyrics if not x.get("stanza_break")], "stanza_breaks": sum(1 for x in lyrics if x.get("stanza_break")),
        "word_count": words, "characters": "".join(chars),
        "contents_entries": len(front) + len(parts) + len(chapters) + len(back),
    }


def check_font_coverage(chars: str) -> list[str]:
    from fontTools.ttLib import TTFont
    cmap = TTFont(FONT).getBestCmap()
    return [c for c in chars if ord(c) not in cmap and c != " "]


def main():
    paragraphs = C.book()
    docx_bytes = build_docx(paragraphs)
    exp = expectations(paragraphs)
    missing = check_font_coverage(exp["characters"])
    if missing:
        sys.exit(f"The acceptance manuscript uses characters the template font lacks: {missing}")
    exp_bytes = (json.dumps(exp, indent=2, ensure_ascii=False) + "\n").encode()
    targets = {OUT / "night-ferry-songbook.docx": docx_bytes, OUT / "expected.json": exp_bytes}
    if "--check" in sys.argv:
        stale = [p.name for p, b in targets.items() if not p.exists() or p.read_bytes() != b]
        if stale:
            sys.exit(f"Out of date: {stale}. Run python3 samples/build_acceptance.py")
        print("Acceptance manuscript is up to date.")
        return
    OUT.mkdir(exist_ok=True)
    for p, b in targets.items():
        p.write_bytes(b)
    print(f"Wrote {len(paragraphs)} paragraphs, {exp['word_count']} words, {len(exp['chapters'])} chapters in {len(exp['parts'])} parts, "
          f"{len(exp['lyric_lines'])} lyric lines; contents entries: {exp['contents_entries']}.")
    print(f"sha256 {hashlib.sha256(docx_bytes).hexdigest()[:16]}  {OUT / 'night-ferry-songbook.docx'}")


if __name__ == "__main__":
    main()
