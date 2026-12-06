"""Tests for SupportService, using in-memory sessions. No model is called."""

import asyncio

import pytest
from google.adk.sessions import InMemorySessionService

from service import ConversationNotFoundError, SupportService


def run(coroutine):
    """Runs one async call and returns its result."""
    return asyncio.run(coroutine)


@pytest.fixture
def service():
    # A fresh service for every test, with sessions kept in memory (no sessions.db file).
    service = SupportService(session_service=InMemorySessionService())
    yield service
    run(service.close())


def test_new_conversation_knows_the_customer_name(service):
    session_id = run(service.start_conversation("alice", "Alice"))
    assert run(service.get_state("alice", session_id)) == {"customer_name": "Alice"}


def test_new_conversation_has_no_history(service):
    session_id = run(service.start_conversation("alice", "Alice"))
    assert run(service.get_history("alice", session_id)) == []


def test_each_user_sees_only_their_own_conversations(service):
    first = run(service.start_conversation("alice"))
    second = run(service.start_conversation("alice"))
    bobs = run(service.start_conversation("bob"))

    assert run(service.list_conversations("alice")) == [first, second]
    assert run(service.list_conversations("bob")) == [bobs]


def test_unknown_conversation_raises_our_error(service):
    with pytest.raises(ConversationNotFoundError):
        run(service.get_history("alice", "no-such-id"))


def test_cannot_read_another_users_conversation(service):
    session_id = run(service.start_conversation("alice"))
    with pytest.raises(ConversationNotFoundError):
        run(service.get_state("bob", session_id))


def test_ask_unknown_conversation_raises_before_calling_the_model(service):
    with pytest.raises(ConversationNotFoundError):
        run(service.ask("alice", "no-such-id", "Hi!"))
