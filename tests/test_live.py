"""One end-to-end test that DOES call Gemini. Skipped unless you ask for it:

    RUN_LIVE_TESTS=1 pytest tests/test_live.py      (macOS / Linux)

It needs your API key, costs a little, and the model's wording can change,
so we only check facts that must be in every good answer.
"""

import asyncio
import os

import pytest
from google.adk.sessions import InMemorySessionService

from service import SupportService

pytestmark = pytest.mark.skipif(os.getenv("RUN_LIVE_TESTS") != "1", reason="set RUN_LIVE_TESTS=1 to run")


def test_order_question_end_to_end():
    async def scenario():
        service = SupportService(session_service=InMemorySessionService())
        try:
            session_id = await service.start_conversation("alice", "Alice")
            reply = await service.ask("alice", session_id, "Where is my order ORD-1001?")
            state = await service.get_state("alice", session_id)
            return reply, state
        finally:
            await service.close()

    reply, state = asyncio.run(scenario())
    assert reply.agent == "order_agent"
    assert "get_order_status" in reply.tools_used
    assert "friday" in reply.text.lower()
    assert state["last_order_id"] == "ORD-1001"
