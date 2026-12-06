"""Run the shop agent from our own code, without adk web.

Usage:
    python run.py "Where is my order ORD-1001?"
"""

import asyncio
import sys

from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

from shop_agent.agent import app

USER_ID = "student"


async def ask(question: str) -> None:
    # 1. A place to keep conversations. (Step 07 explains sessions.)
    session_service = InMemorySessionService()

    # 2. The Runner runs our App: it calls the model, runs the tools
    #    and moves the conversation between agents.
    runner = Runner(app=app, session_service=session_service)

    # 3. Every message belongs to a session: one conversation with one user.
    session = await session_service.create_session(app_name=app.name, user_id=USER_ID)

    # 4. Wrap the question as a message from the user.
    message = types.Content(role="user", parts=[types.Part(text=question)])
    print(f"You: {question}\n")

    # 5. Run it. The Runner gives back "events", one at a time, as things happen.
    async for event in runner.run_async(user_id=USER_ID, session_id=session.id, new_message=message):
        for call in event.get_function_calls():
            print(f"  [{event.author}] calls {call.name} {call.args}")
        for result in event.get_function_responses():
            print(f"  [{event.author}] {result.name} returned {result.response}")
        if event.is_final_response() and event.content and event.content.parts:
            answer = "".join(part.text or "" for part in event.content.parts).strip()
            if answer:
                print(f"\n{event.author}: {answer}")

    # 6. Close the Runner when we're done.
    await runner.close()


if __name__ == "__main__":
    question = " ".join(sys.argv[1:]) or "Where is my order ORD-1001?"
    asyncio.run(ask(question))
