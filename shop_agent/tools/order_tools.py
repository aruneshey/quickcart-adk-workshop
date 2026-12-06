"""Tools about orders."""

from google.adk.tools import ToolContext

from shop_agent.data import ORDERS


def get_order_status(order_id: str, tool_context: ToolContext) -> dict:
    """Looks up the status of a customer's order.

    Args:
        order_id: The order number, for example "ORD-1001".

    Returns:
        The item and its status, or an error if the order doesn't exist.
    """
    order = ORDERS.get(order_id.upper())
    if order is None:
        return {"error": f"There is no order with the number {order_id}."}

    # Remember this order in the session's state, so all agents can use it later.
    tool_context.state["last_order_id"] = order_id.upper()
    tool_context.state["last_order_item"] = order["item"]
    return order
