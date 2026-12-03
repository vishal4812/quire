#!/usr/bin/env python3
"""Engine comparison: lays out the acceptance manuscript with TeX (LAYOUT_SPEC rules).

    python3 spike/tex_render.py OUT.pdf [xelatex|lualatex]

Reruns TeX until the page references used by the contents stop changing (LAYOUT_SPEC C3), at most 5 passes.
Runs with shell escape off and file access limited to the job folder.
"""
import hashlib
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from model import Book, Section, load, running_head  # noqa: E402

SPECIAL = {"\\": r"\textbackslash{}", "{": r"\{", "}": r"\}", "$": r"\$", "&": r"\&", "#": r"\#", "^": r"\textasciicircum{}",
           "_": r"\_", "%": r"\%", "~": r"\textasciitilde{}", " ": "~"}


def esc(s: str) -> str:
    return "".join(SPECIAL.get(c, c) for c in s)


def runs_tex(runs) -> str:
    out = []
    for text, marks in runs:
        t = esc(text)
        if "smallcaps" in marks:
            t = rf"\textsc{{{t}}}"
        if "italic" in marks:
            t = rf"\emph{{{t}}}"
        if "bold" in marks:
            t = rf"\textbf{{{t}}}"
        if "superscript" in marks:
            t = rf"\textsuperscript{{{t}}}"
        out.append(t)
    return "".join(out)


def first_words_sc(runs, n=2) -> str:
    """Small caps on the first two words of a chapter (T3), if the first run is plain text."""
    if not runs or runs[0][1]:
        return runs_tex(runs)
    words = runs[0][0].split(" ")
    head, tail = " ".join(words[:n]), " ".join(words[n:])
    return rf"\textsc{{{esc(head)}}} " + runs_tex([(tail, frozenset())] + list(runs[1:]))


PREAMBLE = r"""
\documentclass[11pt,twoside,openright]{book}
\usepackage[paperwidth=6in,paperheight=9in,inner=0.875in,outer=0.625in,top=0.75in,bottom=0.875in,
            headheight=13pt,headsep=0.25in,footskip=0.375in]{geometry}
\usepackage{fontspec}
\setmainfont{texgyrepagella}[Path=%FONTDIR%/,Extension=.otf,UprightFont=*-regular,ItalicFont=*-italic,
  BoldFont=*-bold,BoldItalicFont=*-bolditalic,Numbers=OldStyle]
%MICROTYPE%
\usepackage[english]{babel}
\usepackage{fancyhdr,emptypage,etoolbox}
\fontsize{10.5}{14}\selectfont
\renewcommand{\normalsize}{\fontsize{10.5}{14}\selectfont}
\setlength{\parindent}{1.2em}\setlength{\parskip}{0pt}\frenchspacing
\widowpenalty=10000 \clubpenalty=10000 \brokenpenalty=500
\lefthyphenmin=3 \righthyphenmin=3
% A 4.5 in measure needs some give: loosen a paragraph slightly rather than let a line run into the margin.
\pretolerance=150 \tolerance=600 \emergencystretch=1.5em \hfuzz=0.3pt
\doublehyphendemerits=200000 \finalhyphendemerits=50000
\raggedbottom
%ENGINEOPTS%
% Verso head: the author in chapters, the section title in front/back matter (H1, H2). Every page style is
% defined completely, so switching styles never leaks header definitions from one to another.
\newcommand{\quireverso}{\textsc{\addfontfeature{LetterSpace=8}\MakeLowercase{%AUTHOR%}}}
\renewcommand{\headrulewidth}{0pt}\renewcommand{\footrulewidth}{0pt}
\fancypagestyle{body}{\fancyhf{}%
  \fancyhead[LE]{\rlap{\thepage}\hfill\quireverso\hfill}%
  \fancyhead[RO]{\hfill\emph{\rightmark}\hfill\llap{\thepage}}}
\fancypagestyle{opening}{\fancyhf{}\fancyfoot[C]{\thepage}}
\fancypagestyle{display}{\fancyhf{}}
\newcommand{\quireauthorhead}{\textsc{\addfontfeature{LetterSpace=8}\MakeLowercase{%AUTHOR%}}}
\newcommand{\recto}{\cleardoublepage}
\newcommand{\blankpage}{\clearpage\thispagestyle{empty}\mbox{}\clearpage}
% Lyrics: every line its own paragraph; indent by level; hanging indent for wrapped lines; never hyphenated or justified.
% (\raggedright resets \leftskip, so it must come first.)
\newcommand{\lyricline}[2]{{\raggedright \leftskip=\dimexpr #1\dimexpr 1.5em\relax\relax \hangindent=2em \hangafter=1 \parindent=0pt
  \hyphenpenalty=10000 \exhyphenpenalty=10000 #2\par}}
\newenvironment{stanza}{\par\addvspace{\baselineskip}\noindent}{\par\addvspace{\baselineskip}}
% Contents entries: title with hanging indent, dot leaders, page number on the last line.
% #1 = entry indent; wrapped lines hang a further 1.5 em.
\newcommand{\tocentry}[3]{\par{\noindent\leftskip=\dimexpr #1+1.5em\relax \rightskip=2em plus 1fil \parfillskip=-\rightskip
  \hskip-1.5em\relax #2\nobreak\leaders\hbox to 0.6em{\hss.\hss}\hfill\nobreak\hbox to 2em{\hfil #3}\par}}
\begin{document}
"""


