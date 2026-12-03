#!/usr/bin/env python3
"""Engine comparison: lays out the acceptance manuscript with ReportLab (LAYOUT_SPEC rules, as far as ReportLab allows).

    python3 spike/rl_render.py OUT.pdf

ReportLab embeds TrueType only, so TeX Gyre Pagella (OpenType/CFF) is converted once to TrueType with fontTools
(cubic → quadratic outlines) into spike/.fontcache. Things ReportLab cannot do are left out, not faked badly:
no OpenType features (old-style figures, ligatures, true small caps: small caps are imitated with smaller capitals),
no hyphenation without the pyphen package (not installed here), and first-fit (greedy) line breaking.
"""
import hashlib
import re
import sys
import time
from pathlib import Path

from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT, TA_RIGHT
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (ActionFlowable, BaseDocTemplate, CondPageBreak, Flowable, Frame, KeepTogether, PageBreak,
                                PageTemplate, Paragraph, Spacer)
from reportlab.platypus.doctemplate import PageBegin

sys.path.insert(0, str(Path(__file__).resolve().parent))
from model import Book, Section, load, running_head  # noqa: E402

PT = 72
W, H = 432, 648
INNER, OUTER, TOP, BOTTOM = 0.875 * PT, 0.625 * PT, 0.75 * PT, 0.875 * PT
MEASURE = W - INNER - OUTER
EM = 10.5
FONTDIR = Path("/usr/share/texmf/fonts/opentype/public/tex-gyre")
CACHE = Path(__file__).resolve().parent / ".fontcache"


# ---------- fonts ----------
def otf_to_ttf(src: Path, dst: Path):
    """CFF → TrueType outlines (after fontTools' otf2ttf snippet)."""
    from fontTools.pens.cu2quPen import Cu2QuPen
    from fontTools.pens.ttGlyphPen import TTGlyphPen
    from fontTools.ttLib import TTFont as FT, newTable
    f = FT(src)
    order = f.getGlyphOrder()
    gs = f.getGlyphSet()
    glyphs = {}
    for name in order:
        pen = TTGlyphPen(gs)
        gs[name].draw(Cu2QuPen(pen, 1.0, reverse_direction=True))
        glyphs[name] = pen.glyph()
    f["loca"] = newTable("loca")
    f["glyf"] = glyf = newTable("glyf")
    glyf.glyphOrder, glyf.glyphs = order, glyphs
    del f["CFF "]
    glyf.compile(f)
    for name, g in glyf.glyphs.items():
        if hasattr(g, "xMin"):
            f["hmtx"][name] = (f["hmtx"][name][0], g.xMin)
    f["maxp"] = maxp = newTable("maxp")
    maxp.tableVersion = 0x00010000
    for k in ("maxZones",):
        setattr(maxp, k, 1)
    for k in ("maxTwilightPoints", "maxStorage", "maxFunctionDefs", "maxInstructionDefs", "maxStackElements", "maxSizeOfInstructions"):
        setattr(maxp, k, 0)
    maxp.maxComponentElements = max(len(getattr(g, "components", []) or []) for g in glyphs.values())
    maxp.compile(f)
    post = f["post"]
    post.formatType, post.extraNames, post.mapping, post.glyphOrder = 2.0, [], {}, order
    f.sfntVersion = "\000\001\000\000"
    f.save(dst)


def register_fonts():
    CACHE.mkdir(exist_ok=True)
    names = {"Pagella": "regular", "Pagella-Italic": "italic", "Pagella-Bold": "bold", "Pagella-BoldItalic": "bolditalic"}
    for rl, style in names.items():
        ttf = CACHE / f"texgyrepagella-{style}.ttf"
        if not ttf.exists():
            otf_to_ttf(FONTDIR / f"texgyrepagella-{style}.otf", ttf)
        pdfmetrics.registerFont(TTFont(rl, str(ttf)))
    pdfmetrics.registerFontFamily("Pagella", normal="Pagella", italic="Pagella-Italic", bold="Pagella-Bold", boldItalic="Pagella-BoldItalic")


