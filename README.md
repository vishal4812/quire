# Quire: DOCX to paperback PDF

Convert explicitly structured Word manuscripts into consistent 6 by 9 inch paperback interiors.

Status: In progress. Milestone 1 (input contract) complete, 2026-11-16. Planning date: 2026-10-10.
Working product name: **Quire**. Layout engine: **XeLaTeX**, chosen by a measured comparison. Nothing is deployed, and the DOCX reader, validator and job workflow are not built yet.
This is an independent side project. It is not built for any client or employer.

## Proposed implementation

Proposed: Python DOCX parsing, an intermediate document model, an evaluated PDF layout engine, job runner, and optional upload/download UI.
Select exact library versions, hosting services, and provider terms at implementation time. This plan does not provision paid services.

## Full planned scope

- Documented input style contract, manuscript validation, clear errors, and an intermediate representation of book structure.
- 6 by 9 inch page layout, recto/verso handling, intentional blank pages, and chapter starts on recto pages.
- Running headers, page numbering, front/back matter, font embedding, and preserved lyric line breaks/indentation.
- Automatic table of contents with final page references after pagination settles.
- Batch or queued conversion, downloadable PDF and validation report, versioned templates, and reproducible settings.
- Preview/QA workflow and a curated acceptance manuscript covering difficult layout cases.

## Access and dependencies

- The acceptance manuscript, style contract and layout rules in this repository are original.
- Choose licensed fonts and validate current printer/KDP requirements before marketing output as ready for submission.

## Scope limits

- Guarantee supported structured inputs only; arbitrary DOCX fidelity and automatic publisher acceptance are outside a credible guarantee.

## Where things are

- [docs/](docs/README.md) — product spec, style contract, layout rules, engine comparison, architecture, milestone evidence.
- [samples/](samples/) — the original fictional acceptance manuscript, *The Night Ferry Songbook*, with its build script and expectations.
- [spike/](spike/) — the Milestone 1 engine comparison: two renderers, the independent PDF inspector, fault injection and a TeX security check.

```
python3 samples/build_acceptance.py      # build the acceptance DOCX + expected.json
python3 spike/compare.py                 # both engines, inspector, determinism, timing, fault injection
python3 spike/make_images.py             # side-by-side page images
python3 spike/tex_security_check.py      # TeX escaping and sandbox checks
```

Requires Python 3.12 or later with python-docx, fontTools, pdfplumber, pypdf, ReportLab and Pillow; TeX Live with XeLaTeX, fontspec, microtype, fancyhdr and emptypage; TeX Gyre Pagella; and poppler-utils.

## Next task

Milestone 2: the DOCX reader, validator (error and warning codes from the style contract) and versioned book model, tested against the acceptance manuscript and deliberately broken variants.

## Project files

- [Build plan](BUILD_PLAN.md) — sequential milestones and first implementation task.
- [Acceptance checklist](ACCEPTANCE_CHECKLIST.md) — functional checks and separate demo, product, and live-integration readiness.

## License

MIT. See [LICENSE](LICENSE). Third-party components and fonts: [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