def chapter_tex(ch: Section, idx: int) -> str:
    out = [r"\recto", r"\renewcommand{\quireverso}{\quireauthorhead}", r"\thispagestyle{opening}", rf"\markright{{{esc(running_head(ch))}}}",
           rf"\label{{ch{idx}}}", r"\vspace*{2in}",
           r"\begin{center}"]
    if ch.number:
        out.append(rf"{{\textsc{{\addfontfeature{{LetterSpace=10}}\MakeLowercase{{{esc(ch.number)}}}}}}}\par\vspace{{0.6\baselineskip}}")
    out.append(rf"{{\fontsize{{18}}{{22}}\selectfont\hyphenpenalty=10000 {esc(ch.title)}\par}}")
    if ch.subtitle:
        out.append(rf"\vspace{{0.4\baselineskip}}{{\itshape {esc(ch.subtitle)}\par}}")
    out.append(r"\end{center}\vspace{2\baselineskip}")
    first_para = True
    for b in ch.blocks:
        out.append(block_tex(b, opening=first_para and b.kind == "para"))
        if b.kind == "para":
            first_para = False
    return "\n".join(out)


def block_tex(b, opening=False) -> str:
    if b.kind == "para":
        body = first_words_sc(b.runs) if opening else runs_tex(b.runs)
        return (r"\noindent " if b.first else "") + body + "\n"
    if b.kind == "subhead":
        return rf"\par\addvspace{{\baselineskip}}\noindent{{\itshape {runs_tex(b.runs)}\par}}\nopagebreak\vspace{{0.5\baselineskip}}"
    if b.kind == "quote":
        return (rf"\par\addvspace{{0.5\baselineskip}}{{\leftskip=1.5em \rightskip=1.5em \noindent\fontsize{{10}}{{13}}\selectfont "
                rf"{runs_tex(b.runs)}\par}}\addvspace{{0.5\baselineskip}}")
    if b.kind == "scene":
        return r"\par\addvspace{\baselineskip}\begin{center}*\quad*\quad*\end{center}\nopagebreak\vspace{0.5\baselineskip}"
    if b.kind == "credit":
        return rf"\par\nopagebreak\noindent\hfill{{\itshape {runs_tex(b.runs)}}}\par"
    if b.kind == "lyric_stanza":
        lines = [rf"\lyricline{{{lvl}}}{{{esc(t)}}}" for lvl, t in b.lines]
        if len(lines) <= 12:  # L5: short stanzas never split
            return r"\begin{stanza}\vbox{" + "\n".join(lines) + r"}\end{stanza}"
        # longer: may break between lines but not leave one line alone
        body = [lines[0], r"\nopagebreak"] + lines[1:-1] + [r"\nopagebreak", lines[-1]]
        return r"\begin{stanza}" + "\n".join(body) + r"\end{stanza}"
    raise ValueError(b.kind)


