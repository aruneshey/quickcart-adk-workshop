"""Tests for how the team of agents is put together. No model is called."""

from shop_agent.agent import app, root_agent
from shop_agent.sub_agents.order_agent import order_agent
from shop_agent.sub_agents.product_agent import product_agent
from shop_agent.tools import get_order_status, get_product_info


def test_app_name_matches_folder():
    # adk web and the Runner find the agent by this name.
    assert app.name == "shop_agent"
    assert app.root_agent is root_agent


def test_front_desk_has_two_specialists():
    assert root_agent.sub_agents == [order_agent, product_agent]


def test_each_specialist_has_its_tool():
    assert order_agent.tools == [get_order_status]
    assert product_agent.tools == [get_product_info]


def test_state_placeholders_are_optional():
    # {key?} keeps the agent working when the key isn't in the state yet (for example in adk web).
    for agent in [root_agent, order_agent, product_agent]:
        instruction = str(agent.instruction)
        assert "{customer_name}" not in instruction
        assert "{last_order_id}" not in instruction
        assert "{last_order_item}" not in instruction
