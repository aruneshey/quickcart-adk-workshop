"""Chat with the shop agent in the terminal.

All the ADK work happens in service.py. This file only reads what you type
and prints the answers.

Usage:
    python chat.py

While chatting, type:
    /new        start a new conversation
    /sessions   list your conversations
    /switch 2   go back to conversation number 2
    /history    see everything this conversation remembers
    /state      see the state of this conversation
    quit        stop
"""

import asyncio

from service import SupportService


async def main() -> None:
    service = SupportService()

    # The user ID says WHO is chatting. Each customer has their own conversations.
    name = input("Your name: ").strip().title() or "Student"
    user_id = name.lower()

    # Welcome back: continue your most recent conversation, if you have one.
    ids = await service.list_conversations(user_id)
    if ids:
        session_id = ids[-1]
        print(f"(Welcome back! Continuing conversation {session_id}. Type /new for a fresh one.)")
    else:
        session_id = await service.start_conversation(user_id, name)
        print(f"(Started a new conversation: {session_id})")

    print("QuickCart support. Commands: /new  /sessions  /switch N  /history  /state  quit")
    try:
        while True:
            question = input("\nYou: ").strip()
            if question.lower() in ("quit", "exit"):
                break
            if not question:
                continue

            if question == "/new":
                session_id = await service.start_conversation(user_id, name)
                print(f"(Started a new conversation: {session_id})")
            elif question == "/sessions":
                for number, sid in enumerate(await service.list_conversations(user_id), start=1):
                    marker = "  <- you are here" if sid == session_id else ""
                    print(f"  {number}. {sid}{marker}")
            elif question.startswith("/switch"):
                ids = await service.list_conversations(user_id)
                number = question.removeprefix("/switch").strip()
                if number.isdigit() and 1 <= int(number) <= len(ids):
                    session_id = ids[int(number) - 1]
                    print(f"(Switched to conversation {session_id})")
                else:
                    print("Type /sessions to see the numbers, then for example: /switch 1")
            elif question == "/history":
                for line in await service.get_history(user_id, session_id):
                    print(f"  {line.author}: {line.text}")
            elif question == "/state":
                for key, value in (await service.get_state(user_id, session_id)).items():
                    print(f"  {key} = {value!r}")
            else:
                reply = await service.ask(user_id, session_id, question)
                print(f"{reply.agent}: {reply.text}")
    except (KeyboardInterrupt, EOFError):
        pass
    finally:
        await service.close()
        print("\nBye!")


if __name__ == "__main__":
    asyncio.run(main())
