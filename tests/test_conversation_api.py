
import pytest

from app import api
from app import conversation_database as conversations


# --------------------------------------------------
# Mock agent and memory functions
# --------------------------------------------------

def mock_ask_agent(user_message, conversation_history=None):

    if conversation_history is None:
        conversation_history = []

    answer = f"AI response to: {user_message}"

    updated_history = conversation_history + [
        {
            "role": "user",
            "content": user_message
        },
        {
            "role": "assistant",
            "content": answer
        }
    ]

    return answer, updated_history


def mock_title(first_message):
    return "Test Conversation"


def mock_memory_extraction(user_message, client, model):
    return []


@pytest.fixture
def mocked_agent(monkeypatch):

    monkeypatch.setattr(
        api,
        "ask_agent",
        mock_ask_agent
    )

    monkeypatch.setattr(
        api,
        "generate_conversation_title",
        mock_title
    )

    monkeypatch.setattr(
        api,
        "extract_and_save_memories",
        mock_memory_extraction
    )


# --------------------------------------------------
# Chat tests
# --------------------------------------------------

def test_create_new_chat_api(client, mocked_agent):

    response = client.post(
        "/chat",
        json={
            "message": "Hello SmartLife"
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert "conversation_id" in data
    assert data["answer"] == "AI response to: Hello SmartLife"

    assert len(data["history"]) == 2

    assert data["history"][0]["role"] == "user"
    assert data["history"][1]["role"] == "assistant"

    history = conversations.get_conversation_history(
        data["conversation_id"]
    )

    assert len(history) == 2


def test_continue_existing_chat_api(client, mocked_agent):

    conversation = conversations.create_conversation(
        "Existing Conversation"
    )

    conversation_id = conversation["id"]

    conversations.save_message(
        conversation_id,
        "user",
        "Previous question"
    )

    conversations.save_message(
        conversation_id,
        "assistant",
        "Previous answer"
    )

    response = client.post(
        "/chat",
        json={
            "message": "Another question",
            "conversation_id": conversation_id
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["conversation_id"] == conversation_id

    assert data["answer"] == "AI response to: Another question"

    assert len(data["history"]) == 4


def test_empty_chat_message_api(client):

    response = client.post(
        "/chat",
        json={
            "message": "   "
        }
    )

    assert response.status_code == 400


def test_invalid_chat_conversation_id_api(client, mocked_agent):

    response = client.post(
        "/chat",
        json={
            "message": "Hello",
            "conversation_id": "invalid-id"
        }
    )

    assert response.status_code == 400


def test_missing_chat_conversation_api(client, mocked_agent):

    response = client.post(
        "/chat",
        json={
            "message": "Hello",
            "conversation_id": "11111111-1111-1111-1111-111111111111"
        }
    )

    assert response.status_code == 404


# --------------------------------------------------
# Conversation retrieval tests
# --------------------------------------------------

def test_list_conversations_api(client):

    conversations.create_conversation("First Conversation")
    conversations.create_conversation("Second Conversation")

    response = client.get("/conversations")

    assert response.status_code == 200

    data = response.json()

    assert len(data["conversations"]) == 2


def test_get_conversation_api(client):

    conversation = conversations.create_conversation(
        "History Test"
    )

    conversation_id = conversation["id"]

    conversations.save_message(
        conversation_id,
        "user",
        "Hello"
    )

    conversations.save_message(
        conversation_id,
        "assistant",
        "Hi there"
    )

    response = client.get(
        f"/conversations/{conversation_id}"
    )

    assert response.status_code == 200

    data = response.json()

    assert data["conversation_id"] == conversation_id
    assert len(data["messages"]) == 2


def test_get_invalid_conversation_api(client):

    response = client.get(
        "/conversations/invalid-id"
    )

    assert response.status_code == 400


def test_get_missing_conversation_api(client):

    response = client.get(
        "/conversations/11111111-1111-1111-1111-111111111111"
    )

    assert response.status_code == 404


# --------------------------------------------------
# Conversation rename tests
# --------------------------------------------------

def test_rename_conversation_api(client):

    conversation = conversations.create_conversation(
        "Old Title"
    )

    conversation_id = conversation["id"]

    response = client.patch(
        f"/conversations/{conversation_id}",
        json={
            "title": "New Title"
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["conversation"]["title"] == "New Title"


def test_rename_missing_conversation_api(client):

    response = client.patch(
        "/conversations/11111111-1111-1111-1111-111111111111",
        json={
            "title": "New Title"
        }
    )

    assert response.status_code == 404


def test_rename_empty_conversation_title_api(client):

    conversation = conversations.create_conversation(
        "Original Title"
    )

    response = client.patch(
        f"/conversations/{conversation['id']}",
        json={
            "title": "   "
        }
    )

    assert response.status_code == 400


# --------------------------------------------------
# Conversation deletion tests
# --------------------------------------------------

def test_delete_conversation_api(client):

    conversation = conversations.create_conversation(
        "Delete Me"
    )

    conversation_id = conversation["id"]

    response = client.delete(
        f"/conversations/{conversation_id}"
    )

    assert response.status_code == 200
    assert response.json()["success"] is True

    history = conversations.get_conversation_history(
        conversation_id
    )

    assert "error" in history


def test_delete_missing_conversation_api(client):

    response = client.delete(
        "/conversations/11111111-1111-1111-1111-111111111111"
    )

    assert response.status_code == 404
