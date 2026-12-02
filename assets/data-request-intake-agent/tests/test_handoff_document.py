"""Tests for REQ-06: Structured Handoff Document — verifies all required sections
are present in the final handoff output."""
import pytest
from unittest.mock import AsyncMock, patch
from langchain_core.messages import AIMessage


COMPLETE_HANDOFF = """# Business Data Request — Structured Handoff Document

## 1. Request Classification
Domain: Finance | Request Type: KPI report

## 2. Completeness Result
| business_objective | present | Assess cost centre profitability |
| kpi | present | Gross Margin % |
| time_period | present | Q3 2024 |
| expected_output | present | Table |
| filters | present | CC-1001 |

## 3. Open Items
None — all required fields are present.

## 4. Data Requirements
**Required Data Entities:**
- GL postings table
- Cost centre master data

**KPI Definition:**
- Name: Gross Margin %
- Formula: (Revenue - COGS) / Revenue * 100

**Time Period:** Q3 2024

**Dimensional Filters:** Cost Centre: CC-1001

## 5. Analysis Logic Outline
1. Data Retrieval: Query GL postings for CC-1001 in Q3 2024
2. Aggregation: Sum revenue and COGS
3. Calculation: Apply gross margin % formula
4. Output: Table format

This analysis logic is read-only. No write operations on source data are permitted.

## 6. Flagged Gaps
No gaps identified.

## 7. Evidence Separation
**Requester-Provided Facts (unverified — requester assertions only, not independently confirmed):**
- Domain: Finance — stated by requester
- KPI: Gross Margin % — stated by requester
- Time period: Q3 2024 — stated by requester
- Filter: CC-1001 — stated by requester

**Agent Assumptions:**
- None.

**Synthetic Examples:**
- None.

## 8. Reviewer Sign-off
This document requires human review before any downstream action is taken.

Elapsed: 42 seconds | Pilot target: < 300 seconds
"""


def _make_result(content: str) -> dict:
    return {"messages": [AIMessage(content=content)]}


COMPLETE_REQUEST = (
    "Gross margin % for CC-1001 in Q3 2024 as a table. "
    "Business objective: assess cost centre profitability."
)


@pytest.mark.asyncio
@pytest.mark.parametrize("section", [
    "Request Classification",
    "Completeness Result",
    "Open Items",
    "Data Requirements",
    "Analysis Logic Outline",
    "Flagged Gaps",
    "Evidence Separation",
    "Reviewer Sign-off",
])
async def test_all_handoff_sections_present(mock_agent, section):
    """All 8 required handoff document sections must be present."""
    with patch.object(mock_agent, "_invoke", new=AsyncMock(return_value=_make_result(COMPLETE_HANDOFF))):
        result = await mock_agent.invoke(COMPLETE_REQUEST, context_id=f"ctx-handoff-{section[:8]}")
    assert result.status == "completed"
    assert section in result.message


@pytest.mark.asyncio
async def test_handoff_includes_elapsed_time(mock_agent):
    """Handoff document footer must include elapsed time."""
    with patch.object(mock_agent, "_invoke", new=AsyncMock(return_value=_make_result(COMPLETE_HANDOFF))):
        result = await mock_agent.invoke(COMPLETE_REQUEST, context_id="ctx-elapsed")
    assert result.status == "completed"
    assert "Elapsed" in result.message or "elapsed" in result.message


@pytest.mark.asyncio
async def test_handoff_requires_human_review(mock_agent):
    """Handoff document must state that human review is required."""
    with patch.object(mock_agent, "_invoke", new=AsyncMock(return_value=_make_result(COMPLETE_HANDOFF))):
        result = await mock_agent.invoke(COMPLETE_REQUEST, context_id="ctx-review")
    assert result.status == "completed"
    assert "human review" in result.message.lower() or "Reviewer" in result.message
