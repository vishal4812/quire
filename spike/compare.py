#!/usr/bin/env python3
"""Runs the engine comparison and writes spike/results/comparison.json.

    python3 spike/compare.py

For each engine: two builds in separate folders (determinism), the independent inspection, timings, and a 3× scaled
book (about 420 pages) for speed. Then fault injection: deliberately broken TeX builds that the inspector must catch,
so a clean pass means something.
"""
import copy
import hashlib
import json
import platform
import subprocess
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import inspect_pdf  # noqa: E402
import rl_render  # noqa: E402
import tex_render  # noqa: E402
from model import load  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUT = Path(__file__).resolve().parent / "results"
DOCX = ROOT / "samples/acceptance/night-ferry-songbook.docx"
EXP = ROOT / "samples/acceptance/expected.json"


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def scaled_book(times=3):
    book = load()
    chapters = []
    for r in range(times):
        for ch in book.chapters:
            c = copy.deepcopy(ch)
            if r:
                c.part = None
            chapters.append(c)
    big = copy.deepcopy(book)
    big.chapters = chapters
    # the extra copies join the last part so the structure stays valid
    last = len(big.parts) - 1
    for c in big.chapters:
        if c.part is None:
            c.part = last
    return big


def engine_run(name, render):
    d1, d2 = Path(tempfile.mkdtemp(prefix="q1-")), Path(tempfile.mkdtemp(prefix="q2-"))
    s1 = render(d1 / "book.pdf")
    s2 = render(d2 / "book.pdf")
    res = inspect_pdf.inspect(d1 / "book.pdf", DOCX, EXP)
    big = Path(tempfile.mkdtemp(prefix="qbig-")) / "big.pdf"
    sb = render(big, book=scaled_book())
    pages_big = int(subprocess.run(["pdfinfo", str(big)], capture_output=True, text=True).stdout.split("Pages:")[1].split()[0])
    OUT.mkdir(exist_ok=True)
    (OUT / f"{name}.pdf").write_bytes((d1 / "book.pdf").read_bytes())
    return {
        "engine": name, "build": s1, "rebuild": s2,
        "identical_rebuild": sha(d1 / "book.pdf") == sha(d2 / "book.pdf"),
        "sha256": sha(d1 / "book.pdf"), "bytes": (d1 / "book.pdf").stat().st_size,
        "checks_passed": res["passed"], "checks_total": len(res["checks"]), "failed": res["failed"],
        "metrics": res["metrics"], "checks": res["checks"],
        "scaled": {"pages": pages_big, "seconds": sb["seconds"], "passes": sb["passes"]},
    }


FAULTS = [
    # (name, replacement in the TeX source, rule the inspector must fail)
    ("chapters may start on versos", (r"\newcommand{\recto}{\cleardoublepage}", r"\newcommand{\recto}{\clearpage}"), "S1–S4 openings and part pages on rectos"),
    ("contents built in one pass (stale numbers)", None, "C3 contents page numbers are the final page numbers"),
    ("lyric indent lost (\\raggedright after \\leftskip)", (r"\raggedright \leftskip=\dimexpr #1\dimexpr 1.5em\relax\relax",
                                                       r"\leftskip=\dimexpr #1\dimexpr 1.5em\relax\relax \raggedright"), "L2 lyric indents 1.5 em per level"),
    ("lyrics justified (no \\raggedright)", (r"{\raggedright \leftskip=\dimexpr #1", r"{\leftskip=\dimexpr #1"), "L1 wrapped lyric lines are ragged, not justified"),
    ("running head on blank pages", (r"\usepackage{fancyhdr,emptypage,etoolbox}", r"\usepackage{fancyhdr,etoolbox}"), "B1 blank pages carry no head or folio"),
    ("verso head shows the title", (r"\fancyhead[LE]{\rlap{\thepage}\hfill\quireverso\hfill}", r"\fancyhead[LE]{\rlap{\thepage}\hfill\emph{\rightmark}\hfill}"), "H1/H2 running heads match (shortened titles end in …)"),
    ("text runs into the margin", (r"\pretolerance=150 \tolerance=600 \emergencystretch=1.5em \hfuzz=0.3pt", r"\pretolerance=-1 \tolerance=100 \emergencystretch=0pt \hyphenpenalty=10000"), "G2 body text inside the text block (±2 pt)"),
    ("a paragraph dropped", ("Gulls argued over the last of the herring boxes", r"\iffalse x\fi Gulls argued over the last of the herring boxes"), None),
]