# ---------- styles ----------
def styles():
    base = dict(fontName="Pagella", fontSize=10.5, leading=14, allowWidows=0, allowOrphans=0)
    S = {
        "body": ParagraphStyle("body", alignment=TA_JUSTIFY, firstLineIndent=1.2 * EM, **base),
        "first": ParagraphStyle("first", alignment=TA_JUSTIFY, firstLineIndent=0, **base),
        "quote": ParagraphStyle("quote", alignment=TA_JUSTIFY, fontName="Pagella", fontSize=10, leading=13, leftIndent=1.5 * EM,
                                rightIndent=1.5 * EM, spaceBefore=7, spaceAfter=7),
        "subhead": ParagraphStyle("subhead", fontName="Pagella-Italic", fontSize=10.5, leading=14, spaceBefore=14, spaceAfter=7, keepWithNext=1),
        "scene": ParagraphStyle("scene", alignment=TA_CENTER, spaceBefore=14, spaceAfter=7, keepWithNext=1, **base),
        "credit": ParagraphStyle("credit", alignment=TA_RIGHT, fontName="Pagella-Italic", fontSize=10.5, leading=14),
        "chapnum": ParagraphStyle("chapnum", alignment=TA_CENTER, fontName="Pagella", fontSize=8.4, leading=14, spaceAfter=8),
        "chaptitle": ParagraphStyle("chaptitle", alignment=TA_CENTER, fontName="Pagella", fontSize=18, leading=22),
        "chapsub": ParagraphStyle("chapsub", alignment=TA_CENTER, fontName="Pagella-Italic", fontSize=10.5, leading=14, spaceBefore=6),
        "sectitle": ParagraphStyle("sectitle", alignment=TA_CENTER, fontName="Pagella", fontSize=16, leading=20),
        "parttitle": ParagraphStyle("parttitle", alignment=TA_CENTER, fontName="Pagella", fontSize=22, leading=28, spaceBefore=14),
        "centre": ParagraphStyle("centre", alignment=TA_CENTER, **base),
        "title": ParagraphStyle("title", alignment=TA_CENTER, fontName="Pagella", fontSize=24, leading=30),
        "subtitle": ParagraphStyle("subtitle", alignment=TA_CENTER, fontName="Pagella-Italic", fontSize=10.5, leading=14, spaceBefore=12),
        "copyright": ParagraphStyle("copyright", alignment=TA_LEFT, fontName="Pagella", fontSize=8, leading=11, spaceAfter=5),
        "epigraph": ParagraphStyle("epigraph", alignment=TA_JUSTIFY, fontName="Pagella-Italic", fontSize=10.5, leading=14, leftIndent=2.5 * EM, rightIndent=2.5 * EM),
        "toc": ParagraphStyle("toc", alignment=TA_LEFT, fontName="Pagella", fontSize=10.5, leading=14, rightIndent=2 * EM + 6),
    }
    return S


