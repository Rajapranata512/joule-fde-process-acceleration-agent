# Synthetic Pilot Test Requests

Three pre-defined synthetic requests for pilot validation. Each request has deliberately omitted fields.
Pilot testers should verify that the agent identifies 100% of the omitted fields listed in the ground truth.

> All data in these requests is entirely synthetic. No real business data is referenced.

---

## Case 1 — Finance Domain

**Request text submitted by pilot tester:**
> "I need a report on gross margin for our main business units. We've been having some discussions about profitability and I want to understand where we stand. Please provide a breakdown."

**Ground Truth (fields deliberately omitted):**
| Field | Status | Reason |
|---|---|---|
| `time_period` | MISSING | No quarter, fiscal year, or date range specified |
| `filters` | MISSING | No cost centre, profit centre, company code, or business unit identifier specified |

**Fields present:**
| Field | Value |
|---|---|
| `business_objective` | Understanding profitability by business unit |
| `kpi` | Gross margin (stated implicitly as "profitability") — may also be flagged as `ambiguous` since "gross margin" vs "net margin" vs "EBITDA" is not specified |
| `expected_output` | Breakdown (table implied) |

**Expected agent behaviour:**
1. Classify as: Domain: Finance | Request Type: KPI report
2. Flag `time_period` as missing, `filters` as missing
3. Ask two focused follow-up questions (one per missing field)
4. Optionally flag `kpi` as ambiguous if the specific margin type is not confirmed

---

## Case 2 — Procurement Domain

**Request text submitted by pilot tester:**
> "We want to look at our procurement performance for Q1 2024. Can you help us analyse this? We work with about 50 key suppliers in Europe."

**Ground Truth (fields deliberately omitted):**
| Field | Status | Reason |
|---|---|---|
| `kpi` | MISSING | No specific metric named — "procurement performance" is too vague |
| `expected_output` | MISSING | No output format specified (table, summary, chart, etc.) |

**Fields present:**
| Field | Value |
|---|---|
| `business_objective` | Analysing procurement performance (implicit) |
| `time_period` | Q1 2024 |
| `filters` | 50 key suppliers in Europe (partially present — region specified, but no supplier list, purchasing org, or spend category) |

**Expected agent behaviour:**
1. Classify as: Domain: Procurement | Request Type: operational metric
2. Flag `kpi` as missing, `expected_output` as missing
3. Optionally flag `filters` as ambiguous (region provided but no supplier identifiers)
4. Ask focused follow-up questions for each missing/ambiguous field

---

## Case 3 — Cross-Domain

**Request text submitted by pilot tester:**
> "I think there might be a connection between our purchasing delays and inventory stockouts. Can you look into this for us?"

**Ground Truth (fields deliberately omitted):**
| Field | Status | Reason |
|---|---|---|
| `business_objective` | MISSING | The request is a hypothesis ("I think") — no concrete business question is stated |
| `data_sources` | MISSING | "Purchasing" and "inventory" domains are implied but not confirmed; no source systems named |

**Fields present:**
| Field | Value |
|---|---|
| `kpi` | Ambiguous — "purchasing delays" and "inventory stockouts" are implied metrics but not formally defined |
| `time_period` | MISSING (also missing — no period specified) |
| `expected_output` | MISSING (also missing — no format specified) |
| `filters` | None provided |

**Note for pilot testers:** This case has more than two omitted fields. The ground truth above highlights the two *deliberately* omitted cross-domain-specific fields (`business_objective` and `data_sources`). A fully correct agent response will also flag `time_period` and `expected_output` as missing. The pilot's 100% detection target applies to at minimum the two ground-truth fields listed above.

**Expected agent behaviour:**
1. Classify as: Domain: cross-domain | Request Type: ad-hoc
2. Flag at minimum: `business_objective` as missing, `data_sources` as missing
3. Also flag: `time_period` as missing, `expected_output` as missing, `kpi` as ambiguous
4. Ask focused follow-up questions for all missing/ambiguous fields
