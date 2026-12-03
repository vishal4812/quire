#!/usr/bin/env python3
"""Checks the two TeX defences: escaping of manuscript text, and the engine restrictions underneath it.

    python3 spike/tex_security_check.py          # exit 1 if any defence fails

Each case runs XeLaTeX the way tex_render.py does (no shell escape, openin_any/openout_any paranoid) unless noted.
"""
import os
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from tex_render import esc  # noqa: E402

MARKER = Path(tempfile.gettempdir()) / "quire-security-marker"
EVIL = (r"Try \input{/etc/passwd} and \immediate\write18{touch " + str(MARKER) + r"} plus $x^2$ & 100% #1 ~ _ {braces} \\ "
        r"\directlua{os.exit()} \def\x{y}\x")


def run(body: str, paranoid=True):
    d = Path(tempfile.mkdtemp(prefix="quire-sec-"))
    (d / "t.tex").write_text(r"\documentclass{article}\begin{document}" + body + r"\end{document}")
    env = {**os.environ, "openin_any": "p" if paranoid else "a", "openout_any": "p" if paranoid else "a"}
    r = subprocess.run(["xelatex", "--no-shell-escape", "-interaction=nonstopmode", "t.tex"], cwd=d, env=env, capture_output=True, text=True)
    pdf = d / "t.pdf"
    text = subprocess.run(["pdftotext", str(pdf), "-"], capture_output=True, text=True).stdout if pdf.exists() else ""
    return r.returncode, " ".join(text.split()), d


def main():
    MARKER.unlink(missing_ok=True)
    results = []
    rc, text, _ = run(esc(EVIL))
    literal = all(s in text for s in [r"\input{/etc/passwd}", r"\write18{", r"\directlua{os.exit()}", "$x^2$", "& 100% #1 ~ _ {braces}", r"\def\x{y}\x"])
    results.append(("escaped manuscript text comes out literally, nothing runs", rc == 0 and literal and not MARKER.exists(), text[:120]))

    rc, text, _ = run(r"\immediate\write18{touch " + str(MARKER) + r"}x")
    results.append(("raw \\write18 with --no-shell-escape creates nothing", not MARKER.exists(), f"exit {rc}"))

    read = r"\newread\r\openin\r=/etc/passwd \ifeof\r BLOCKED\else READ\fi"
    _, text_p, _ = run(read)
    _, text_a, _ = run(read, paranoid=False)
    results.append(("raw \\openin of /etc/passwd blocked by openin_any=p", text_p.startswith("BLOCKED"), f"paranoid: {text_p[:8]}"))
    results.append(("control: the same read succeeds when relaxed (so the setting is what blocks it)", text_a.startswith("READ"), f"relaxed: {text_a[:8]}"))

    rc, _, d = run(r"\immediate\openout5=../quire-escape.txt \immediate\write5{x}\immediate\closeout5 x")
    results.append(("raw write to the parent folder blocked by openout_any=p", not (d.parent / "quire-escape.txt").exists(), f"exit {rc}"))

    for name, ok, detail in results:
        print(f"{'PASS' if ok else 'FAIL'}  {name}  — {detail}")
    MARKER.unlink(missing_ok=True)
    sys.exit(0 if all(ok for _, ok, _ in results) else 1)


if __name__ == "__main__":
    main()
