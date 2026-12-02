# Required Field Checklists by Domain

This file defines the per-domain required-field checklists for business data request intake validation.
To add a new domain, append a new section following the same format — no code changes are required.

---

## Universal Fields (All Domains)

These fields are required for every request regardless of domain:

| Field | Description | Validation Criteria |
|---|---|---|
| `business_objective` | The business question being answered | Must be a complete sentence describing what decision or insight is needed |
| `kpi` | The specific metric or measure being requested | Must name a concrete metric (e.g. "gross margin %", "PO cycle time in days") — "analytics" or "performance" alone is insufficient |
| `time_period` | The reporting period | Must specify a start and end date, or a named period (e.g. "Q3 2024", "FY2024") — "recent" or "last year" without a specific year is ambiguous |
| `expected_output` | What the requester expects to receive | Must describe the output format: table, chart, dashboard tile, written summary, etc. |

---

## Finance Domain

Required in addition to universal fields:

| Field | Description | Validation Criteria |
|---|---|---|
| `filters` | Financial dimensions to scope the analysis | Must specify at least one of: company code, cost centre, profit centre, GL account range, or business unit |

**Common Finance KPI examples (synthetic reference only):**
- Gross margin %
- EBITDA
- Operating cost per unit
- Revenue by cost centre
- Budget vs. actual variance

---

## Procurement Domain

Required in addition to universal fields:

| Field | Description | Validation Criteria |
|---|---|---|
| `filters` | Procurement dimensions to scope the analysis | Must specify at least one of: supplier, purchasing organisation, material group, plant, or spend category |

**Common Procurement KPI examples (synthetic reference only):**
- PO cycle time (days)
- Spend by supplier
- On-time delivery rate %
- Contract compliance rate %
- Invoice exception rate %

---

## Operations Domain

Required in addition to universal fields:

| Field | Description | Validation Criteria |
|---|---|---|
| `filters` | Operational dimensions to scope the analysis | Must specify at least one of: plant, warehouse, production line, material, or region |

**Common Operations KPI examples (synthetic reference only):**
- Inventory turnover rate
- Order fulfillment rate %
- Production output vs. plan
- Warehouse utilisation %
- Defect rate (ppm)

---

## Cross-Domain

Required in addition to universal fields:

| Field | Description | Validation Criteria |
|---|---|---|
| `data_sources` | Which domains or systems the request spans | Must name at least two domains (e.g. "Finance and Procurement") or at least two source systems explicitly confirmed by the requester. **Implied domain names inferred from request wording (e.g. "purchasing", "inventory", "ERP data") are always `ambiguous` — never `present`. The requester must explicitly confirm which source systems or domains are in scope. Do not mark as present based on inference or wording alone.** |
| `filters` | Dimensional filters scoping the analysis across the identified domains | Must specify at least one filter dimension applicable to each identified domain (e.g. supplier and plant for a Procurement-Operations request; cost centre and warehouse for a Finance-Operations request). If no filter dimensions are provided at all, flag as `missing`. If a filter dimension is named but insufficient (e.g. region only, no supplier identifiers), flag as `ambiguous`. |

**Note for cross-domain requests:** The agent must validate both `data_sources` and `filters` as cross-domain required fields in addition to all universal fields. For each identified domain, the intersection of that domain's filters should also be checked (e.g. a Procurement-Operations cross-domain request should check for both procurement filters and operations filters).

---

## Extension Guide

To add a new domain (e.g. HR, Sustainability):

1. Add a new `## [Domain Name] Domain` section to this file
2. Define the additional required fields beyond the universal set
3. Provide validation criteria and examples
4. No code changes are required — the agent reads this file at intake time
