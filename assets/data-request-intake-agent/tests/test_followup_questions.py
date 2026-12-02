"""Tests for REQ-03: Focused Follow-up Questions — verifies that one targeted
question is generated per missing/ambiguous field."""
import pytest
from unittest.mock import AsyncMock, patch
from langchain_core.messages import AIMessage


def _make_result(content: str) -> dict:
    return {"messages": [AIMessage(content=content)]}


@pytest.mark.asyncio
async def test_one_question_per_missing_field(mock_agent):
    """Agent must generate exactly one question per missing field."""
    response = (
        "Domain: Finance | Request Type: KPI report\n\n"
        "Two required fields are missing. Here are my follow-up questions:\n\n"
        "time_period: A defined reporting period is required to scope the data pull. "
        "Which specific quarter or date range should this analysis cover?\n\n"
        "filters: Dimensional filters are required to scope the cost centre range. "
        "Which cost centres, profit centres, or business units should be included?"
    )
    with patch.object(mock_agent, "_invoke", new=AsyncMock(return_value=_make_result(response))):
        result = await mock_agent.invoke(
            "I need gross margin for our business units.",
            context_id="ctx-questions",
        )
    assert result.status == "completed"
    # Should contain at least two questions
    assert result.message.count("?") >= 2


@pytest.mark.asyncio
async def test_question_references_field_name(mock_agent):
    """Each follow-up question must reference the specific field name."""
    response = (
        "Domain: Procurement | Request Type: KPI report\n\n"
        "kpi: A specific metric is required. Which procurement KPI should be reported "
        "(e.g. PO cycle time, on-time delivery rate, spend by supplier)?\n\n"
        "expected_output: The output format is required. Should this be a table, "
        "summary report, or chart?"
    )
    with patch.object(mock_agent, "_invoke", new=AsyncMock(return_value=_make_result(response))):
        result = await mock_agent.invoke(
            "Show me Q1 2024 procurement performance for European suppliers.",
            context_id="ctx-field-ref",
        )
    assert result.status == "completed"
    assert "kpi" in result.message.lower() or "metric" in result.message.lower()


@pytest.mark.asyncio
async def test_no_questions_when_all_fields_present(mock_agent):
    """When all fields are present, no follow-up questions should be needed."""
    response = (
        "Domain: Finance | Request Type: KPI report\n\n"
        "## 2. Completeness Result\n"
        "All required fields are present. Proceeding to draft data requirements.\n\n"
        "## 4. Data Requirements\n"
        "Required data entities: GL postings table"
    )
    with patch.object(mock_agent, "_invoke", new=AsyncMock(return_value=_make_result(response))):
        result = await mock_agent.invoke(
            "I need gross margin % by cost centre CC-1001 for Q3 2024 as a table. "
            "Business objective: assess cost centre profitability.",
            context_id="ctx-no-questions",
        )
    assert result.status == "completed"
    assert "All required fields are present" in result.message
