# Architecture

Decisions made 2026-11-16 at the end of Milestone 1. The engine decision is backed by [ENGINE_COMPARISON.md](ENGINE_COMPARISON.md). Everything here describes what will be built. Only the spike code in `spike/` exists so far.

## Pipeline

```
DOCX upload
  → 1 intake        size and type limits; reject .docm or macros; zip safety
  → 2 read          python-docx + raw OOXML (lxml) → paragraphs, styles, runs, unsupported parts
  → 3 validate      STYLE_CONTRACT errors E…/warnings W…; font coverage → validation report
  → 4 model         Book (front, parts, chapters, blocks, runs) as versioned JSON
  → 5 render        template "classic" v1: Python writes TeX from the model, with all text escaped
  → 6 typeset       XeLaTeX in a job sandbox, rerun until contents references settle (≤ 5)
  → 7 inspect       independent QA checker on the PDF (LAYOUT_SPEC rules) + page images
  → 8 report        PDF + QA report (JSON and HTML) + validation report, stored with the job
```

- **Errors stop the job before layout.** Steps 2–3 never pass a manuscript they can't represent: unknown style, table, image, footnote, unsupported character. Each problem names its paragraph and the fix (Q02, Q03).
- **The intermediate model is the contract between parsing and layout.** It is plain data, has a schema version, and is stored with the job. Renderers never see DOCX, and the parser never knows about pages. A second template, or a second engine, is a second renderer from the same model.
- **The QA checker is independent of the renderer.** It reads the PDF, the model and expectations derived from the model. It never reads TeX or renderer state. It runs on every job, not just in tests; Milestone 1 showed it catches faults that a renderer believes it handled (see the fault-injection table).

## Components (planned package layout)

| Module | Responsibility | Milestone |
| --- | --- | --- |
| `quire/contract.py` | The style names, aliases and rules of STYLE_CONTRACT as data, so docs and code cannot drift | 2 |
| `quire/docx_reader.py` | python-docx + lxml; paragraphs with style, runs, tabs and soft breaks; detects tables, images, footnotes, comments, tracked changes, section breaks | 2 |
| `quire/validate.py` | E001–E041 / W010–W032; font coverage by fontTools | 2 |
| `quire/model.py` | Book model dataclasses, JSON (de)serialisation, schema version | 2 |
| `quire/render_tex.py` + `quire/templates/classic/` | Model → TeX; one escaping function; template version | 3 |
| `quire/typeset.py` | Runs the TeX engine in the sandbox; rerun loop; log parsing (overfull boxes, warnings) | 3 |
| `quire/qa.py` | The inspector, grown from `spike/inspect_pdf.py`; page images by pdftoppm | 3 |
| `quire/jobs.py` | Job table, worker loop, retries, clean-up | 4 |
| `quire/web/` | Upload, validation report, preview pages, downloads, settings | 4 |

## Technology choices

| Concern | Choice | Why |
| --- | --- | --- |
| Language | Python 3.13 | DOCX (python-docx), font (fontTools) and PDF (pdfplumber, pypdf) tooling all in one language |
| DOCX reading | python-docx 1.2.0 + lxml 6.1.3 | python-docx's parser already disables entity resolution (`resolve_entities=False`); lxml for parts python-docx doesn't model (footnotes, comments, tracked changes) |
| Layout engine | XeLaTeX (TeX Live, pinned) | Measured: same structure as ReportLab, much better justification, real OpenType features ([comparison](ENGINE_COMPARISON.md)) |
| Font | TeX Gyre Pagella 2.501, loaded by file path. Licence: GUST Font License, which is the LaTeX Project Public License 1.3c plus a request (not a requirement) to rename modified fonts. It permits use, including commercial use, and embedding in PDFs. | Wide Latin coverage; loading by path means the output doesn't depend on system font configuration. The ReportLab spike's converted TrueType copy is a modified font: it stays in a git-ignored local cache and is never distributed. |
| PDF inspection | pdfplumber 0.11.10, pypdf 6.17.0, poppler 24.02 (pdffonts, pdftoppm) | Independent of the engine |
| Jobs | SQLite job table + a worker process (one machine) | Matches the target scale (one press, batch of books); no broker to run; can move to a real queue later behind `jobs.py` |
| Web | Starlette 1.7 + uvicorn 0.54 (both installed), Jinja2 templates | A small app; FastAPI isn't needed for a handful of pages |
| Tests | pytest 9.1 | |

## Reproducibility (P3)

**Reproducibility key:** model hash + settings + template version + engine version + font file hashes. The same key must give a byte-identical PDF. Measured in Milestone 1: a rebuild in a different folder was identical.

How the output is pinned:
- Creation date from the job's settings (`SOURCE_DATE_EPOCH`, `FORCE_SOURCE_DATE`), never the clock.
- Fixed document ID: xdvipdfmx derives it from `SOURCE_DATE_EPOCH`. LuaLaTeX would set `\pdfvariable trailerid`.
- Fonts loaded by path from the pinned installation.
- No timestamps or temporary paths in the output (checked).

The QA report records the key and the PDF's sha256.

## Security

- **Intake.**
  - At most 20 MB upload; unpacked-size and entry-count limits on the DOCX zip.
  - `.docm` and anything containing `vbaProject.bin` is rejected.
  - XML is parsed with entity resolution off.
- **TeX.** Defence in depth, each layer measured in Milestone 1:
  1. Every manuscript string goes through one escaping function, with tests for every TeX special character and for command-like text.
  2. `--no-shell-escape`.
  3. `openin_any=p` and `openout_any=p`.
  4. One fresh job folder per run, deleted afterwards.
  5. The worker runs without network access, as an unprivileged user, with a time limit (proposed: 120 s per pass) and a memory limit.
- **Data.** Manuscripts are authors' unpublished work. Jobs and files are deleted after a retention period (proposed: 30 days, configurable). Every job is scoped to its owner (Milestone 4).

## Templates and versions

- A template is code plus settings: the TeX generator, page geometry and type sizes from LAYOUT_SPEC.
- It has a version (`classic` 1.0). A change that can move a line break gets a new version, so old jobs can be rebuilt exactly.
- Settings a user may change are validated against a fixed list (for example, author name in the verso head, contents depth).
- There is no free-form TeX from users, ever.

## Simulators and live parts

None of the pipeline is simulated. Nothing calls KDP or any other outside service. The QA report is **Quire's own check against the KDP rules we can measure; it is not KDP's previewer or acceptance**. The report and the UI must say so.

## What would change this design

| If this happens | Then |
| --- | --- |
| LuaLaTeX measures better once runnable | Switch engines (settings are already isolated per engine) |
| Many concurrent users | Replace the SQLite queue with a broker behind `jobs.py` |
| A template needs features TeX makes hard (for example, complex grids) | That template gets a separate renderer from the same model |
