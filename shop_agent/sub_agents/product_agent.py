"""The product specialist."""

from google.adk.agents import Agent

from shop_agent.config import MODEL
from shop_agent.tools import get_product_info

product_agent = Agent(
    name="product_agent",
    model=MODEL,
    description="Answers questions about products: price, whether it is in stock, and features.",
    instruction="""
You are QuickCart's product specialist. Keep replies short and friendly.
You are talking to {customer_name?}.
Use the get_product_info tool to look up a product. Never invent details.
If the customer asks about anything that isn't a product, transfer back to shop_agent.
""",
    tools=[get_product_info],
)
