"""Evals: does the agent behave well? These DO call Gemini.

Run them on purpose (they take a minute and cost a little):

    pytest evals

Plain `pytest` only runs the fast tests in tests/, not these.
"""

import asyncio
from pathlib import Path

from google.adk.evaluation.agent_evaluator import AgentEvaluator

from shop_agent.agent import app

EVAL_SET = Path(__file__).parent / "shop.evalset.json"


def test_shop_support_evals():
    # Runs every case in shop.evalset.json and scores it with the criteria
    # in test_config.json (same folder). Fails if any score is below its threshold.
    asyncio.run(AgentEvaluator.evaluate(agent_module=app, eval_dataset_file_path_or_dir=str(EVAL_SET)))
