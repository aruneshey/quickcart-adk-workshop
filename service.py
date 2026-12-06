"""The support service: the one place that talks to ADK.

chat.py, run.py (and, in the next step, the web API) all use this class.
They never touch the Runner or the session service themselves.
"""

from dataclasses import dataclass, field

from google.adk.runners import Runner
from google.adk.sessions import BaseSessionService
from google.adk.sessions.sqlite_session_service import SqliteSessionService
from google.genai import types

from shop_agent.agent import app
from shop_agent.config import SESSIONS_DB


@dataclass
class Reply:
    """The agent's answer to one message."""

    agent: str  # which agent answered, for example "order_agent"
    text: str  # the answer
    tools_used: list[str] = field(default_factory=list)  # tools called on the way


@dataclass
class HistoryLine:
    """One line of a conversation's history."""

    author: str  # "user" or an agent's name
    text: str  # what was said, or which tool was called


class ConversationNotFoundError(Exception):
    """Raised when a user asks about a conversation that doesn't exist."""


class SupportService:
    """Starts conversations, sends messages and reads conversations back."""

    def __init__(self, session_service: BaseSessionService | None = None):
        # By default, conversations are saved in the SQLite file from the config.
        # Tests (step 14) can pass a different session service.
        self.session_service = session_service or SqliteSessionService(db_path=SESSIONS_DB)
        self.runner = Runner(app=app, session_service=self.session_service)

    async def start_conversation(self, user_id: str, customer_name: str = "") -> str:
        """Creates a new conversation and returns its ID."""
        state = {"customer_name": customer_name} if customer_name else {}
        session = await self.session_service.create_session(app_name=app.name, user_id=user_id, state=state)
        return session.id

    async def list_conversations(self, user_id: str) -> list[str]:
        """Returns the IDs of a user's conversations, oldest first."""
        response = await self.session_service.list_sessions(app_name=app.name, user_id=user_id)
        return [session.id for session in response.sessions]

    async def ask(self, user_id: str, session_id: str, text: str) -> Reply:
        """Sends one message into a conversation and returns the agent's reply."""
        await self._get_session(user_id, session_id)  # stops early if it doesn't exist

        message = types.Content(role="user", parts=[types.Part(text=text)])
        reply = Reply(agent="", text="Sorry, I didn't get an answer. Please try again.")

        async for event in self.runner.run_async(user_id=user_id, session_id=session_id, new_message=message):
            for call in event.get_function_calls():
                reply.tools_used.append(call.name or "")
            if event.error_message:
                reply.agent = event.author
                reply.text = f"Something went wrong: {event.error_message}"
            if event.is_final_response() and event.content and event.content.parts:
                answer = "".join(part.text or "" for part in event.content.parts).strip()
                if answer:
                    reply.agent = event.author
                    reply.text = answer
        return reply

    async def get_history(self, user_id: str, session_id: str) -> list[HistoryLine]:
        """Returns everything that happened in a conversation, in order."""
        session = await self._get_session(user_id, session_id)
        lines = []
        for event in session.events:
            for part in (event.content.parts or []) if event.content else []:
                if part.text:
                    lines.append(HistoryLine(author=event.author, text=part.text.strip()))
                elif part.function_call:
                    lines.append(HistoryLine(author=event.author, text=f"called {part.function_call.name}"))
        return lines

    async def get_state(self, user_id: str, session_id: str) -> dict:
        """Returns the state (saved facts) of a conversation."""
        session = await self._get_session(user_id, session_id)
        return dict(session.state)

    async def close(self) -> None:
        """Closes the Runner. Call this when the program stops."""
        await self.runner.close()

    async def _get_session(self, user_id: str, session_id: str):
        session = await self.session_service.get_session(app_name=app.name, user_id=user_id, session_id=session_id)
        if session is None:
            raise ConversationNotFoundError(f"No conversation {session_id} for user {user_id}.")
        return session
