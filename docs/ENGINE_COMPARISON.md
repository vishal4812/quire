# Layout engine comparison

Run 2026-11-16 on the acceptance manuscript, *The Night Ferry Songbook*: 27,042 words, 42 chapters in 3 parts, 31 lyric lines, 48 contents entries. Both engines got the same book through the same small intermediate model ([spike/model.py](../spike/model.py)). An independent inspector ([spike/inspect_pdf.py](../spike/inspect_pdf.py)) judged both PDFs. It reads only the PDF, the source DOCX and [expected.json](../samples/acceptance/expected.json).

Reproduce with `python3 samples/build_acceptance.py && python3 spike/compare.py && python3 spike/make_images.py`. The raw results are in [spike/results/comparison.json](../spike/results/comparison.json). Both PDFs are in [spike/results/](../spike/results/).

**Decision: TeX, run as XeLaTeX, is the layout engine for v1.** The page-structure rules came out the same in both engines. TeX wins clearly on line quality and on the font's typographic features, which is what a book interior is judged on. The costs of TeX (a large dependency, an injection surface, error messages that are hard to read) can be contained, and how is set out below.

## Candidates

| | XeLaTeX | ReportLab |
| --- | --- | --- |
| Version measured | XeTeX 3.141592653-2.6-0.999995 (TeX Live 2023/Debian), xdvipdfmx 20220710 | ReportLab 5.0.1 (Python 3.13.18) |
| How the spike drives it | Python writes TeX from the model ([tex_render.py](../spike/tex_render.py)): `book` class, geometry, fontspec, microtype, fancyhdr, emptypage | Python builds platypus flowables ([rl_render.py](../spike/rl_render.py)): recto/verso templates by page parity, a recto-break action, page decoration |
| Font | TeX Gyre Pagella OpenType (CFF), loaded by file path | The same font, converted to TrueType outlines with fontTools, because ReportLab embeds TrueType only |
| Contents | `\label`/`\pageref`; reruns until the `.aux` file stops changing (at most 5) | Builds again with the previous pass's page numbers until they stop changing (at most 5) |

**LuaLaTeX** was the first choice on paper, because of font expansion and Lua access to line and page data. It could not be run here: its font loader, luaotfload (Debian package texlive-luatex), is not installed, and package installs are blocked in this environment. The renderer is written for either engine (`tex_render.py OUT.pdf lualatex`), but LuaLaTeX output has **not** been measured. See "Revisit" below.

## Results

Both engines pass all **32** inspector checks on the acceptance book. The checks cover:
- page size and an even page count;
- blank-page runs and blank pages carrying nothing;
- every opening found and on a recto, with the blank verso after part pages and the intentional blank page;
- drop folios; roman and arabic folios on the correct parity;
- running heads, including the shortened title with "…";
- all 48 contents numbers equal to the real pages, and the "Contents" head on the continuation page;
- lyric lines, indents, hanging wraps, ragged setting and unsplit stanzas;
- every manuscript paragraph present in order;
- no text outside the text block; smallest text at least 7 pt;
- fonts embedded; no bookmarks, annotations or forms;
- hyphen ladders, widows and orphans (these last three are heuristic).

| Measure | XeLaTeX | ReportLab |
| --- | --- | --- |
| Inspector checks | 32/32 | 32/32 |
| Pages (blank pages) | 142 (27) | 142 (26) |
| Layout passes for final contents numbers | 2 | 2 |
| Build time, acceptance book (2 vCPU, all passes) | 2.4 s | 0.7 s |
| Build time, 3× book, 382 pages | 5.5 s | 1.9 s |
| Rebuild in another folder byte-identical | yes | yes |
| PDF size | 224 KB | 228 KB |
| Fonts | 3, CFF (CID Type 0C), subset-embedded | 3, TrueType, subset-embedded |
| Lines over the measure (TeX log) | 0 | n/a (the inspector found none outside the text block) |
| **Loose justified lines** (mean word space over 0.5 em) | **0** | **169** |
| **Word space in full justified lines**: median / 95th / 99th percentile | **0.27 / 0.38 / 0.44 em** | 0.34 / 0.61 / 0.74 em |
| Hyphenated line ends | 143, no runs of 3 or more | 0 (no hyphenation available) |
| True small caps, old-style figures, ligatures, kerning | yes, from the font's OpenType features | no; small caps are imitated with smaller capitals, and figures are lining |

Speed target: under 60 s for 300 pages on 2 vCPU (PRODUCT_SPEC). Both engines are far inside it. Speed is not a deciding factor.

![Body spread, both engines](images/compare-spread.png)

![Chapter opening, lyric page and contents, both engines](images/compare-details.png)

