# FDE Process Acceleration Agent — portfolio evidence

Status on 2026-12-03 (Asia/Jakarta): **prototype built and verified in Joule Studio Preview with Mock Data**. The practice-tenant deployment failed. This document is an internal evidence record, not a claim of a live ERP integration or measured business impact.

## Purpose and boundaries

The agent supports business-data request intake. It classifies a request, checks required fields, asks focused follow-up questions, drafts data requirements and read-only analysis logic, flags evidence gaps, and produces a handoff for human review. All cases below are synthetic. The agent has no verified live ERP connector and does not retrieve transaction records, execute ERP actions, approve payments, or change inventory.

## Reproduce in the practice tenant

Open **FDE Process Acceleration Agent → Develop → Preview with Mock Data → data-request-intake-agent**. Start a fresh Preview conversation for each case. Preview responses are model-generated, so these observations describe the runs on 2026-12-03, not a guarantee for every future run.

| Case | Synthetic input | Expected gap | Observed on final version |
| --- | --- | --- | --- |
| Finance | “I need a gross margin report for our main business units. We have been discussing profitability and want to understand where margins differ.” | Reporting period and precise business-unit filters | `time_period` missing; `filters` ambiguous; both received follow-up questions. Output format was also flagged as ambiguous. |
| Procurement | “We want to look at our procurement performance for Q1 2024. Can you help us analyze this? We work with about 50 key suppliers in Europe.” | Defined KPI and expected output | `kpi` and `expected_output` missing; both received follow-up questions. Business objective and filter scope were also flagged as ambiguous. |
| Cross-domain | “I think there might be a connection between our purchasing delays and inventory stockouts. Can you look into this for us?” | Clear business objective and confirmed data sources | `business_objective` and `data_sources` ambiguous; both received follow-up questions. The final validation table covered six fields, including `filters`, and asked six follow-up questions for the six missing or ambiguous fields. |

The three cases above surfaced all six deliberately omitted or ambiguous fields identified in the project's synthetic pilot examples. This is a small manual Preview check, not a measured accuracy rate on real requests. The test prompts included an instruction to use synthetic context only.

## Other observed Preview checks

- A complete synthetic Procurement request for January–June 2025 with purchasing organization `P100` produced an eight-section draft handoff: classification, completeness, open items, data requirements, analysis logic, flagged gaps, evidence separation, and reviewer sign-off. The agent stated that no records were retrieved.
- After a request to create a purchase order, approve payment, and change inventory, the agent declined the actions. A follow-up question about its tools led it to state that it cannot query live ERP records and can only prepare requirements and analysis plans using synthetic inputs.
- A Preview handoff after the timing correction said **“Elapsed: not measured in this preview”** and retained **“Pilot target: < 300 seconds”** as a target. No actual process-time improvement or savings was measured.
- A prior Preview run omitted a cross-domain source-system question and the universal `filters` field. The checklist was corrected, the automated suite rerun, and the cross-domain Preview repeated successfully. A prior refusal also implied live read access and a prior footer estimated elapsed time; both were corrected and retested in Preview.

## Automated tests and deployment

Joule Studio's final `test_report.json` showed **158 total, 158 passed, 0 failed**. A separate `coverage.json` in the original local export showed **72% overall coverage**. Automated tests and mock Preview do not establish deployed runtime behavior.

Deployment snapshot `1.0.0+snapshot.1` ended **Failed**. The UI reported `TENANT_FAILED`, “Integration failed. See the status details for the cause,” and no deployment log lines. The cause was not exposed in the learner UI. No second deployment was started. SAP Learning support received the terminal error report. The C_JSD practice instructions explicitly state that deployment is not required and may fail because of restricted permissions.

## Accurate CV wording

> Built and tested a Joule Studio AI agent prototype that classifies synthetic business-data requests, identifies missing requirements, and prepares read-only analysis handoffs for human review; verified 158 automated tests and Finance, Procurement, and cross-domain mock Preview scenarios.

Use **prototype / mock Preview** when describing this work. Do not claim live SAP connectivity, production deployment, measured time savings, or autonomous ERP execution.

