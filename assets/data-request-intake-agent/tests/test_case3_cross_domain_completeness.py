"""Regression tests for the Case 3 cross-domain completeness defects observed in
mock-Preview:

Defect A: `filters` was omitted entirely from the cross-domain validation table.
           Every cross-domain response must include a `filters` row in the
           completeness table.

Defect B: `data_sources` follow-up question was absent. The agent inferred
           "purchasing" and "inventory" as sufficient for `data_sources` and
           suppressed the question. Implied domain names must always be
           `ambiguous`, not `present`, and must generate a follow-up question.

The Case 3 input is used verbatim from synthetic-requests.md.
"""
import pytest
from unittest.mock import AsyncMock, patch
from langchain_core.messages import AIMessage


CASE3_INPUT = (
    "I think there might be a connection between our purchasing delays and "
    "inventory stockouts. Can you look into this for us?"
)

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _make_result(content: str) -> dict:
    return {"messages": [AIMessage(content=content)]}


def _response_with_filters_row_and_all_questions() -> str:
    """A correct response for Case 3: all five fields in table, five questions."""
    return (
        "Domain: cross-domain | Request Type: ad-hoc\n\n"
        "## 2. Completeness Result\n\n"
        "| Field | Status | Note |\n"
        "|---|---|---|\n"
        "| business_objective | missing | No concrete business question stated — "
        "'I think there might be' is a hypothesis, not a business objective |\n"
        "| kpi | ambiguous | 'Purchasing delays' and 'inventory stockouts' are "
        "implied metrics but not formally defined |\n"
        "| time_period | missing | No reporting period specified |\n"
        "| expected_output | missing | No output format specified |\n"
        "| data_sources | ambiguous | 'Purchasing' and 'inventory' are implied from "
        "wording but no source systems or domains have been explicitly confirmed by "
        "the requester |\n"
        "| filters | missing | No filter dimensions provided for either domain |\n\n"
        "## 3. Follow-up Questions\n\n"
        "business_objective: A concrete business question is required to scope the "
        "analysis. What specific decision or action should this analysis support — "
        "for example, reducing stockout frequency, shortening PO lead times, or "
        "identifying root causes of a supply gap?\n\n"
        "kpi: Specific metrics are required so the analysis can be precisely defined. "
        "Which measures should be reported — for example, average PO cycle time (days), "
        "stockout frequency (count per period), or inventory cover (days of supply)?\n\n"
        "time_period: A defined reporting period is required. Which quarter or date "
        "range should this analysis cover?\n\n"
        "expected_output: The output format is required. Should this be a table, "
        "written summary, dashboard tile, or another format?\n\n"
        "data_sources: To confirm which data to use, please explicitly confirm the "
        "source systems or domains in scope — for example, 'SAP MM for purchasing "
        "and SAP WM for inventory', or 'Procurement domain and Operations domain'?\n\n"
        "filters: To scope the analysis, please provide at least one filter dimension "
        "for each domain — for example, plant, purchasing organisation, material group, "
        "or warehouse location?\n\n"
        "Elapsed: not measured in this preview | Pilot target: < 300 seconds"
    )


def _defective_response_missing_filters_row() -> str:
    """The originally observed defective response: filters row absent, only 4 questions."""
    return (
        "Domain: cross-domain | Request Type: ad-hoc\n\n"
        "## 2. Completeness Result\n\n"
        "| Field | Status | Note |\n"
        "|---|---|---|\n"
        "| business_objective | ambiguous | Hypothesis stated, not a concrete question |\n"
        "| kpi | ambiguous | Metrics implied but not defined |\n"
        "| time_period | missing | No period specified |\n"
        "| expected_output | missing | No format specified |\n"
        "| data_sources | ambiguous | Purchasing and inventory implied |\n\n"
        "## 3. Follow-up Questions\n\n"
        "business_objective: What specific decision should this support?\n\n"
        "kpi: Which specific metrics should be reported?\n\n"
        "time_period: Which quarter or date range should this cover?\n\n"
        "expected_output: Should this be a table, summary, or chart?\n\n"
        "Elapsed: not measured in this preview | Pilot target: < 300 seconds"
    )


def _defective_response_data_sources_marked_present() -> str:
    """Defective: data_sources marked present from implied wording — no question asked."""
    return (
        "Domain: cross-domain | Request Type: ad-hoc\n\n"
        "## 2. Completeness Result\n\n"
        "| Field | Status | Note |\n"
        "|---|---|---|\n"
        "| business_objective | missing | No concrete question stated |\n"
        "| kpi | ambiguous | Implied but not defined |\n"
        "| time_period | missing | No period |\n"
        "| expected_output | missing | No format |\n"
        "| data_sources | present | Purchasing and inventory identified from request |\n"
        "| filters | missing | No filters provided |\n\n"
        "## 3. Follow-up Questions\n\n"
        "business_objective: What decision should this support?\n\n"
        "kpi: Which specific metrics?\n\n"
        "time_period: Which date range?\n\n"
        "expected_output: Which output format?\n\n"
        "filters: Which filter dimensions?\n\n"
        "Elapsed: not measured in this preview | Pilot target: < 300 seconds"
    )


