"""The front desk agent, and the App that wraps the whole team."""

from google.adk.agents import Agent
from google.adk.agents.context_cache_config import ContextCacheConfig
from google.adk.apps import App

from shop_agent.config import MODEL
from shop_agent.sub_agents.order_agent import order_agent
from shop_agent.sub_agents.product_agent import product_agent

# The main agent: the customer always starts here.
# It has no tools. Its job is to send each question to the right specialist.
root_agent = Agent(
    name="shop_agent",
    model=MODEL,
    description="QuickCart's front desk. Sends each question to the right specialist.",
    instruction="""
You are the front desk of QuickCart's customer support, an online shop.
The customer's name is {customer_name?}. If you know it, greet them by name.
Don't answer order or product questions yourself. Transfer them:
- Questions about an order (where is it, when does it arrive): transfer to order_agent.
- Questions about a product (price, stock, features): transfer to product_agent.
  This includes questions about the item in the customer's last order: {last_order_item?}.
For a greeting, say hello and explain what you can help with.
For anything else, politely say you can only help with QuickCart orders and products.
""",
    sub_agents=[order_agent, product_agent],
)

# An App wraps the root agent with settings for the whole team.
# The name must match the folder name: shop_agent.
app = App(
    name="shop_agent",
    root_agent=root_agent,
    # Lets Gemini reuse ("cache") the long, unchanging start of each prompt,
    # which saves cost when agents transfer. Only kicks in once prompts are big enough.
    context_cache_config=ContextCacheConfig(),
)
