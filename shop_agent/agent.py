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


# --- The team ---------------------------------------------------------------
# Each specialist does one job and has only the tool it needs.
# The `description` is how the main agent knows who to send each question to.

order_agent = Agent(
    name="order_agent",
    model="gemini-3.8-flash",
    description="Answers questions about the customer's orders: where an order is and when it arrives.",
    instruction="""
You are QuickCart's order specialist. Keep replies short and friendly.
Use the get_order_status tool to check an order. Never guess.
If the customer hasn't told you their order number, ask for it.
If the customer asks about anything that isn't an order, transfer back to shop_agent.
""",
    tools=[get_order_status],
)

product_agent = Agent(
    name="product_agent",
    model="gemini-3.8-flash",
    description="Answers questions about products: price, whether it is in stock, and features.",
    instruction="""
You are QuickCart's product specialist. Keep replies short and friendly.
Use the get_product_info tool to look up a product. Never invent details.
If the customer asks about anything that isn't a product, transfer back to shop_agent.
""",
    tools=[get_product_info],
)

# The main agent: the customer always starts here.
# It has no tools. Its job is to send each question to the right specialist.
root_agent = Agent(
    name="shop_agent",
    model="gemini-3.8-flash",
    description="QuickCart's front desk. Sends each question to the right specialist.",
    instruction="""
You are the front desk of QuickCart's customer support, an online shop.
Don't answer order or product questions yourself. Transfer them:
- Questions about an order (where is it, when does it arrive): transfer to order_agent.
- Questions about a product (price, stock, features): transfer to product_agent.
For a greeting, say hello and explain what you can help with.
For anything else, politely say you can only help with QuickCart orders and products.
""",
    sub_agents=[order_agent, product_agent],
)