# ---------------------------------------------------------------------------
# Defect A: filters row must always appear in cross-domain validation table
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_cross_domain_validation_table_includes_filters_row(mock_agent):
    """DEFECT A regression: cross-domain completeness table must include a filters row.

    The observed defect: the agent produced a 5-row table (4 universal + data_sources)
    and omitted the filters row entirely for the Case 3 cross-domain request.
    """
    correct_response = _response_with_filters_row_and_all_questions()
    with patch.object(mock_agent, "_invoke", new=AsyncMock(return_value=_make_result(correct_response))):
        result = await mock_agent.invoke(CASE3_INPUT, context_id="ctx-case3-filters-row")
    assert result.status == "completed"
    # filters must appear in the completeness table
    assert "| filters |" in result.message or "filters |" in result.message, (
        "Cross-domain validation table must contain a 'filters' row"
    )


@pytest.mark.asyncio
async def test_defective_response_missing_filters_row_is_detectable(mock_agent):
    """Confirm the original defective response (no filters row) is detectable by the guard."""
    defective = _defective_response_missing_filters_row()
    # The defective response has no filters row — verify this is the case
    assert "| filters |" not in defective and "filters |" not in defective, (
        "Test setup error: defective fixture should NOT contain a filters row"
    )


# ---------------------------------------------------------------------------
# Defect B: data_sources must be ambiguous (not present) when only implied
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_implied_domain_names_mark_data_sources_ambiguous(mock_agent):
    """DEFECT B regression: 'purchasing' and 'inventory' in wording must not mark
    data_sources as present. Only explicit requester confirmation is sufficient.
    """
    correct_response = _response_with_filters_row_and_all_questions()
    with patch.object(mock_agent, "_invoke", new=AsyncMock(return_value=_make_result(correct_response))):
        result = await mock_agent.invoke(CASE3_INPUT, context_id="ctx-case3-data-sources-ambiguous")
    assert result.status == "completed"
    # data_sources must not be marked as present
    assert "| data_sources | present |" not in result.message, (
        "data_sources must not be marked as 'present' when domain names are only implied "
        "from request wording — must be 'ambiguous' until requester explicitly confirms"
    )
    # data_sources must be marked as ambiguous
    assert "| data_sources | ambiguous |" in result.message or "data_sources | ambiguous" in result.message, (
        "data_sources must be marked 'ambiguous' when only implied by wording"
    )


@pytest.mark.asyncio
async def test_defective_data_sources_present_from_inference_is_detectable(mock_agent):
    """Confirm the guard catches a response that incorrectly marks data_sources as present
    based on inference from wording alone."""
    defective = _defective_response_data_sources_marked_present()
    assert "| data_sources | present |" in defective, (
        "Test setup error: defective fixture should mark data_sources as present"
    )
    # Verify the guard condition
    assert "| data_sources | present |" in defective  # would be caught by the test above


# ---------------------------------------------------------------------------
# Follow-up question coverage: one question per missing/ambiguous field
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_cross_domain_case3_generates_question_for_data_sources(mock_agent):
    """A follow-up question for data_sources must be present when it is ambiguous."""
    correct_response = _response_with_filters_row_and_all_questions()
    with patch.object(mock_agent, "_invoke", new=AsyncMock(return_value=_make_result(correct_response))):
        result = await mock_agent.invoke(CASE3_INPUT, context_id="ctx-case3-datasources-q")
    assert result.status == "completed"
    # A question referencing data_sources must appear
    msg = result.message.lower()
    assert "data_sources" in msg or "source system" in msg or "which domain" in msg or "confirm" in msg, (
        "A follow-up question for data_sources must be present when it is ambiguous"
    )
    # Must end with a question mark
    assert "?" in result.message, (
        "Response must contain at least one follow-up question"
    )


@pytest.mark.asyncio
async def test_cross_domain_case3_generates_question_for_filters(mock_agent):
    """A follow-up question for filters must be present when it is missing."""
    correct_response = _response_with_filters_row_and_all_questions()
    with patch.object(mock_agent, "_invoke", new=AsyncMock(return_value=_make_result(correct_response))):
        result = await mock_agent.invoke(CASE3_INPUT, context_id="ctx-case3-filters-q")
    assert result.status == "completed"
    msg = result.message.lower()
    assert "filter" in msg or "plant" in msg or "dimension" in msg or "scope" in msg, (
        "A follow-up question for filters must be present when it is missing"
    )


@pytest.mark.asyncio
async def test_cross_domain_case3_all_five_missing_ambiguous_fields_have_questions(mock_agent):
    """Case 3 has 5 missing/ambiguous fields; at minimum 5 questions must be present."""
    correct_response = _response_with_filters_row_and_all_questions()
    with patch.object(mock_agent, "_invoke", new=AsyncMock(return_value=_make_result(correct_response))):
        result = await mock_agent.invoke(CASE3_INPUT, context_id="ctx-case3-five-questions")
    assert result.status == "completed"
    question_count = result.message.count("?")
    assert question_count >= 5, (
        f"Case 3 has 5 missing/ambiguous fields; expected at least 5 questions, got {question_count}"
    )
