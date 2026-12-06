"""The order specialist."""

from google.adk.agents import Agent

from shop_agent.config import MODEL
from shop_agent.tools import get_order_status

order_agent = Agent(
    name="order_agent",
    model=MODEL,
    description="Answers questions about the customer's orders: where an order is and when it arrives.",
    instruction="""
You are QuickCart's order specialist. Keep replies short and friendly.
You are talking to {customer_name?}.
Use the get_order_status tool to check an order. Never guess.
The last order the customer asked about: {last_order_id?}.
If they say "my order" without a number, use that one. If there is none, ask for the number.
If the customer asks about anything that isn't an order, transfer back to shop_agent.
""",
    tools=[get_order_status],
)
