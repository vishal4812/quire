# Acceptance checklist for DOCX Publishing System

Every box starts unchecked. A completed demo proves the stated demo scope; a ready-made product also needs installability, licensing, and support documentation. Production claims require the appropriate live validation.

## Project specific checks

- [ ] Every chapter starts on an odd/recto page; blank pages and running headers follow the documented policy.
- [ ] Contents page numbers match final chapter pages, including a long contents section that changes pagination.
- [ ] Fonts are embedded and licensed for the intended use; page size, margins, and line breaks pass inspection.
- [ ] Unsupported structures produce clear validation messages instead of silently losing manuscript text.
- [ ] Repeated conversion of the same input/settings gives equivalent layout; long and multilingual text cases follow the supported contract.

## Engineering and handover

- [ ] Full defined scope implemented, or explicit unsupported features listed; remaining milestones stay visible.
- [ ] Input validation, authentication/authorization where relevant, error handling, and sensitive-data access tested.
- [ ] Critical happy paths and failure/retry paths have recorded test evidence.
- [ ] Secrets use environment/configuration stores; no live keys or private client data in source or screenshots.
- [ ] Persistent state has migration/setup instructions and a verified backup/restore procedure where applicable.
- [ ] Clean installation and startup verified by following the delivered instructions.
- [ ] Deployment, configuration, dependency versions, service accounts, known limits, and operational costs documented.

## Portfolio ready

- [ ] Working demo with fictional data and access controls appropriate to a public demonstration.
- [ ] Original branding, screenshots, a walkthrough, and a case study describing actual implemented work.
- [ ] Personal/independent project label; no invented client, user-count, income, or performance claims.
- [ ] Simulated integrations and externally blocked features disclosed prominently.
- [ ] Rights to every publicly shared asset established.

## Ready made product ready

- [ ] Release package includes source/build artifacts as promised, setup guide, sample configuration without secrets, and fictional seed data.
- [ ] Dependency and asset licenses checked; buyer license/reuse terms and third-party notices prepared.
- [ ] Supported features, installation requirements, provider account prerequisites, and recurring costs stated clearly.
- [ ] Installation/customization scope, updates, defect fixes, and support boundaries defined.
- [ ] Package tested in a fresh buyer-like environment; no dependence on private development accounts.

## Production integrations ready

- [ ] Required provider permissions, business approvals, and live accounts are available for this deployment.
- [ ] Authorized live end-to-end flows tested; outages, retries, credential revocation, and reconciliation covered where applicable.
- [ ] Relevant specialist/business review and data-handling requirements completed before sensitive real-data use.
- [ ] Monitoring, incident ownership, recovery procedures, and ongoing usage budget established.

## Release record

- Portfolio demo: Not ready.
- Ready-made package: Not ready.
- Live production integrations: Not verified.
- Evidence links: [Milestone 1](docs/MILESTONE_01_EVIDENCE.md). That evidence comes from the engine spike, not the product, so no box above is checked yet.
- Unresolved issues:
  - LuaLaTeX not measured (not runnable in the build environment).
  - KDP upload not done: subset embedding and PDF/X-1a are open questions.
  - No Word-authored manuscript tested yet.
