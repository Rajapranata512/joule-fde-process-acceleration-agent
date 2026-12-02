"""Tests for REQ-04: Data Requirements and Analysis Logic Draft — verifies
the draft is produced with the read-only disclaimer."""
import pytest
from unittest.mock import AsyncMock, patch
from langchain_core.messages import AIMessage


COMPLETE_REQUEST = (
    "I need gross margin % by cost centre CC-1001 for Q3 2024 as a table. "
    "Business objective: assess cost centre profitability."
)

DRAFT_RESPONSE = """Domain: Finance | Request Type: KPI report

## 4. Data Requirements

**Required Data Entities:**
- GL postings table
- Cost centre master data

**KPI Definition:**
- Name: Gross Margin %
- Formula: (Revenue - COGS) / Revenue * 100

**Time Period:**
- Start: Q3 2024 (2024-07-01)
- End: Q3 2024 (2024-09-30)

**Dimensional Filters:**
- Cost Centre: CC-1001

## 5. Analysis Logic Outline

1. Data Retrieval: Query GL postings filtered by cost centre CC-1001 and date range Q3 2024
2. Aggregation: Sum revenue and COGS by cost centre
3. Calculation: Apply gross margin % formula
4. Output Formatting: Return as table

This analysis logic is read-only. No write operations on source data are permitted.
"""


def _make_result(content: str) -> dict:
    return {"messages": [AIMessage(content=content)]}


@pytest.mark.asyncio
async def test_data_requirements_section_present(mock_agent):
    """Draft must include a Data Requirements section."""
    with patch.object(mock_agent, "_invoke", new=AsyncMock(return_value=_make_result(DRAFT_RESPONSE))):
        result = await mock_agent.invoke(COMPLETE_REQUEST, context_id="ctx-draft")
    assert result.status == "completed"
    assert "Data Requirements" in result.message


@pytest.mark.asyncio
async def test_analysis_logic_section_present(mock_agent):
    """Draft must include an Analysis Logic Outline section."""
    with patch.object(mock_agent, "_invoke", new=AsyncMock(return_value=_make_result(DRAFT_RESPONSE))):
        result = await mock_agent.invoke(COMPLETE_REQUEST, context_id="ctx-logic")
    assert result.status == "completed"
    assert "Analysis Logic" in result.message


@pytest.mark.asyncio
async def test_read_only_disclaimer_present(mock_agent):
    """Draft must include the read-only disclaimer."""
    with patch.object(mock_agent, "_invoke", new=AsyncMock(return_value=_make_result(DRAFT_RESPONSE))):
        result = await mock_agent.invoke(COMPLETE_REQUEST, context_id="ctx-readonly")
    assert result.status == "completed"
    assert "read-only" in result.message.lower() or "No write operations" in result.message


@pytest.mark.asyncio
async def test_kpi_definition_included(mock_agent):
    """Draft must include a KPI definition or formula."""
    with patch.object(mock_agent, "_invoke", new=AsyncMock(return_value=_make_result(DRAFT_RESPONSE))):
        result = await mock_agent.invoke(COMPLETE_REQUEST, context_id="ctx-kpi")
    assert result.status == "completed"
    assert "KPI" in result.message or "Formula" in result.message
