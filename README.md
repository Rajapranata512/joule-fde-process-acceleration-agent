# FDE Process Acceleration Agent

**SAP Joule Studio AI agent prototype** for turning incomplete business data requests into reviewable analysis briefs. Built for Finance, Procurement, Operations, and cross-domain intake using synthetic examples.

**Status:** tested in Joule Studio Preview with mock data | 158/158 automated tests passed | no production deployment or live ERP connection.

## The problem

Analysts and FDEs often receive requests without a clear KPI, reporting period, filters, data source, or expected output. Clarifying those details before analysis can involve repeated back-and-forth. This agent structures that first conversation and prepares a draft for a human reviewer. Faster turnaround is a **pilot goal**, not a measured outcome of this prototype.

## What the agent does

```mermaid
flowchart LR
    A[Business data request] --> B[Classify domain and request type]
    B --> C[Check required fields]
    C --> D[Ask targeted follow-up questions]
    D --> E[Draft data requirements and read-only analysis plan]
    E --> F[Flag evidence gaps and assumptions]
    F --> G[Human review handoff]
```

The rules, checklists, and handoff format are in the [request-intake skill](assets/data-request-intake-agent/app/skills/request-intake/SKILL.md). The [agent implementation](assets/data-request-intake-agent/app/agent.py) contains the system prompt and guardrails.

## One-minute example

> "I think there might be a connection between our purchasing delays and inventory stockouts. Can you look into this for us?"

In the final mock Preview check, the agent treated this as a cross-domain request, checked six required fields, and asked follow-up questions for missing or ambiguous information, including the business objective, data sources, and filters. It prepared an analysis handoff without retrieving ERP records. The [case matrix](EVIDENCE.md) also covers synthetic Finance and Procurement requests.

## Evidence you can inspect

| Artifact | What it shows |
| --- | --- |
| [Evidence and case matrix](EVIDENCE.md) | Observed Preview behavior, corrections, and claim boundaries |
| [Test report](assets/data-request-intake-agent/test_report.json) | 158 passed, 0 failed in the Joule Studio test run |
| [Custom tests](assets/data-request-intake-agent/tests/) | Classification, completeness, follow-up, handoff, timing, and safety checks |
| [Product requirements](product-requirements-document.md) and [specification](specification/data-request-intake-agent/specification.md) | Intended workflow and acceptance criteria |

A separate `coverage.json` in the original local export recorded **72% overall coverage**. That file is not included here. The 158-test report includes SAP-provided template tests whose source is also not included here.

## Scope and limitations

All examples use **synthetic input** and **mock Preview**. The agent has no verified live ERP connector, cannot approve payments or purchase orders, cannot change inventory, and does not make final business decisions. No time savings or financial impact were measured. A deployment attempt in the restricted SAP Learning practice tenant failed with `TENANT_FAILED`; this repository is evidence of the prototype and its Preview tests, not a deployed service.

This public repository contains selected files from the Joule Studio ZIP export. The original ZIP is retained locally by the author. The selected `agent.py` includes Joule Studio-generated framework code alongside the project prompt; other SAP-generated scaffolding and prebuilt tests were excluded. The files here are **not a standalone deployable package**.

If this evidence-first intake pattern is useful to you, you can **star this repository** to save it for later.

