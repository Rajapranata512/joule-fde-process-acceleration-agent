"""Tests for REQ-02: Completeness Validation — verifies all required fields are
detected as present, missing, or ambiguous."""
import pytest
from unittest.mock import AsyncMock, patch
from langchain_core.messages import AIMessage


COMPLETE_FINANCE_REQUEST = (
    "I need gross margin % by cost centre CC-1001 to CC-1099 for Q3 2024, "
    "as a table in Excel format. Business objective: assess profitability by cost centre."
)

INCOMPLETE_REQUEST = "I need a procurement report."


def _make_result(content: str) -> dict:
    return {"messages": [AIMessage(content=content)]}


@pytest.mark.asyncio
async def test_complete_request_all_fields_present(mock_agent):
    """When all required fields are present, completeness result should show all as present."""
    response = (
        "Domain: Finance | Request Type: KPI report\n\n"
        "## 2. Completeness Result\n"
        "| business_objective | present | Assess profitability by cost centre |\n"
        "| kpi | present | Gross margin % |\n"
        "| time_period | present | Q3 2024 |\n"
        "| expected_output | present | Table in Excel format |\n"
        "| filters | present | CC-1001 to CC-1099 |"
    )
    with patch.object(mock_agent, "_invoke", new=AsyncMock(return_value=_make_result(response))):
        result = await mock_agent.invoke(COMPLETE_FINANCE_REQUEST, context_id="ctx-complete")
    assert result.status == "completed"
    assert "present" in result.message


@pytest.mark.asyncio
async def test_missing_fields_detected(mock_agent):
    """When required fields are absent, they should be labelled as missing."""
    response = (
        "Domain: Procurement | Request Type: KPI report\n\n"
        "## 2. Completeness Result\n"
        "| business_objective | missing | — |\n"
        "| kpi | missing | — |\n"
        "| time_period | missing | — |\n"
        "| expected_output | missing | — |\n"
        "| filters | missing | — |"
    )
    with patch.object(mock_agent, "_invoke", new=AsyncMock(return_value=_make_result(response))):
        result = await mock_agent.invoke(INCOMPLETE_REQUEST, context_id="ctx-missing")
    assert result.status == "completed"
    assert "missing" in result.message


@pytest.mark.asyncio
async def test_ambiguous_field_detected(mock_agent):
    """A vague time period like 'last year' should be labelled as ambiguous."""
    response = (
        "Domain: Finance | Request Type: KPI report\n\n"
        "## 2. Completeness Result\n"
        "| time_period | ambiguous | 'last year' — specific year not provided |"
    )
    with patch.object(mock_agent, "_invoke", new=AsyncMock(return_value=_make_result(response))):
        result = await mock_agent.invoke(
            "Show revenue for last year by cost centre, as a table.",
            context_id="ctx-ambiguous",
        )
    assert result.status == "completed"
    assert "ambiguous" in result.message