def esc(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def sc(s: str, size=8.4) -> str:
    """Imitation small caps: capitals at a smaller size (ReportLab cannot use the font's smcp feature)."""
    return "".join(f'<font size="{size}">{esc(c.upper())}</font>' if c.islower() else esc(c) for c in s)


def runs_markup(runs, opening=False) -> str:
    out, n_words = [], 0
    for i, (text, marks) in enumerate(runs):
        if opening and i == 0 and not marks:
            words = text.split(" ")
            head, tail = " ".join(words[:2]), " ".join(words[2:])
            out.append(sc(head) + " " + esc(tail))
            continue
        t = sc(text) if "smallcaps" in marks else esc(text)
        if "italic" in marks:
            t = f"<i>{t}</i>"
        if "bold" in marks:
            t = f"<b>{t}</b>"
        if "superscript" in marks:
            t = f"<super>{t}</super>"
        out.append(t)
    return "".join(out)


# ---------- page machinery ----------
class Mark(Flowable):
    """Zero-size flowable: tells the page decorator what kind of page this is and records labels for the contents."""
    def __init__(self, kind=None, label=None, recto_head=None, verso_head=None, main_start=False):
        super().__init__()
        self.kind, self.label, self.recto_head, self.verso_head, self.main_start = kind, label, recto_head, verso_head, main_start

    def wrap(self, aw, ah):
        return 0, 0

    def draw(self):
        pass


class RectoBreak(ActionFlowable):
    """End the page; if the next page would be a verso, leave it blank so what follows starts on a recto."""
    def __init__(self):
        super().__init__(("rectoBreak",))

    def apply(self, doc):
        if doc._curPageFlowableCount > 0:
            doc.handle_pageBreak()
            nxt = doc.page + 1
        else:
            nxt = doc.page
        if nxt % 2 == 0:
            doc._hanging.extend([Mark(kind="blank"), PageBreak()])


class BlankPage(ActionFlowable):
    """An intentional blank page (S5): end the page, then leave the next one blank."""
    def __init__(self):
        super().__init__(("blankPage",))

    def apply(self, doc):
        if doc._curPageFlowableCount > 0:
            doc.handle_pageBreak()
        doc._hanging.extend([Mark(kind="blank"), PageBreak()])


class EvenEnd(ActionFlowable):
    def __init__(self):
        super().__init__(("evenEnd",))

    def apply(self, doc):
        if doc.page % 2 == 1:
            doc.handle_pageBreak()
            doc._hanging.extend([Mark(kind="blank")])


class FootAligned(Flowable):
    """Sets its content at the foot of the frame (copyright page, T6)."""
    def __init__(self, flowables):
        super().__init__()
        self.flowables = flowables

    def wrap(self, aw, ah):
        self.aw, self.ah = aw, ah
        self.sizes = [f.wrap(aw, ah) for f in self.flowables]
        return aw, ah - 1

    def draw(self):
        y = sum(h + f.getSpaceAfter() for f, (_, h) in zip(self.flowables, self.sizes))
        for f, (_, h) in zip(self.flowables, self.sizes):
            y -= h
            f.drawOn(self.canv, 0, y)
            y -= f.getSpaceAfter()


def roman(n: int) -> str:
    out = ""
    for v, s in ((100, "c"), (90, "xc"), (50, "l"), (40, "xl"), (10, "x"), (9, "ix"), (5, "v"), (4, "iv"), (1, "i")):
        while n >= v:
            out, n = out + s, n - v
    return out


class Doc(BaseDocTemplate):
    def __init__(self, path, book: Book, prev_labels=None):
        super().__init__(str(path), pagesize=(W, H), leftMargin=0, rightMargin=0, topMargin=0, bottomMargin=0,
                         title=book.title, author=book.author, creator="Quire spike (ReportLab)", invariant=1,
                         initialFontName="Pagella", initialFontSize=10.5, initialLeading=14)
        fh = H - TOP - BOTTOM
        self.addPageTemplates([
            PageTemplate("recto", [Frame(INNER, BOTTOM, MEASURE, fh, 0, 0, 0, 0, id="r")], onPageEnd=self.decorate),
            PageTemplate("verso", [Frame(OUTER, BOTTOM, MEASURE, fh, 0, 0, 0, 0, id="v")], onPageEnd=self.decorate),
        ])
        self.book = book
        self.kinds, self.labels, self.main_start = {}, {}, None
        self.recto_head, self.verso_head = "", ""
        self.prev_labels = prev_labels or {}

    def beforeDocument(self):
        self.canv.setNamedCB("tocdots", tocdots)

    def handle_pageBegin(self):
        self.pageTemplate = self.pageTemplates[0 if (self.page + 1) % 2 == 1 else 1]   # recto/verso by parity (G3)
        super().handle_pageBegin()

    def afterFlowable(self, f):
        if isinstance(f, Mark):
            if f.kind:
                self.kinds[self.page] = f.kind
            if f.label:
                self.labels[f.label] = self.page
            if f.main_start:
                self.main_start = self.page
            if f.recto_head is not None:
                self.recto_head, self.verso_head = f.recto_head, f.verso_head

    def folio(self, page):
        if self.main_start and page >= self.main_start:
            return str(page - self.main_start + 1)
        return roman(page)

    def decorate(self, canv, doc):
        kind = self.kinds.get(self.page, "body")
        if kind in ("blank", "display"):
            return
        recto = self.page % 2 == 1
        left = INNER if recto else OUTER
        folio = self.folio(self.page)
        if kind == "opening":
            canv.setFont("Pagella", 10.5)
            canv.drawCentredString(left + MEASURE / 2, BOTTOM - 0.375 * PT, folio)
            return
        y = H - TOP + 0.25 * PT
        canv.setFont("Pagella", 10.5)
        if recto:
            canv.drawRightString(left + MEASURE, y, folio)
            canv.setFont("Pagella-Italic", 10.5)
            canv.drawCentredString(left + MEASURE / 2, y, self.recto_head)
        else:
            canv.drawString(left, y, folio)
            head = self.verso_head
            if head.startswith("SC:"):
                t = canv.beginText()
                t.setFont("Pagella", 8.4)
                t.setCharSpace(0.8)
                s = head[3:].upper()
                wdt = pdfmetrics.stringWidth(s, "Pagella", 8.4) + 0.8 * (len(s) - 1)
                t.setTextOrigin(left + (MEASURE - wdt) / 2, y)
                t.textOut(s)
                canv.drawText(t)
            else:
                canv.setFont("Pagella-Italic", 10.5)
                canv.drawCentredString(left + MEASURE / 2, y, head)


# ---------- the book ----------
def toc_line(S, text, label, prev_labels, indent=0, main_start=None):
    page = prev_labels.get(label)
    if page is None:
        num = "00"
    elif main_start and page >= main_start:
        num = str(page - main_start + 1)
    else:
        num = roman(page)
    st = ParagraphStyle(f"toc{indent}", parent=S["toc"], leftIndent=indent + 1.5 * EM, firstLineIndent=-1.5 * EM)
    return Paragraph(f'{text}<onDraw name="tocdots" label="{num}"/>', st)


def tocdots(canv, kind, label):
    """Draws dot leaders from the end of the entry's last line to its right-aligned page number (C2)."""
    x, y = canv._curr_tx_info["cur_x"], canv._curr_tx_info["cur_y"]
    right = MEASURE
    canv.saveState()
    canv.setFont("Pagella", 10.5)
    dot = 0.6 * EM
    d = (int((x + 4) / dot) + 1) * dot
    while d < right - 2 * EM - 2:
        canv.drawCentredString(d, y, ".")
        d += dot
    canv.drawRightString(right, y, label)
    canv.restoreState()


def chapter_flow(S, ch: Section, idx: int, author: str):
    out = [RectoBreak(), Mark(kind="opening", label=f"ch{idx}", recto_head=running_head(ch), verso_head="SC:" + author), Spacer(1, 2 * PT)]
    head = []
    if ch.number:
        head.append(Paragraph(sc(ch.number), S["chapnum"]))
    head.append(Paragraph(esc(ch.title), S["chaptitle"]))
    if ch.subtitle:
        head.append(Paragraph(esc(ch.subtitle), S["chapsub"]))
    head.append(Spacer(1, 28))
    out += head
    first_para = True
    for i, b in enumerate(ch.blocks):
        out += block_flow(S, b, opening=first_para and b.kind == "para")
        nxt = ch.blocks[i + 1] if i + 1 < len(ch.blocks) else None
        if b.kind == "lyric_stanza" and (nxt is None or nxt.kind != "lyric_stanza"):
            out.append(Spacer(1, 14))                                                                   # blank line after the lyric
        if b.kind == "para":
            first_para = False
    return out


def block_flow(S, b, opening=False):
    if b.kind == "para":
        return [Paragraph(runs_markup(b.runs, opening), S["first" if b.first else "body"])]
    if b.kind == "subhead":
        return [Paragraph(runs_markup(b.runs), S["subhead"])]
    if b.kind == "quote":
        return [Paragraph(runs_markup(b.runs), S["quote"])]
    if b.kind == "scene":
        return [CondPageBreak(3 * 14), Paragraph("*&nbsp;&nbsp;&nbsp;&nbsp;*&nbsp;&nbsp;&nbsp;&nbsp;*", S["scene"])]
    if b.kind == "credit":
        return [Paragraph(runs_markup(b.runs), S["credit"])]
    if b.kind == "lyric_stanza":
        lines = []
        for lvl, text in b.lines:
            st = ParagraphStyle(f"lyric{lvl}", fontName="Pagella", fontSize=10.5, leading=14, alignment=TA_LEFT,
                                leftIndent=lvl * 1.5 * EM + 2 * EM, firstLineIndent=-2 * EM)        # L2, L3
            lines.append(Paragraph(esc(text), st))
        body = [Spacer(1, 14)]                                                                       # L4: one blank line before each stanza
        return body + ([KeepTogether(lines)] if len(lines) <= 12 else lines)                          # L5
    raise ValueError(b.kind)


def section_flow(S, sec: Section, label: str):
    out = [RectoBreak(), Mark(kind="opening", label=label, recto_head=sec.title, verso_head=sec.title), Spacer(1, 1.2 * PT),
           Paragraph(esc(sec.title), S["sectitle"]), Spacer(1, 28)]
    for b in sec.blocks:
        out += block_flow(S, b)
    return out


def story(book: Book, S, prev_labels, main_start):
    f = []
    if book.half_title:
        f += [Mark(kind="display"), Spacer(1, 2.2 * PT), Paragraph(esc(book.title), S["sectitle"])]
    f += [RectoBreak(), Mark(kind="display"), Spacer(1, 1.6 * PT), Paragraph(esc(book.title), S["title"]),
          Paragraph(esc(book.subtitle), S["subtitle"]), Spacer(1, 36), Paragraph(sc(book.author), S["centre"]),
          Spacer(1, 2.6 * PT), Paragraph(esc(book.publisher), S["centre"])]
    f += [PageBreak(), Mark(kind="display"), FootAligned([Paragraph(esc(c), S["copyright"]) for c in book.copyright])]
    for _ in range(book.blank_after_copyright):
        f += [BlankPage()]
    f += [RectoBreak(), Mark(kind="display"), Spacer(1, 2 * PT), Paragraph(f"<i>{esc(book.dedication)}</i>", S["centre"])]
    f += [RectoBreak(), Mark(kind="display"), Spacer(1, 2 * PT), Paragraph(esc(book.epigraph), S["epigraph"]),
          Paragraph(esc(book.epigraph_source), ParagraphStyle("src", parent=S["credit"], fontName="Pagella", rightIndent=2.5 * EM, spaceBefore=6))]
    # Contents
    f += [RectoBreak(), Mark(kind="opening", recto_head="Contents", verso_head="Contents"), Spacer(1, 1.2 * PT),
          Paragraph("Contents", S["sectitle"]), Spacer(1, 28)]
    for i, sec in enumerate(book.front):
        f.append(toc_line(S, esc(sec.title), f"fm{i}", prev_labels, main_start=main_start))
    for p, (pnum, ptitle) in enumerate(book.parts):
        f += [Spacer(1, 14), toc_line(S, sc(f"{pnum}: {ptitle}".lower()), f"part{p}", prev_labels, main_start=main_start)]
        for idx, ch in enumerate(book.chapters, start=1):
            if ch.part == p:
                num = re.sub(r"^Chapter\s+", "", ch.number or "")
                f.append(toc_line(S, f"{esc(num)}.&nbsp; {esc(ch.title)}", f"ch{idx}", prev_labels, indent=1.5 * EM, main_start=main_start))
    f.append(Spacer(1, 14))
    for i, sec in enumerate(book.back):
        f.append(toc_line(S, esc(sec.title), f"bm{i}", prev_labels, main_start=main_start))
    for i, sec in enumerate(book.front):
        f += section_flow(S, sec, f"fm{i}")
    first_main = True
    for p, (pnum, ptitle) in enumerate(book.parts):
        f += [RectoBreak(), Mark(kind="display", label=f"part{p}", main_start=first_main), Spacer(1, 2.4 * PT),
              Paragraph(sc(pnum), S["centre"]), Paragraph(esc(ptitle), S["parttitle"])]
        first_main = False
        for idx, ch in enumerate(book.chapters, start=1):
            if ch.part == p:
                f += chapter_flow(S, ch, idx, book.author)
    for i, sec in enumerate(book.back):
        f += section_flow(S, sec, f"bm{i}")
    f.append(EvenEnd())
    return f


def render(out_pdf: Path, book: Book | None = None) -> dict:
    register_fonts()
    book = book or load()
    S = styles()
    t0 = time.time()
    labels, main_start, passes = {}, None, 0
    while passes < 5:                                      # C3: repeat until the page numbers in the contents are final
        passes += 1
        doc = Doc(out_pdf, book, labels)
        doc.build(story(book, S, labels, main_start))
        if doc.labels == labels and doc.main_start == main_start:
            break
        labels, main_start = doc.labels, doc.main_start
    return {"engine": "reportlab", "passes": passes, "seconds": round(time.time() - t0, 2)}


if __name__ == "__main__":
    print(render(Path(sys.argv[1])))