def fault_tests():
    book = load()
    base = tex_render.build_tex(book, "xelatex")
    out = []
    for name, rep, rule in FAULTS:
        d = Path(tempfile.mkdtemp(prefix="qf-"))
        if name.startswith("contents built in one pass"):
            # a single TeX pass leaves every \pageref undefined ("??"): render once and stop
            src = base
            orig = tex_render.render.__defaults__
            r = run_tex_once(src, d / "book.pdf")
        elif name == "a paragraph dropped":
            # remove one whole paragraph from the source
            i = base.find("Gulls argued over the last of the herring boxes")
            j = base.find("\n\n", i)
            src = base[:i] + base[j:]
            tex_render.render(d / "book.pdf", tex=src)
            rule = "Q-text every manuscript paragraph present, in order"
        else:
            assert base.count(rep[0]) >= 1, rep[0]
            src = base.replace(rep[0], rep[1])
            tex_render.render(d / "book.pdf", tex=src)
        res = inspect_pdf.inspect(d / "book.pdf", DOCX, EXP)
        out.append({"fault": name, "expected_failure": rule, "caught": rule in res["failed"], "all_failures": res["failed"]})
    return out


def run_tex_once(src, out_pdf):
    import os
    import shutil
    work = Path(tempfile.mkdtemp(prefix="qone-"))
    (work / "book.tex").write_text(src)
    env = {**os.environ, "SOURCE_DATE_EPOCH": "1794787200"}
    subprocess.run(["xelatex", "--no-shell-escape", "--interaction=nonstopmode", "book.tex"], cwd=work, env=env, capture_output=True)
    shutil.copy(work / "book.pdf", out_pdf)


def main():
    versions = {
        "python": platform.python_version(),
        "xetex": subprocess.run(["xelatex", "--version"], capture_output=True, text=True).stdout.splitlines()[0],
        "reportlab": __import__("reportlab").Version,
        "cpu": subprocess.run(["nproc"], capture_output=True, text=True).stdout.strip() + " vCPU",
        "lualatex": "not runnable here: luaotfload (package texlive-luatex) is not installed and installs are blocked",
    }
    t = time.time()
    results = {"versions": versions, "engines": [engine_run("xelatex", tex_render.render), engine_run("reportlab", rl_render.render)]}
    results["fault_injection"] = fault_tests()
    results["elapsed_seconds"] = round(time.time() - t, 1)
    OUT.mkdir(exist_ok=True)
    (OUT / "comparison.json").write_text(json.dumps(results, indent=2, ensure_ascii=False) + "\n")
    for e in results["engines"]:
        print(f"{e['engine']:10} checks {e['checks_passed']}/{e['checks_total']}  build {e['build']['seconds']}s ({e['build']['passes']} passes)  "
              f"identical rebuild {e['identical_rebuild']}  scaled {e['scaled']['pages']} pages in {e['scaled']['seconds']}s  "
              f"word space p95 {e['metrics']['word_space_em']['p95']} em  loose lines {e['metrics']['loose_lines']}  hyphenated {e['metrics']['hyphenated_lines']}")
    for f in results["fault_injection"]:
        print(f"fault: {f['fault']:45} caught={f['caught']}  ({', '.join(f['all_failures'][:3])})")


if __name__ == "__main__":
    main()
