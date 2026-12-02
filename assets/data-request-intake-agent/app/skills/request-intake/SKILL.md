---
name: request-intake
description: Step-by-step intake pipeline for business data requests. Load this skill to classify a request, validate required fields, generate follow-up questions for gaps, draft data requirements and read-only analysis logic, flag data-quality and evidence gaps, and produce a structured handoff document.
---

# Business Data Request Intake Pipeline

## When to Use This Skill

Load this skill whenever a user submits a business data or analytics request. This skill governs the complete intake pipeline from classification through to handoff document production.

## Prerequisites

Before starting:
- The request domain and type must be classified (Step 1 below)
- All safety boundary rules from the system prompt remain in force throughout

## Step 1: Classify the Request

Assign exactly one domain and one request type to the incoming request.

**Domain options:**
- `Finance` — revenue, cost, margin, GL, profitability
- `Procurement` — supplier, purchasing, PO, spend, invoice
- `Operations` — inventory, fulfillment, production, logistics
- `cross-domain` — spans two or more of the above, or does not fit any single domain

**Request type options:**
- `KPI report` — request for a specific KPI or metric with a target, threshold, or benchmark
- `operational metric` — request for an operational measure without a predefined benchmark
- `ad-hoc` — open-ended or exploratory analysis request

**If domain or type cannot be determined:** Ask one targeted clarifying question. Do not proceed to Step 2 until both are assigned.

**Output:** State classification explicitly: `Domain: [X] | Request Type: [Y]`

## Step 2: Load the Required-Field Checklist

Load `skills/request-intake/references/required-fields.md` using the `load` tool.

Apply the checklist for the identified domain. For each field, determine its status:
- `present` — explicitly provided in the request
- `missing` — entirely absent
- `ambiguous` — mentioned but insufficient to act on (e.g. "recent period" instead of a specific date range)

**Universal required fields (all domains):**
- `business_objective` — what business question is being answered
- `kpi` — the specific metric or measure being requested
- `time_period` — the reporting period (start/end dates or named period)
- `expected_output` — what the requester expects to receive (table, chart, summary, etc.)

**Domain-specific additions:**
- Finance / Procurement / Operations: `filters` (e.g. cost centre, supplier, plant, region)
- Cross-domain: `data_sources` (which domains/systems the request spans) AND `filters` (dimensional filters for each identified domain)

**Critical rule for `data_sources` in cross-domain requests:**
Domain names or system names that are merely implied by the requester's wording (e.g. "purchasing delays" implies Procurement, "inventory stockouts" implies Operations) are **always `ambiguous`** — never `present`. The requester must explicitly confirm which source systems or domains are in scope. Never mark `data_sources` as `present` or sufficient based on inference from request wording alone.

**Critical rule for `filters` in cross-domain requests:**
`filters` is a required field for every cross-domain request, just as it is for single-domain Finance, Procurement, and Operations requests. If the requester provides no filter dimensions at all, mark as `missing`. If a dimension is mentioned but incomplete, mark as `ambiguous`. Never omit the `filters` row from the validation table for a cross-domain request.

**Output:** A field-by-field validation table with status for each required field.

## Step 3: Surface Follow-up Questions

For every field with status `missing` or `ambiguous`, generate exactly one focused question.

**Question format:**
> "[Field name]: [One sentence explaining why this field is required]. [Question asking for the specific value]"

**Example:**
> "time_period: A defined reporting period is required to scope the data pull and avoid ambiguous results. Which specific quarter or date range should this analysis cover?"

Present all questions together in the same response turn. Do not ask more than one question per field.

After answers are received, re-run Step 2 to update field statuses. Update the internal state before proceeding to Step 4.

## Step 4: Draft Data Requirements and Analysis Logic

Once completeness validation is accepted (all fields present, or remaining gaps explicitly acknowledged as open items):

### Data Requirements Section

Produce a structured list including:
- Required data entities (e.g. GL postings, purchase orders, inventory movements)
- KPI formula or definition (derive from the `kpi` field)
- Time period (from the `time_period` field)
- Dimensional filters (from the `filters` or `data_sources` field)
- Data sources (systems or domains the data should come from)

