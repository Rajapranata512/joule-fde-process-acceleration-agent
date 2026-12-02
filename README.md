# FDE Process Acceleration Agent

A Joule Studio prototype for structured intake of business data requests. It classifies synthetic requests, validates missing fields, drafts read-only analysis requirements, and routes a handoff for human review.

## Evidence

- [Evidence and case matrix](EVIDENCE.md) records the observed Finance, Procurement, and cross-domain mock Preview checks.
- [Agent prompt and implementation](assets/data-request-intake-agent/app/agent.py) and [intake skill](assets/data-request-intake-agent/app/skills/request-intake/SKILL.md) show the business rules and safety boundaries.
- [Custom tests](assets/data-request-intake-agent/tests/) and [Joule Studio test report](assets/data-request-intake-agent/test_report.json) document 158 passed tests and 0 failed. A separate `coverage.json` in the original local export recorded 72% overall coverage. The test report includes SAP-provided template tests that are not reproduced here.
- [Product requirements](product-requirements-document.md) and [solution specification](specification/data-request-intake-agent/specification.md) document intended scope.

## Scope and limitations

This repository contains selected files from the Joule Studio ZIP export, plus a project evidence note. The complete original ZIP is retained locally by the author. The selected `agent.py` includes Joule Studio-generated framework code alongside the project prompt; other SAP-generated scaffolding and prebuilt tests were excluded from this public evidence repository. The selected files are a design and test record, not a standalone deployable package.

All case inputs are synthetic. Preview used mock data. There is no verified live ERP connector, production deployment, measured cycle-time improvement, or autonomous ERP transaction execution. Deployment in the restricted SAP Learning practice tenant failed with `TENANT_FAILED`; deployment is not needed to inspect or test this prototype in Preview.

