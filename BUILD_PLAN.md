# Build plan for DOCX Publishing System

Build in the following order. Milestone 1 is complete (2026-11-16); Milestones 2–5 are pending. The application package (`quire/`) has not been created yet. A first release is a checkpoint, not permission to drop the remaining defined features.

## Before implementation

- [x] Choose our original product name and confirm rights for any reused assets/code. Working name Quire (trademark check before launch); no code reused; font licence checked ([ARCHITECTURE](docs/ARCHITECTURE.md)).
- [x] Turn the README scope into user stories, data fields, permission rules, and observable acceptance criteria. ([PRODUCT_SPEC](docs/PRODUCT_SPEC.md))
- [x] Resolve listed design decisions; distinguish live adapters from simulators. No simulators; the QA report is not KDP's check ([ARCHITECTURE](docs/ARCHITECTURE.md)).
- [x] Decide supported browsers/devices, data sizes, environments, and measurable performance targets. ([PRODUCT_SPEC](docs/PRODUCT_SPEC.md))
- [x] Set up version control and the application structure only after the architecture is selected; record dependency/service versions then. Architecture and versions in [ARCHITECTURE](docs/ARCHITECTURE.md); the package itself is created in Milestone 2.

## Milestone 1 Input contract

- [x] Write our own supported-style specification and acceptance manuscript; compare layout engine capabilities. ([STYLE_CONTRACT](docs/STYLE_CONTRACT.md), [LAYOUT_SPEC](docs/LAYOUT_SPEC.md), [samples](samples/), [ENGINE_COMPARISON](docs/ENGINE_COMPARISON.md))
- [x] Record the implemented scope, acceptance evidence, and remaining limitations before closing this milestone. ([evidence](docs/MILESTONE_01_EVIDENCE.md))

## Milestone 2 Parsing

- [ ] Convert supported DOCX styles into a validated document model with actionable rejection messages.
- [ ] Record the implemented scope, acceptance evidence, and remaining limitations before closing this milestone.

## Milestone 3 Pagination

- [ ] Implement print dimensions, recto starts, headers, numbering, lyrics, and stable contents generation.
- [ ] Record the implemented scope, acceptance evidence, and remaining limitations before closing this milestone.

## Milestone 4 Product workflow

- [ ] Add queued jobs, preview/download, configuration, and failure recovery.
- [ ] Record the implemented scope, acceptance evidence, and remaining limitations before closing this milestone.

## Milestone 5 Release

- [ ] Inspect sample books visually, verify PDF properties, document limits, and package deployment.
- [ ] Record the implemented scope, acceptance evidence, and remaining limitations before closing this milestone.

## First implementation task

Done in Milestone 1: [the acceptance manuscript](samples/). Next: the Milestone 2 DOCX reader and validator.

## Evidence and progress

Link test output, deployment instructions, evaluation results, and demo assets here as they exist. Do not invent completion dates or check boxes merely because code was generated.

- Current milestone: Milestone 2 (Parsing), next. Milestone 1 complete 2026-11-16.
- Repository/application: specs, acceptance manuscript and engine spike in this folder; application package not created yet.
- Demo URL: Not deployed.
- Test/evaluation evidence: [Milestone 1 evidence](docs/MILESTONE_01_EVIDENCE.md): both engines 32/32 inspector checks; 8/8 injected faults caught; identical rebuilds; TeX security check 5/5.
- Blocking access: See README; no live provider access has been verified.

Update [the master tracker](../PROJECT_TRACKER.csv) after each milestone. Keep demo readiness, ready-made product readiness, and production integration readiness separate.
