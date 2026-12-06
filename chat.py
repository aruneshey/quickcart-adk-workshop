"""Chat with the shop agent in the terminal.

Each customer has their own conversations (sessions).
A new session starts with an empty memory.

Usage:
    python chat.py

While chatting, type:
    /new        start a new conversation
    /sessions   list your conversations
    /switch 2   go back to conversation number 2
    /history    see everything this conversation remembers
    quit        stop
"""

import asyncio

from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

from shop_agent.agent import app


async def ask(runner: Runner, user_id: str, session_id: str, question: str) -> str:
    """Sends one message into a session and returns the agent's answer."""
    message = types.Content(role="user", parts=[types.Part(text=question)])
    answer = "Sorry, I didn't get an answer. Please try again."

    async for event in runner.run_async(user_id=user_id, session_id=session_id, new_message=message):
        if event.error_message:
            answer = f"Something went wrong: {event.error_message}"
        if event.is_final_response() and event.content and event.content.parts:
            text = "".join(part.text or "" for part in event.content.parts).strip()
            if text:
                answer = f"{event.author}: {text}"
    return answer


async def new_session(session_service: InMemorySessionService, user_id: str) -> str:
    """Creates a new, empty conversation and returns its ID."""
    # We don't pass a session_id, so ADK makes up a unique one for us.
    session = await session_service.create_session(app_name=app.name, user_id=user_id)
    print(f"(Started a new conversation: {session.id})")
    return session.id


async def list_session_ids(session_service: InMemorySessionService, user_id: str) -> list[str]:
    """Returns the IDs of all conversations of this customer."""
    response = await session_service.list_sessions(app_name=app.name, user_id=user_id)
    return [session.id for session in response.sessions]


async def show_history(session_service: InMemorySessionService, user_id: str, session_id: str) -> None:
    """Prints every event stored in one session."""
    session = await session_service.get_session(app_name=app.name, user_id=user_id, session_id=session_id)
    if session is None:
        return
    print(f"\n--- Conversation {session_id} has {len(session.events)} events ---")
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
    session_service = InMemorySessionService()
    runner = Runner(app=app, session_service=session_service)

    # The user ID says WHO is chatting. Each customer has their own sessions.
    user_id = input("Your name: ").strip().lower() or "student"
    session_id = await new_session(session_service, user_id)

    print("QuickCart support. Commands: /new  /sessions  /switch N  /history  quit")
    try:
        while True:
            question = input("\nYou: ").strip()
            if question.lower() in ("quit", "exit"):
                break
            if not question:
                continue

            if question == "/new":
                session_id = await new_session(session_service, user_id)
            elif question == "/sessions":
                for number, sid in enumerate(await list_session_ids(session_service, user_id), start=1):
                    marker = "  <- you are here" if sid == session_id else ""
                    print(f"  {number}. {sid}{marker}")
            elif question.startswith("/switch"):
                ids = await list_session_ids(session_service, user_id)
                number = question.removeprefix("/switch").strip()
                if number.isdigit() and 1 <= int(number) <= len(ids):
                    session_id = ids[int(number) - 1]
                    print(f"(Switched to conversation {session_id})")
                else:
                    print("Type /sessions to see the numbers, then for example: /switch 1")
            elif question == "/history":
                await show_history(session_service, user_id, session_id)
            else:
                print(await ask(runner, user_id, session_id, question))
    except (KeyboardInterrupt, EOFError):
        pass
    finally:
        await runner.close()
        print("\nBye!")


if __name__ == "__main__":
    asyncio.run(main())