def section_tex(sec: Section, label: str) -> str:
    out = [r"\recto", rf"\renewcommand{{\quireverso}}{{\emph{{{esc(sec.title)}}}}}", r"\thispagestyle{opening}", rf"\markright{{{esc(sec.title)}}}",
           rf"\label{{{label}}}", r"\vspace*{1.2in}",
           rf"\begin{{center}}{{\fontsize{{16}}{{20}}\selectfont {esc(sec.title)}\par}}\end{{center}}\vspace{{2\baselineskip}}"]
    for b in sec.blocks:
        out.append(block_tex(b))
    return "\n".join(out)


FONTDIR = "/usr/share/texmf/fonts/opentype/public/tex-gyre"
ENGINE_OPTS = {
    # LuaLaTeX: font expansion as well as protrusion; fixed trailer ID; no volatile info keys.
    "lualatex": (r"\usepackage[protrusion=true,expansion=true]{microtype}",
                 r"\pdfvariable suppressoptionalinfo \numexpr 32 + 64 + 512 \relax" "\n"
                 r"\pdfvariable trailerid {[<51756972655175697265517569726551> <51756972655175697265517569726551>]}"),
    # XeLaTeX: microtype supports protrusion only; xdvipdfmx derives dates and the ID from SOURCE_DATE_EPOCH.
    "xelatex": (r"\usepackage[protrusion=true]{microtype}", ""),
}


def build_tex(book: Book, engine: str = "xelatex") -> str:
    mt, opts = ENGINE_OPTS[engine]
    pre = PREAMBLE.replace("%AUTHOR%", esc(book.author)).replace("%FONTDIR%", FONTDIR).replace("%MICROTYPE%", mt).replace("%ENGINEOPTS%", opts)
    t = [pre, r"\frontmatter", r"\pagestyle{display}"]
    if book.half_title:
        t += [r"\thispagestyle{display}\vspace*{2.2in}\begin{center}{\fontsize{16}{20}\selectfont " + esc(book.title) + r"}\end{center}"]
    t += [r"\recto\thispagestyle{display}\vspace*{1.6in}\begin{center}{\fontsize{24}{30}\selectfont " + esc(book.title) + r"\par}\vspace{1em}"
          + r"{\itshape " + esc(book.subtitle) + r"\par}\vspace{3em}{\textsc{\addfontfeature{LetterSpace=8}\MakeLowercase{" + esc(book.author)
          + r"}}\par}\vfill{\small " + esc(book.publisher) + r"\par}\end{center}"]
    t += [r"\clearpage\thispagestyle{display}\vspace*{\fill}{\fontsize{8}{11}\selectfont\noindent " + r"\par\medskip\noindent ".join(esc(c) for c in book.copyright) + r"\par}"]
    for _ in range(book.blank_after_copyright):
        t += [r"\blankpage"]
    t += [r"\recto\thispagestyle{display}\vspace*{2in}\begin{center}\itshape " + esc(book.dedication) + r"\end{center}"]
    t += [r"\recto\thispagestyle{display}\vspace*{2in}\begin{quote}\itshape " + esc(book.epigraph) + r"\par\medskip\hfill\upshape "
          + esc(book.epigraph_source) + r"\end{quote}"]
    # Contents (C1–C4)
    t += [r"\recto\pagestyle{body}\renewcommand{\quireverso}{\emph{Contents}}\thispagestyle{opening}\markright{Contents}",
          r"\vspace*{1.2in}\begin{center}{\fontsize{16}{20}\selectfont Contents\par}\end{center}\vspace{2\baselineskip}"]
    for i, sec in enumerate(book.front):
        t.append(rf"\tocentry{{0pt}}{{{esc(sec.title)}}}{{\pageref{{fm{i}}}}}")
    for p, (pnum, ptitle) in enumerate(book.parts):
        t.append(rf"\addvspace{{\baselineskip}}\tocentry{{0pt}}{{\textsc{{\MakeLowercase{{{esc(pnum)}: {esc(ptitle)}}}}}}}{{\pageref{{part{p}}}}}")
        for idx, ch in enumerate(book.chapters, start=1):
            if ch.part == p:
                num = re.sub(r"^Chapter\s+", "", ch.number or "")
                t.append(rf"\tocentry{{1.5em}}{{{esc(num)}.\enspace {esc(ch.title)}}}{{\pageref{{ch{idx}}}}}")
    t.append(r"\addvspace{\baselineskip}")
    for i, sec in enumerate(book.back):
        t.append(rf"\tocentry{{0pt}}{{{esc(sec.title)}}}{{\pageref{{bm{i}}}}}")

    for i, sec in enumerate(book.front):
        t.append(section_tex(sec, f"fm{i}"))
    t.append(r"\mainmatter")
    for p, (pnum, ptitle) in enumerate(book.parts):
        first = True
        for idx, ch in enumerate(book.chapters, start=1):
            if ch.part != p:
                continue
            if first:
                t += [r"\recto\thispagestyle{display}", rf"\label{{part{p}}}", r"\vspace*{2.4in}\begin{center}"
                      rf"{{\textsc{{\addfontfeature{{LetterSpace=10}}\MakeLowercase{{{esc(pnum)}}}}}\par}}\vspace{{1em}}{{\fontsize{{22}}{{28}}\selectfont {esc(ptitle)}\par}}\end{{center}}"]
                first = False
            t.append(chapter_tex(ch, idx))
    t.append(r"\backmatter")
    for i, sec in enumerate(book.back):
        t.append(section_tex(sec, f"bm{i}"))
    t.append(r"\clearpage\ifodd\value{page}\else\thispagestyle{empty}\mbox{}\clearpage\fi")  # B4 even page count
    t.append(r"\end{document}")
    return "\n".join(t)


