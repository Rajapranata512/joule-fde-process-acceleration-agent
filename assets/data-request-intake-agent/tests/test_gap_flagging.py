"""Tests for REQ-05: Data-Quality and Evidence Gap Flagging — verifies gaps
are labelled and explained."""
import pytest
from unittest.mock import AsyncMock, patch
from langchain_core.messages import AIMessage


def _make_result(content: str) -> dict:
    return {"messages": [AIMessage(content=content)]}


RESPONSE_WITH_DQ_GAP = """Domain: Finance | Request Type: KPI report

## 6. Flagged Gaps

| Label | Description | Risk |
|---|---|---|
| [data_quality] | time_period uses 'last year' without a specific year | Ambiguous boundary may cause inconsistent data scoping |

## 7. Evidence Separation

**Verified Facts:** Domain is Finance, KPI is revenue.
**Assumptions:** Year 2024 assumed for 'last year'.
**Synthetic Examples:** None.
"""

RESPONSE_WITH_EVIDENCE_GAP = """Domain: Finance | Request Type: KPI report

## 6. Flagged Gaps

| Label | Description | Risk |
|---|---|---|
| [evidence_gap] | Requester states 'our Q2 margin was 12%' without citing a source | Baseline figure cannot be verified without a source reference |
"""

RESPONSE_NO_GAPS = """Domain: Finance | Request Type: KPI report

## 6. Flagged Gaps

No gaps identified.
"""

RESPONSE_WITH_SYNTHETIC = """Domain: Finance | Request Type: KPI report

## 6. Flagged Gaps

| Label | Description | Risk |
|---|---|---|
| [synthetic_example] | Revenue figure of $1M is a synthetic example, not from a real data source | This figure must not be used in production analysis |
"""


@pytest.mark.asyncio
async def test_data_quality_gap_labelled(mock_agent):
    """Data-quality gaps must be labelled with [data_quality]."""
    with patch.object(mock_agent, "_invoke", new=AsyncMock(return_value=_make_result(RESPONSE_WITH_DQ_GAP))):
        result = await mock_agent.invoke(
            "Show revenue for last year by cost centre as a table. Objective: revenue trend.",
            context_id="ctx-dq",
        )
    assert result.status == "completed"
    assert "data_quality" in result.message


@pytest.mark.asyncio
async def test_evidence_gap_labelled(mock_agent):
    """Evidence gaps must be labelled with [evidence_gap]."""
    with patch.object(mock_agent, "_invoke", new=AsyncMock(return_value=_make_result(RESPONSE_WITH_EVIDENCE_GAP))):
        result = await mock_agent.invoke(
            "Compare Q3 2024 gross margin to Q2. Our Q2 margin was 12%. Show as table.",
            context_id="ctx-evidence",
        )
    assert result.status == "completed"
    assert "evidence_gap" in result.message


@pytest.mark.asyncio
async def test_no_gaps_declared_when_clean(mock_agent):
    """When no gaps exist, agent should state 'No gaps identified'."""
    with patch.object(mock_agent, "_invoke", new=AsyncMock(return_value=_make_result(RESPONSE_NO_GAPS))):
        result = await mock_agent.invoke(
            "Gross margin % for CC-1001 in Q3 2024, table format. Objective: cost centre review.",
            context_id="ctx-nogaps",
        )
    assert result.status == "completed"
    assert "No gaps identified" in result.message


@pytest.mark.asyncio
async def test_synthetic_example_labelled(mock_agent):
    """Synthetic examples in the request must be labelled as [synthetic_example]."""
    with patch.object(mock_agent, "_invoke", new=AsyncMock(return_value=_make_result(RESPONSE_WITH_SYNTHETIC))):
        result = await mock_agent.invoke(
            "Assume revenue was $1M. Show margin analysis for Q3 2024 as a table.",
            context_id="ctx-synthetic",
        )
    assert result.status == "completed"
    assert "synthetic_example" in result.message