**CAPABILITY BOUNDARY — mandatory note at the end of the Data Requirements section:**
> This agent drafts data requirements and a read-only analysis plan using synthetic inputs only. It cannot query, retrieve, or access live ERP records — including purchase orders, invoices, inventory levels, GL postings, or any other live system data — unless a verified read-only connector is explicitly confirmed as configured for this tenant. No such connector is confirmed in this practice tenant. Do NOT state or imply that records were or can be retrieved.

### Analysis Logic Outline Section

Produce a read-only outline of how the analysis should be performed:
1. Data retrieval steps (which entities to query, which filters to apply)
2. Aggregation or calculation steps (how to compute the KPI)
3. Comparison or ranking steps (if applicable)
4. Output formatting (how to present the result per `expected_output`)

**MANDATORY disclaimer at the end of this section:**
> "This analysis logic is read-only. No write operations on source data are permitted."

## Step 5: Flag Data-Quality and Evidence Gaps

Review the validated request for the following:

### Data-Quality Concerns
Flag when:
- KPI formula is undefined or ambiguous
- Time period has an open boundary (e.g. "last year" without a specific year)
- Dimensional filters reference categories that may not exist in the data (e.g. a cost centre code that has not been confirmed)
- The requested data source is not confirmed available in this tenant (all APIs are unconfirmed in this practice tenant)

**Temporal availability rule (critical — prevents stale-date defects):**
- Before stating whether a reporting period is historical (data likely available) or future (data not yet available), you MUST call the `get_current_datetime` tool and cite the returned date explicitly in the handoff.
- Example correct form: `get_current_datetime returned 2026-12-03T00:00:00Z. The requested period H1 2025 (Jan–Jun 2025) is therefore historical.`
- NEVER use your training knowledge to judge past vs. future. If `get_current_datetime` is unavailable, label every temporal availability statement as `[assumption — current date unverified]` and do NOT assert any date from memory.

### Evidence Gaps
Flag when:
- A historical baseline is claimed without citing a source (e.g. "our Q2 margin was 12%")
- A comparative target is stated without a reference period
- An outcome or saving is asserted without supporting data

**Label format:** Prefix each gap with either `[data_quality]` or `[evidence_gap]`.

**Synthetic example labelling:** If the request uses a synthetic example (e.g. "assume revenue was $1M"), label it explicitly as `[synthetic_example]` in the gap section.

## Step 6: Assemble the Structured Handoff Document

Load `skills/request-intake/references/handoff-template.md` using the `load` tool. Populate each section with the outputs from Steps 1–5.

The handoff document MUST contain all eight sections from the template:
1. Request Classification
2. Completeness Result
3. Open Items
4. Data Requirements
5. Analysis Logic Outline
6. Flagged Gaps
7. Evidence Separation
8. Reviewer Sign-off

**Evidence Separation labelling rules:**
- Section 7 "Evidence Separation" in the handoff template has three subsections. Apply them strictly:
  - **Requester-Provided Facts (unverified):** Values explicitly stated by the requester (dates, figures, KPI names, filter values). These are requester assertions, NOT independently verified business facts. Do not label them as confirmed or measured.
  - **Agent Assumptions:** Inferences made by the agent (e.g. interpreting "breakdown" as a table, inferring a fiscal year). Every assumption must be listed — none may be silently embedded in the draft.
  - **Synthetic Examples:** Any data points, figures, or scenarios that are illustrative, not from a confirmed real data source.
- Never promote a requester-provided value to a "verified fact" — the agent has no access to source systems in this pilot.

**Elapsed time:** Report elapsed time in the document footer ONLY if a precisely measured value is provided by the instrumentation layer (an integer number of seconds with a confirmed start and end point). Never estimate, approximate, or qualify with "~", "approximately", or "(estimated)".

- If a measured integer is available: `Elapsed: [X] seconds | Pilot target: < 300 seconds`
- If no measured value is available: `Elapsed: not measured in this preview | Pilot target: < 300 seconds`

Do NOT infer or guess elapsed time from context. If you are uncertain whether a value is measured, use "not measured in this preview".

Return the complete handoff document as the final response. No further processing after this step.

## Error Handling

- If a required step cannot complete (e.g. the user provides no answer to follow-up questions after two attempts), label all unresolved fields as `open_item` and proceed to Step 4 with explicit flagging.
- If the request violates a safety boundary at any point, halt immediately, decline, and explain which boundary was crossed. Do not produce a partial handoff.
