"""Tools about orders."""

from shop_agent.data import ORDERS


def get_order_status(order_id: str) -> dict:
    """Looks up the status of a customer's order.

    Args:
        order_id: The order number, for example "ORD-1001".

    Returns:
        The item and its status, or an error if the order doesn't exist.
    """
    order = ORDERS.get(order_id.upper())
    if order is None:
        return {"error": f"There is no order with the number {order_id}."}
    return order
