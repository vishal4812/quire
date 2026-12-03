# Milestone 1 evidence: input contract

Recorded 2026-11-16. This covers the "Before implementation" stage and Milestone 1 of the [build plan](../BUILD_PLAN.md).

## Scope delivered

| Item | Where |
| --- | --- |
| Product name, scope, users, user stories Q01–Q24, targets, non-goals | [PRODUCT_SPEC.md](PRODUCT_SPEC.md) |
| Supported-style specification: every style, alias, inline format, error and warning | [STYLE_CONTRACT.md](STYLE_CONTRACT.md) |
| Layout rules with IDs (G, T, S, B, H, F, C, L, P), mapped to the KDP requirements checked on 2026-11-16 | [LAYOUT_SPEC.md](LAYOUT_SPEC.md) |
| Original acceptance manuscript (fictional), built reproducibly, with machine-readable expectations | [samples/](../samples/): `acceptance_content.py`, `build_acceptance.py`, `acceptance/night-ferry-songbook.docx`, `acceptance/expected.json` |
| Layout engine comparison, measured, with the decision | [ENGINE_COMPARISON.md](ENGINE_COMPARISON.md), [spike/](../spike/) |
| Independent PDF inspector (the start of the Milestone 3 QA checker), tested by fault injection | [spike/inspect_pdf.py](../spike/inspect_pdf.py), [spike/compare.py](../spike/compare.py) |
| TeX security check | [spike/tex_security_check.py](../spike/tex_security_check.py) |
| Architecture: pipeline, modules, versions, reproducibility, security, templates | [ARCHITECTURE.md](ARCHITECTURE.md) |

## The acceptance manuscript

*The Night Ferry Songbook* by Elin Varga, a fictional book from the fictional "Quire Sample Editions". All text is original, and the prose is generated deterministically from a fixed seed.

**Size:** 480 paragraphs, 27,042 words, 42 chapters in 3 parts, 48 contents entries.

**Difficult cases it contains:**
- **Front matter:** half title, title page, copyright page, dedication, epigraph, and one front matter section.
- **Intentional blank page:** after the copyright verso, where it is observable as an extra blank recto. It was first placed after the dedication, where a blank verso appears anyway, so the test could not have shown whether the rule works; it was moved for that reason.
- **Long contents:** 2 pages, so the contents length shifts the pagination.
- **Long titles:** a 125-character chapter title with no `Running Head` (it must be shortened with "…"), and a chapter with an explicit `Running Head`.
- **Lyrics:**
  - 31 lines in 5 stanzas, with indent levels 0–2;
  - one line that wraps;
  - soft line breaks;
  - a 16-line stanza that may split;
  - a lyric credit.
- **Inline formatting:** bold, italic, small caps and superscript; a block quote, a subhead and scene breaks.
- **Unusual paragraphs:** a 60-sentence paragraph, and chapters from 2 to 16 paragraphs long.
- **Accented text:** French, German, Polish, Czech, Vietnamese and Turkish. Every character is checked against the font when the file is built. Greek with accents was removed after this check found that Pagella lacks those characters; STYLE_CONTRACT now says so.

```
$ python3 samples/build_acceptance.py
Wrote 480 paragraphs, 27042 words, 42 chapters in 3 parts, 31 lyric lines; contents entries: 48.
$ python3 samples/build_acceptance.py --check
Acceptance manuscript is up to date.
```

The DOCX is byte-identical on every build (sha256 `8198a28775a90066…`; zip timestamps fixed, volatile dates removed).

## Engine comparison: results

`python3 spike/compare.py` (2 vCPU, XeTeX from TeX Live 2023, ReportLab 5.0.1):

```
xelatex    checks 32/32  build 2.43s (2 passes)  identical rebuild True  scaled 382 pages in 5.5s  word space p95 0.38 em  loose lines 0    hyphenated 143
reportlab  checks 32/32  build 0.75s (2 passes)  identical rebuild True  scaled 382 pages in 1.91s word space p95 0.609 em loose lines 169  hyphenated 0
fault: chapters may start on versos                    caught=True
fault: contents built in one pass (stale numbers)      caught=True
fault: lyric indent lost (\raggedright after \leftskip) caught=True
fault: lyrics justified (no \raggedright)              caught=True
fault: running head on blank pages                     caught=True
fault: verso head shows the title                      caught=True
fault: text runs into the margin                       caught=True
fault: a paragraph dropped                             caught=True
```

**Decision: XeLaTeX.** The reasons and trade-offs are in [ENGINE_COMPARISON.md](ENGINE_COMPARISON.md). Page images: [compare-spread.png](images/compare-spread.png), [compare-details.png](images/compare-details.png).

## TeX security

```
$ python3 spike/tex_security_check.py
PASS  escaped manuscript text comes out literally, nothing runs
PASS  raw \write18 with --no-shell-escape creates nothing
PASS  raw \openin of /etc/passwd blocked by openin_any=p
PASS  control: the same read succeeds when relaxed (so the setting is what blocks it)
PASS  raw write to the parent folder blocked by openout_any=p
```

## Problems found and fixed during the milestone

| Found by | Problem | Fix |
| --- | --- | --- |
| Font coverage check | Accented Greek (ά) not in Pagella | Removed it from the sample; STYLE_CONTRACT corrected |
| Reviewing the test design | Intentional blank page placed where it could not be observed | Moved after the copyright verso; S5 rule made precise; expectations record its position |
| First TeX build | LuaLaTeX cannot run here (luaotfload missing; installs blocked) | Renderer made engine-agnostic; XeLaTeX measured; LuaLaTeX left as "revisit" |
| Page image | Whole book set ragged: the contents macro set `\rightskip` outside a group | Grouped the macro |
| Page image | No running heads: the empty "display" page style cleared shared header definitions | Every page style defined completely |
| TeX log | 27 overfull lines (up to 17 pt) | Moderate `\tolerance` + `\emergencystretch`; 0 overfull lines |
| Inspector L2 | Lyric indents missing: `\raggedright` resets `\leftskip` | Order swapped; kept as a fault-injection case |
| Inspector, then images | TeX hyphen ladders; contents chapter entries unindented; wide sentence spacing; block quote margins not 1.5 em | `\doublehyphendemerits`; macro fixed; `\frenchspacing`; explicit margins |
| Inspector | ReportLab referenced Helvetica without embedding it; doubled stanza gaps | Initial font set to Pagella; one gap per stanza |
| Fault injection | A fault that justified lyrics passed every check | New L1 check: wrapped lyric lines must be ragged |
| Self-review of the inspector | Drop folios measured from the page centre, not the text-block centre; folio stripping removed a word; the contents page counted as an opening; a superscript read as its own line; orphan check counted chapter-end pages | Each fixed and re-run on both engines |

## What was not verified

- **LuaLaTeX output:** not built or measured (see above).
- **No KDP upload.** Subset embedding (KDP *recommends* full embedding) and plain PDF instead of PDF/X-1a are open questions for Milestone 5.
- **No professional typographic review.** Line quality is a measured proxy (word-space distribution, loose lines) plus my visual check.
- **No real author's manuscript.** The acceptance book is constructed. Word files made by Word itself, not python-docx, have not been tested; that belongs to Milestone 2.
- **Heuristic checks.** Widows, orphans and hyphen ladders are judged from extracted text positions and can miss cases.
- **The DOCX reader, validator and model.** These are Milestone 2. The spike's model is built directly from the content source, not from the DOCX. The inspector's text check does read the real DOCX.
- **Engine timings come from this cloud container.** The comparison between the two engines is fair; the absolute numbers will differ on other hardware.
