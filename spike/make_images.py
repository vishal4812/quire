#!/usr/bin/env python3
"""Side-by-side page images of the two engine outputs (run spike/compare.py first). Writes docs/images/compare-*.png."""
import subprocess
import sys
import tempfile
from pathlib import Path

import pdfplumber
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
from inspect_pdf import norm  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
R, OUT = ROOT / "spike/results", ROOT / "docs/images"
TMP = Path(tempfile.mkdtemp(prefix="quire-img-"))
FONT = ImageFont.truetype("/usr/share/texmf/fonts/opentype/public/tex-gyre/texgyrepagella-regular.otf", 30)


def find(pdf, needle):
    for i, pg in enumerate(pdfplumber.open(pdf).pages):
        if needle in norm(pg.extract_text(x_tolerance=1.2) or ""):
            return i + 1


def png(pdf, n, dpi):
    stem = TMP / f"{Path(pdf).stem}-{n}-{dpi}"
    subprocess.run(["pdftoppm", "-r", str(dpi), "-f", str(n), "-l", str(n), "-png", "-singlefile", pdf, str(stem)], check=True)
    return Image.open(f"{stem}.png").convert("RGB")


def sheet(rows, name, dpi=110):
    ims = [[png(pdf, n, dpi) for n in pages] for pdf, pages, _ in rows]
    w, h = ims[0][0].size
    gap, top = 24, 56
    c = Image.new("RGB", (len(ims[0]) * w + (len(ims[0]) - 1) * 6 + 2 * gap, len(rows) * (h + top) + gap), "#d9d6cf")
    d = ImageDraw.Draw(c)
    for r, (row, (_, _, label)) in enumerate(zip(ims, rows)):
        y = r * (h + top) + top
        d.text((gap, y - 44), label, fill="#222", font=FONT)
        for k, im in enumerate(row):
            x = gap + k * (w + 6)
            c.paste(im, (x, y))
            d.rectangle([x - 1, y - 1, x + w, y + h], outline="#999")
    OUT.mkdir(parents=True, exist_ok=True)
    c.save(OUT / name, optimize=True)
    print(OUT / name, c.size)


if __name__ == "__main__":
    tex, rl = str(R / "xelatex.pdf"), str(R / "reportlab.pdf")
    lt, lr = find(tex, "thenightboatwaitsfornoone"), find(rl, "thenightboatwaitsfornoone")
    ot, orl = find(tex, "chapteronethelastboat"), find(rl, "chapteronethelastboat")
    sheet([(tex, [18, 19], "XeLaTeX — body spread (pp. 4–5)"), (rl, [18, 19], "ReportLab — same spread")], "compare-spread.png")
    sheet([(tex, [ot, lt, 11], "XeLaTeX — chapter opening, lyric page, contents"), (rl, [orl, lr, 11], "ReportLab — same pages")],
          "compare-details.png", dpi=90)
