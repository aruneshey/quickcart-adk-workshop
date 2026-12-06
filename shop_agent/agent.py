from google.adk.agents import Agent

# Pretend order database. A real shop would look these up in its database.
ORDERS = {
    "ORD-1001": {"item": "Wireless earbuds", "status": "shipped", "arrives": "Friday"},
    "ORD-1002": {"item": "Phone case", "status": "delivered"},
    "ORD-1003": {"item": "Smartwatch", "status": "being packed"},
}

# Pretend product catalogue: everything QuickCart sells.
PRODUCTS = {
    "wireless earbuds": {"price": 59, "in_stock": True, "about": "8 hours of battery, sweat-resistant."},
    "phone case": {"price": 19, "in_stock": True, "about": "Soft silicone, fits phones up to 6.7 inches."},
    "smartwatch": {"price": 249, "in_stock": False, "about": "Waterproof, tracks heart rate and sleep."},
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


def get_product_info(product_name: str) -> dict:
    """Looks up a product's price (in dollars), whether it is in stock, and what it does.

    Args:
        product_name: The product's name, for example "smartwatch".

    Returns:
        The product's details, or an error and the list of products we sell.
    """
    product = PRODUCTS.get(product_name.lower())
    if product is None:
        return {
            "error": f"We don't sell {product_name}.",
            "products_we_sell": list(PRODUCTS),
        }
    return product


root_agent = Agent(
    name="shop_agent",
    model="gemini-3.8-flash",
    instruction="""
You are a friendly customer support assistant for QuickCart, an online shop.
Answer the customer's questions politely and keep your replies short.
If you don't know something, say so. Never make up order or product details.

To check an order, use the get_order_status tool.
If the customer hasn't told you their order number, ask for it.

For questions about a product (price, stock, features), use the get_product_info tool.
""",
    tools=[get_order_status, get_product_info],
)
