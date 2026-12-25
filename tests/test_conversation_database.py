
from app.conversation_database import (
    create_conversation,
    save_message,
    get_conversation_history,
    list_conversations,
    rename_conversation,
    delete_conversation
)


def test_create_conversation(postgres_test_db):
    result = create_conversation("Test conversation")

    assert result["id"]
    assert result["title"] == "Test conversation"


def test_save_and_retrieve_messages(postgres_test_db):
    conversation = create_conversation("Memory test")
    conversation_id = conversation["id"]

    save_message(
        conversation_id,
        "user",
        "My favourite language is Python."
    )

    save_message(
        conversation_id,
        "assistant",
        "Your favourite language is Python."
    )

    history = get_conversation_history(conversation_id)

    assert len(history) == 2
    assert history[0]["role"] == "user"
    assert history[0]["content"] == (
        "My favourite language is Python."
    )
    assert history[1]["role"] == "assistant"


def test_list_conversations(postgres_test_db):
    create_conversation("First conversation")
    create_conversation("Second conversation")

    result = list_conversations()

    assert len(result) == 2
    assert all("id" in item for item in result)


def test_invalid_conversation_id(postgres_test_db):
    result = get_conversation_history("invalid-id")

    assert result == {"error": "Invalid conversation ID"}


def test_invalid_message_role(postgres_test_db):
    conversation = create_conversation()

    result = save_message(
        conversation["id"],
        "system",
        "This should not be saved."
    )

    assert result == {"error": "Invalid message role"}


def test_missing_conversation(postgres_test_db):
    result = save_message(
        "00000000-0000-0000-0000-000000000000",
        "user",
        "Hello"
    )

    assert result == {"error": "Conversation not found"}



def test_rename_conversation(postgres_test_db):
    conversation = create_conversation("Original title")

    result = rename_conversation(
        conversation["id"],
        "Updated title"
    )

    assert "error" not in result
    assert result["id"] == conversation["id"]
    assert result["title"] == "Updated title"


def test_rename_conversation_with_empty_title(postgres_test_db):
    conversation = create_conversation("Original title")

    result = rename_conversation(
        conversation["id"],
        "   "
    )

    assert result == {
        "error": "Conversation title cannot be empty"
    }


def test_rename_missing_conversation(postgres_test_db):
    result = rename_conversation(
        "00000000-0000-0000-0000-000000000001",
        "Updated title"
    )

    assert result == {
        "error": "Conversation not found"
    }



def test_delete_conversation(postgres_test_db):
    conversation = create_conversation("Conversation to delete")

    result = delete_conversation(conversation["id"])

    assert result["success"] is True
    assert result["id"] == conversation["id"]

    history = get_conversation_history(conversation["id"])

    assert history == {
        "error": "Conversation not found"
    }


def test_delete_conversation_with_messages(postgres_test_db):
    conversation = create_conversation("Conversation with messages")

    save_message(
        conversation["id"],
        "user",
        "Hello SmartLife"
    )

    save_message(
        conversation["id"],
        "assistant",
        "Hello! How can I help?"
    )

    result = delete_conversation(conversation["id"])

    assert result["success"] is True

    history = get_conversation_history(conversation["id"])

    assert history == {
        "error": "Conversation not found"
    }


def test_delete_missing_conversation(postgres_test_db):
    result = delete_conversation(
        "00000000-0000-0000-0000-000000000001"
    )

    assert result == {
        "error": "Conversation not found"
    }
