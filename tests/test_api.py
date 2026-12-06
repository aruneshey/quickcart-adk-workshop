"""Tests for the web API. A fake service stands in for the real one, so no model is called."""

import pytest
from fastapi.testclient import TestClient

from api import app, get_service
from service import ConversationNotFoundError, HistoryLine, Reply


class FakeService:
    """Looks like SupportService to the API, but answers instantly with fixed replies."""

    def __init__(self):
        self.conversations = {"alice": ["conv-1"]}

    async def start_conversation(self, user_id, customer_name=""):
        return "conv-2"

    async def list_conversations(self, user_id):
        return self.conversations.get(user_id, [])

    async def ask(self, user_id, session_id, text):
        self._check(user_id, session_id)
        return Reply(agent="order_agent", text="It arrives Friday.", tools_used=["get_order_status"])

    async def get_history(self, user_id, session_id):
        self._check(user_id, session_id)
        return [HistoryLine(author="user", text="Where is ORD-1001?")]

    async def get_state(self, user_id, session_id):
        self._check(user_id, session_id)
        return {"customer_name": "Alice"}

    def _check(self, user_id, session_id):
        if session_id not in self.conversations.get(user_id, []):
            raise ConversationNotFoundError(f"No conversation {session_id} for user {user_id}.")


@pytest.fixture
def client():
    # Swap the real service for the fake one, only while this test runs.
    app.dependency_overrides[get_service] = lambda: FakeService()
    yield TestClient(app)
    app.dependency_overrides.clear()


def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_start_conversation(client):
    response = client.post("/users/alice/conversations", json={"customer_name": "Alice"})
    assert response.status_code == 201
    assert response.json() == {"session_id": "conv-2"}


def test_list_conversations(client):
    assert client.get("/users/alice/conversations").json() == ["conv-1"]
    assert client.get("/users/bob/conversations").json() == []


def test_send_message(client):
    response = client.post("/users/alice/conversations/conv-1/messages", json={"text": "Where is ORD-1001?"})
    assert response.status_code == 200
    assert response.json() == {
        "agent": "order_agent",
        "text": "It arrives Friday.",
        "tools_used": ["get_order_status"],
    }


def test_empty_message_is_rejected(client):
    response = client.post("/users/alice/conversations/conv-1/messages", json={"text": ""})
    assert response.status_code == 422


def test_unknown_conversation_is_404(client):
    response = client.post("/users/alice/conversations/nope/messages", json={"text": "Hi"})
    assert response.status_code == 404


def test_other_users_conversation_is_404(client):
    assert client.get("/users/bob/conversations/conv-1/history").status_code == 404
    assert client.get("/users/bob/conversations/conv-1/state").status_code == 404


def test_history_and_state(client):
    history = client.get("/users/alice/conversations/conv-1/history").json()
    assert history == [{"author": "user", "text": "Where is ORD-1001?"}]
    assert client.get("/users/alice/conversations/conv-1/state").json() == {"customer_name": "Alice"}
