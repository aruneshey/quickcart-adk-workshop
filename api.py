"""The shop agent as a web API.

Any app (a website, a phone app) can now talk to our agent over HTTP.
All the ADK work still happens in service.py.

Usage:
    uvicorn api:app --reload

Then open http://127.0.0.1:8000/docs to try it in the browser.
"""

from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, HTTPException, Request
from pydantic import BaseModel, Field

from service import ConversationNotFoundError, HistoryLine, Reply, SupportService


@asynccontextmanager
async def lifespan(app: FastAPI):
    # One service for the whole server: created when it starts, closed when it stops.
    app.state.service = SupportService()
    yield
    await app.state.service.close()


app = FastAPI(title="QuickCart Support API", lifespan=lifespan)


def get_service(request: Request) -> SupportService:
    """Gives each request the shared service. (Tests replace this in step 14.)"""
    return request.app.state.service


# What the requests must look like. FastAPI checks them for us.
class NewConversation(BaseModel):
    customer_name: str = ""


class Message(BaseModel):
    text: str = Field(min_length=1, max_length=2000)


class Conversation(BaseModel):
    session_id: str


@app.get("/health")
async def health() -> dict:
    """Says the server is running. Used by monitoring tools."""
    return {"status": "ok"}


@app.post("/users/{user_id}/conversations", status_code=201)
async def start_conversation(
    user_id: str, body: NewConversation, service: SupportService = Depends(get_service)
) -> Conversation:
    """Starts a new conversation for a user."""
    session_id = await service.start_conversation(user_id, body.customer_name)
    return Conversation(session_id=session_id)


@app.get("/users/{user_id}/conversations")
async def list_conversations(user_id: str, service: SupportService = Depends(get_service)) -> list[str]:
    """Lists a user's conversations, oldest first."""
    return await service.list_conversations(user_id)


@app.post("/users/{user_id}/conversations/{session_id}/messages")
async def send_message(
    user_id: str, session_id: str, body: Message, service: SupportService = Depends(get_service)
) -> Reply:
    """Sends a message and returns the agent's reply."""
    try:
        return await service.ask(user_id, session_id, body.text)
    except ConversationNotFoundError as error:
        raise HTTPException(status_code=404, detail=str(error))


@app.get("/users/{user_id}/conversations/{session_id}/history")
async def get_history(
    user_id: str, session_id: str, service: SupportService = Depends(get_service)
) -> list[HistoryLine]:
    """Returns everything that happened in a conversation."""
    try:
        return await service.get_history(user_id, session_id)
    except ConversationNotFoundError as error:
        raise HTTPException(status_code=404, detail=str(error))


@app.get("/users/{user_id}/conversations/{session_id}/state")
async def get_state(user_id: str, session_id: str, service: SupportService = Depends(get_service)) -> dict:
    """Returns the facts saved in a conversation."""
    try:
        return await service.get_state(user_id, session_id)
    except ConversationNotFoundError as error:
        raise HTTPException(status_code=404, detail=str(error))
