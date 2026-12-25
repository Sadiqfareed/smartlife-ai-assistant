
import pytest

from app.memory_database import (
    save_memory,
    get_memories,
    update_memory,
    delete_memory
)


def test_save_memory(postgres_test_db):
    memory = save_memory(
        "preference",
        "I prefer step-by-step explanations."
    )

    assert memory["category"] == "preference"
    assert memory["content"] == "I prefer step-by-step explanations."
    assert memory["id"] is not None


def test_get_memories(postgres_test_db):
    save_memory("preference", "I prefer detailed explanations.")
    save_memory("project", "I am building SmartLife.")

    memories = get_memories()

    assert len(memories) == 2


def test_get_memories_by_category(postgres_test_db):
    save_memory("preference", "I prefer Python.")
    save_memory("project", "I am building an AI assistant.")

    memories = get_memories(category="preference")

    assert len(memories) == 1
    assert memories[0]["category"] == "preference"


def test_update_memory(postgres_test_db):
    memory = save_memory(
        "preference",
        "I prefer short answers."
    )

    updated = update_memory(
        memory["id"],
        content="I prefer detailed answers."
    )

    assert updated["content"] == "I prefer detailed answers."


def test_delete_memory(postgres_test_db):
    memory = save_memory(
        "project",
        "Temporary project memory."
    )

    result = delete_memory(memory["id"])

    assert result["success"] is True
    assert get_memories() == []


def test_save_memory_rejects_empty_content(postgres_test_db):
    with pytest.raises(ValueError):
        save_memory("preference", "   ")


def test_save_memory_rejects_empty_category(postgres_test_db):
    with pytest.raises(ValueError):
        save_memory("   ", "Some memory")


def test_update_memory_rejects_invalid_id(postgres_test_db):
    with pytest.raises(ValueError):
        update_memory("invalid-id", content="Updated content")


def test_delete_memory_rejects_missing_id(postgres_test_db):
    with pytest.raises(ValueError, match="Memory not found"):
        delete_memory("00000000-0000-0000-0000-000000000001")
