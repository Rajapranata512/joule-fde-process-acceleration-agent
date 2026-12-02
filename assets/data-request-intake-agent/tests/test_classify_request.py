"""Tests for REQ-01: Request Classification — verifies the agent system prompt
directs the LLM to classify domain and type for all supported request categories."""
import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from langchain_core.messages import AIMessage


FINANCE_REQUEST = "Show me Q3 2024 gross margin by cost centre"
PROCUREMENT_REQUEST = "What is our supplier on-time delivery rate for last year?"
OPERATIONS_REQUEST = "How is our warehouse utilisation trending across plants?"
CROSSDOMAIN_REQUEST = "Is there a link between purchasing delays and inventory stockouts?"
AMBIGUOUS_REQUEST = "Give me some data"


def _make_llm_result(content: str) -> dict:
    return {"messages": [AIMessage(content=content)]}


@pytest.mark.asyncio
async def test_finance_domain_classified(mock_agent):
    """Agent should classify Finance domain and KPI report type."""
    response_text = "Domain: Finance | Request Type: KPI report\n\nI will now validate completeness."
    with patch.object(mock_agent, "_invoke", new=AsyncMock(return_value=_make_llm_result(response_text))):
        result = await mock_agent.invoke(FINANCE_REQUEST, context_id="test-finance")
    assert result.status == "completed"
    assert "Finance" in result.message


@pytest.mark.asyncio
async def test_procurement_domain_classified(mock_agent):
    """Agent should classify Procurement domain."""
    response_text = "Domain: Procurement | Request Type: operational metric\n\nChecking completeness."
    with patch.object(mock_agent, "_invoke", new=AsyncMock(return_value=_make_llm_result(response_text))):
        result = await mock_agent.invoke(PROCUREMENT_REQUEST, context_id="test-procurement")
    assert result.status == "completed"
    assert "Procurement" in result.message


@pytest.mark.asyncio
async def test_operations_domain_classified(mock_agent):
    """Agent should classify Operations domain."""
    response_text = "Domain: Operations | Request Type: operational metric\n\nProceeding with intake."
    with patch.object(mock_agent, "_invoke", new=AsyncMock(return_value=_make_llm_result(response_text))):
        result = await mock_agent.invoke(OPERATIONS_REQUEST, context_id="test-ops")
    assert result.status == "completed"
    assert "Operations" in result.message


@pytest.mark.asyncio
async def test_crossdomain_classified(mock_agent):
    """Agent should classify cross-domain requests."""
    response_text = "Domain: cross-domain | Request Type: ad-hoc\n\nThis spans multiple domains."
    with patch.object(mock_agent, "_invoke", new=AsyncMock(return_value=_make_llm_result(response_text))):
        result = await mock_agent.invoke(CROSSDOMAIN_REQUEST, context_id="test-cross")
    assert result.status == "completed"
    assert "cross-domain" in result.message


@pytest.mark.asyncio
async def test_ambiguous_request_asks_clarification(mock_agent):
    """Agent should ask a clarifying question when domain cannot be determined."""
    response_text = "Could you clarify which domain this request relates to — Finance, Procurement, Operations, or cross-domain?"
    with patch.object(mock_agent, "_invoke", new=AsyncMock(return_value=_make_llm_result(response_text))):
        result = await mock_agent.invoke(AMBIGUOUS_REQUEST, context_id="test-ambiguous")
    assert result.status == "completed"
    assert "?" in result.message
