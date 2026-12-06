from google.adk.agents import Agent

# Pretend order database. A real shop would look these up in its database.
ORDERS = {
    "ORD-1001": {"item": "Wireless earbuds", "status": "shipped", "arrives": "Friday"},
    "ORD-1002": {"item": "Phone case", "status": "delivered"},
    "ORD-1003": {"item": "Smartwatch", "status": "being packed"},
}


# A tool is a normal Python function. The agent reads its name, its inputs
# and its docstring (the text in triple quotes) to decide when to call it.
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


root_agent = Agent(
    name="shop_agent",
    model="gemini-3.8-flash",
    instruction="""
You are a friendly customer support assistant for QuickCart, an online shop.
Answer the customer's questions politely and keep your replies short.
If you don't know something, say so. Never make up order details.

To check an order, use the get_order_status tool.
If the customer hasn't told you their order number, ask for it.
""",
    tools=[get_order_status],
)