What the images show:
- **Line breaking.** TeX's line breaking (Knuth–Plass, plus hyphenation) gives even spacing. ReportLab's first-fit breaking without hyphenation leaves visibly gappy lines (see the "metronomes … strawberries" paragraph).
- **Small caps.** TeX has real small caps ("The first", "twenty-three"); ReportLab's imitation is heavier.
- **Figures.** TeX uses old-style figures in folios and contents.
- **Structure.** Contents, running heads, lyrics and the chapter opening are structurally the same in both.

## Is the inspector worth trusting? Fault injection

A clean pass means something only if the inspector fails broken books. `compare.py` builds 8 deliberately faulty TeX versions. **The inspector caught all 8**, each on the rule it should:

| Injected fault | Failed rule |
| --- | --- |
| Chapters may start on versos (`\clearpage` for `\cleardoublepage`) | S1–S4 recto openings (and S2, S5) |
| Contents from a single pass (numbers not final) | C3 contents numbers, C1 entry count |
| Lyric indent lost (`\raggedright` after `\leftskip`; this was a real bug found during the spike) | L2 lyric indents |
| Lyrics justified | L1 ragged lyric lines |
| Running heads on blank pages (no `emptypage`) | B1 blank pages carry nothing |
| Verso head shows the title, not the author | H1/H2 running heads |
| Strict line breaking, text into the margin | G2 text block |
| One paragraph dropped | Q-text every paragraph present |

The spike also found problems that the checks did not catch at first, which are now fixed:
- **Inspector bugs** (drop folios measured from the page centre; folio stripping; the contents page mistaken for an opening).
- **Typographic faults** that only the page images showed: unindented chapter entries in the TeX contents, TeX's wide sentence spacing, and doubled stanza gaps in ReportLab.

Lesson for Milestone 3: **the QA report needs page images for human review as well as automatic checks.**

## TeX security (measured)

A TeX engine runs a programming language, so manuscript text must never become TeX code. Two layers were tested ([evidence](MILESTONE_01_EVIDENCE.md#tex-security)):
1. **Escaping.** Every text string goes through one escaping function. A paragraph containing `\input{/etc/passwd}`, `\write18{…}`, `\directlua{…}`, `$`, `&`, `%`, `#`, `~`, `_`, `{}` and `\\` came out as literal text, and nothing ran.
2. **Engine restrictions, in case escaping is ever bypassed.**
   - With `--no-shell-escape`, a raw `\write18{touch …}` created no file.
   - With `openin_any=p`, a raw `\openin` of `/etc/passwd` was blocked. With the restriction relaxed (`openin_any=a`), the same read succeeded, so the setting is what does the work.
   - With `openout_any=p`, a write to the parent folder failed.

Production adds a third layer: the TeX run happens in a throwaway job folder in a worker with no network, under a time limit (ARCHITECTURE).

## Trade-offs accepted with TeX

| Cost | How it is contained |
| --- | --- |
| A large system dependency (TeX Live), so results depend on its version | Pin the TeX Live version in the worker image. The engine version is part of the reproducibility key (P3) and is printed in the QA report. |
| Injection surface | Single escaping function with tests; shell escape off; `openin_any`/`openout_any` paranoid; job sandbox (above) |
| Error messages are hard to read | Validation happens before TeX (Milestone 2), so TeX should only see valid models. A TeX failure is an internal error: it is logged with the log tail, and the user sees a plain message. |
| Page decisions live in TeX macros, not Python | The independent inspector checks the outcome on every job, not just in tests |
| XeLaTeX's microtype does protrusion only (no font expansion) | The measured line quality is already good without it. LuaLaTeX would add expansion. |

ReportLab's advantages are real: pure Python, about 3× faster, no injection surface, page-level control. They don't outweigh visibly worse justified text in a product whose output is a book.

## Revisit

- **LuaLaTeX** once a TeX Live with luaotfload is available (the pinned worker image, Milestone 4 or 5). Run `spike/compare.py` with it and switch only if it passes every check and measures better. The engine-specific settings are already isolated (`ENGINE_OPTS`).
- **Hyphenation in ReportLab** (pyphen) would narrow the line-quality gap. It would not add OpenType features, so it doesn't change the decision.

## Limits of this comparison

- **One template, one book, one font.** The heuristic checks (widows, orphans, ladders) work from extracted text positions and can miss cases.
- **Typographic quality.** The figures are a proxy (word-space distribution, loose lines) plus a visual look, not a professional typographer's review.
- **Printer acceptance.** Neither PDF has been uploaded to KDP. Subset embedding and plain PDF (not PDF/X-1a) remain open questions (LAYOUT_SPEC "Known gaps"), for Milestone 5.
