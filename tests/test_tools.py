"""Tests for the tools: plain Python functions, so no model is needed."""

from types import SimpleNamespace
from typing import cast

from google.adk.tools import ToolContext

from shop_agent.tools import get_order_status, get_product_info


def fake_tool_context() -> ToolContext:
    """A stand-in for the ToolContext that ADK normally passes in. It only has a state."""
    return cast(ToolContext, SimpleNamespace(state={}))


def test_order_found():
    result = get_order_status("ORD-1001", fake_tool_context())
    assert result["item"] == "Wireless earbuds"
    assert result["status"] == "shipped"


def test_order_number_in_small_letters():
    result = get_order_status("ord-1002", fake_tool_context())
    assert result["status"] == "delivered"


def test_order_not_found():
    result = get_order_status("ORD-9999", fake_tool_context())
    assert "error" in result


def test_order_is_saved_to_state():
    tool_context = fake_tool_context()
    get_order_status("ord-1003", tool_context)
    assert tool_context.state["last_order_id"] == "ORD-1003"
    assert tool_context.state["last_order_item"] == "Smartwatch"


def test_missing_order_is_not_saved_to_state():
    tool_context = fake_tool_context()
    get_order_status("ORD-9999", tool_context)
    assert tool_context.state == {}


def test_product_found():
    result = get_product_info("Smartwatch")
    assert result["price"] == 249
    assert result["in_stock"] is False


def test_product_not_found_lists_what_we_sell():
    result = get_product_info("laptop")
    assert "error" in result
    assert "phone case" in result["products_we_sell"]