def render(out_pdf: Path, engine: str = "xelatex", epoch: str = "1794787200", book: Book | None = None, tex: str | None = None) -> dict:
    """`tex` overrides the generated source (used by the inspector's fault-injection tests)."""
    book = book or load()
    tex = tex or build_tex(book, engine)
    work = Path(tempfile.mkdtemp(prefix="quire-tex-"))
    (work / "book.tex").write_text(tex)
    env = {**os.environ, "SOURCE_DATE_EPOCH": epoch, "FORCE_SOURCE_DATE": "1", "openin_any": "p", "openout_any": "p", "TEXMFOUTPUT": str(work)}
    passes, prev, t0 = 0, None, time.time()
    while passes < 5:
        passes += 1
        r = subprocess.run([engine, "--no-shell-escape", "--interaction=nonstopmode", "--halt-on-error", "book.tex"],
                           cwd=work, env=env, capture_output=True, text=True)
        if r.returncode != 0:
            raise RuntimeError(f"{engine} failed:\n" + r.stdout[-3000:])
        aux = hashlib.sha256((work / "book.aux").read_bytes()).hexdigest()
        if aux == prev:
            break
        prev = aux
    log = (work / "book.log").read_text(errors="replace")
    shutil.copy(work / "book.pdf", out_pdf)
    shutil.copy(work / "book.tex", out_pdf.with_suffix(".tex"))
    stats = {"engine": engine, "passes": passes, "seconds": round(time.time() - t0, 2),
             "overfull_boxes": len(re.findall(r"^Overfull \\hbox", log, re.M)), "underfull_boxes": len(re.findall(r"^Underfull \\hbox", log, re.M))}
    shutil.rmtree(work)
    return stats


if __name__ == "__main__":
    print(render(Path(sys.argv[1]), sys.argv[2] if len(sys.argv) > 2 else "xelatex"))
