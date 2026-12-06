"""Ask the shop agent one question, then exit.

Usage:
    python run.py "Where is my order ORD-1001?"
"""

import asyncio
import sys

from google.adk.sessions import InMemorySessionService

from service import SupportService

USER_ID = "student"


async def ask(question: str) -> None:
    # One question needs no saved history, so we keep this session in memory.
    service = SupportService(session_service=InMemorySessionService())
    try:
        session_id = await service.start_conversation(USER_ID)
        print(f"You: {question}\n")
        reply = await service.ask(USER_ID, session_id, question)
        if reply.tools_used:
            print(f"  (tools used: {', '.join(reply.tools_used)})")
        print(f"\n{reply.agent}: {reply.text}")
    finally:
        await service.close()


if __name__ == "__main__":
    question = " ".join(sys.argv[1:]) or "Where is my order ORD-1001?"
    asyncio.run(ask(question))
