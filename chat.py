"""Chat with the shop agent in the terminal.

The whole chat is ONE session, so the agent remembers what was said earlier.

Usage:
    python chat.py

While chatting, type:
    /history   to see everything this session remembers
    quit       to stop
"""

import asyncio

from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

from shop_agent.agent import app

# Who is chatting, and which conversation this is.
# We use fixed IDs, so every message goes into the same session.
USER_ID = "student"
SESSION_ID = "chat-1"


async def ask(runner: Runner, question: str) -> str:
    """Sends one message into our session and returns the agent's answer."""
    message = types.Content(role="user", parts=[types.Part(text=question)])
    answer = "Sorry, I didn't get an answer. Please try again."

    async for event in runner.run_async(user_id=USER_ID, session_id=SESSION_ID, new_message=message):
        # If something goes wrong (for example the model refuses), ADK says why here.
        if event.error_message:
            answer = f"Something went wrong: {event.error_message}"
        if event.is_final_response() and event.content and event.content.parts:
            text = "".join(part.text or "" for part in event.content.parts).strip()
            if text:
                answer = f"{event.author}: {text}"
    return answer


async def show_history(session_service: InMemorySessionService) -> None:
    """Prints every event stored in our session."""
    session = await session_service.get_session(app_name=app.name, user_id=USER_ID, session_id=SESSION_ID)
    if session is None:
        return
    print(f"\n--- Session '{SESSION_ID}' has {len(session.events)} events ---")
    for event in session.events:
        for part in (event.content.parts or []) if event.content else []:
            if part.text:
                print(f"  {event.author}: {part.text.strip()}")
            elif part.function_call:
                print(f"  {event.author} called {part.function_call.name}")
            elif part.function_response:
                print(f"  {part.function_response.name} returned a result")
    print("---")


async def main() -> None:
    # One session service and one Runner for the whole chat.
    session_service = InMemorySessionService()
    runner = Runner(app=app, session_service=session_service)

    # Create our session once, before the first message.
    await session_service.create_session(app_name=app.name, user_id=USER_ID, session_id=SESSION_ID)

    print("QuickCart support. Type /history to see the session, or quit to stop.")
    try:
        while True:
            question = input("\nYou: ").strip()
            if question.lower() in ("quit", "exit"):
                break
            if not question:
                continue
            if question == "/history":
                await show_history(session_service)
                continue
            print(await ask(runner, question))
    except (KeyboardInterrupt, EOFError):
        pass  # Ctrl+C or Ctrl+D also stops the chat
    finally:
        await runner.close()
        print("\nBye!")


if __name__ == "__main__":
    asyncio.run(main())
