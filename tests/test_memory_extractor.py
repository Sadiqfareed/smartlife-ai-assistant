
import json

from types import SimpleNamespace

from app import memory_database
from app import memory_extractor


def create_fake_client(memories):
    """Simulate an Ollama JSON response."""

    response = SimpleNamespace(
        message=SimpleNamespace(
            content=json.dumps({"memories": memories})
        )
    )

    def fake_chat(**kwargs):
        return response

    return SimpleNamespace(chat=fake_chat)


def create_sequential_fake_client(responses):
    """Simulate multiple sequential Ollama JSON responses."""

    response_queue = [
        SimpleNamespace(
            message=SimpleNamespace(content=json.dumps(response))
        )
        for response in responses
    ]

    def fake_chat(**kwargs):
        if not response_queue:
            raise AssertionError("Unexpected Ollama call")

        return response_queue.pop(0)

    return SimpleNamespace(chat=fake_chat)



def test_extract_and_save_valid_memory(postgres_test_db):

    client = create_fake_client([
        {
            "category": "preference",
            "content": "The user prefers step-by-step explanations."
        }
    ])

    saved = memory_extractor.extract_and_save_memories(
        "I prefer step-by-step explanations.",
        client,
        "qwen3:8b"
    )

    assert len(saved) == 1
    assert saved[0]["category"] == "preference"

    memories = memory_database.get_memories()

    assert len(memories) == 1


def test_extractor_skips_duplicate_memory(postgres_test_db):

    memory_database.save_memory(
        "preference",
        "The user prefers step-by-step explanations."
    )

    client = create_fake_client([
        {
            "category": "preference",
            "content": "The user prefers step-by-step explanations."
        }
    ])

    saved = memory_extractor.extract_and_save_memories(
        "I prefer step-by-step explanations.",
        client,
        "qwen3:8b"
    )

    assert saved == []
    assert len(memory_database.get_memories()) == 1


def test_extractor_rejects_invalid_category(postgres_test_db):

    client = create_fake_client([
        {
            "category": "unknown",
            "content": "Some information."
        }
    ])

    saved = memory_extractor.extract_and_save_memories(
        "Some information about me.",
        client,
        "qwen3:8b"
    )

    assert saved == []
    assert memory_database.get_memories() == []


def test_extractor_handles_invalid_json(postgres_test_db):

    response = SimpleNamespace(
        message=SimpleNamespace(content="This is not JSON")
    )

    client = SimpleNamespace(
        chat=lambda **kwargs: response
    )

    saved = memory_extractor.extract_and_save_memories(
        "I enjoy learning Python.",
        client,
        "qwen3:8b"
    )

    assert saved == []
    assert memory_database.get_memories() == []


def test_extractor_ignores_empty_message(postgres_test_db):

    def fake_chat(**kwargs):
        raise AssertionError("Ollama should not be called")

    client = SimpleNamespace(chat=fake_chat)

    saved = memory_extractor.extract_and_save_memories(
        "   ",
        client,
        "qwen3:8b"
    )

    assert saved == []



def test_extractor_skips_semantic_duplicate(postgres_test_db):

    memory_database.save_memory(
        "preference",
        "The user prefers step-by-step explanations."
    )

    client = create_sequential_fake_client([
        {
            "memories": [
                {
                    "category": "preference",
                    "content": (
                        "The user likes explanations "
                        "broken down into individual steps."
                    )
                }
            ]
        },
        {
            "action": "DUPLICATE",
            "memory_id": None,
            "content": None
        }
    ])

    saved = memory_extractor.extract_and_save_memories(
        "I like explanations broken down into individual steps.",
        client,
        "qwen3:8b"
    )

    assert saved == []
    assert len(memory_database.get_memories()) == 1


def test_extractor_updates_existing_memory(postgres_test_db):

    existing = memory_database.save_memory(
        "preference",
        "The user prefers step-by-step explanations."
    )

    client = create_sequential_fake_client([
        {
            "memories": [
                {
                    "category": "preference",
                    "content": (
                        "The user prefers step-by-step explanations "
                        "with practical Python examples."
                    )
                }
            ]
        },
        {
            "action": "UPDATE",
            "memory_id": str(existing["id"]),
            "content": (
                "The user prefers step-by-step explanations "
                "with practical Python examples."
            )
        }
    ])

    saved = memory_extractor.extract_and_save_memories(
        "I prefer step-by-step explanations with practical Python examples.",
        client,
        "qwen3:8b"
    )

    memories = memory_database.get_memories()

    assert len(saved) == 1
    assert len(memories) == 1

    assert memories[0]["content"] == (
        "The user prefers step-by-step explanations "
        "with practical Python examples."
    )


def test_extractor_saves_genuinely_new_memory(postgres_test_db):

    memory_database.save_memory(
        "preference",
        "The user prefers step-by-step explanations."
    )

    client = create_sequential_fake_client([
        {
            "memories": [
                {
                    "category": "preference",
                    "content": "The user prefers concise summaries."
                }
            ]
        },
        {
            "action": "NEW",
            "memory_id": None,
            "content": "The user prefers concise summaries."
        }
    ])

    saved = memory_extractor.extract_and_save_memories(
        "I also prefer concise summaries.",
        client,
        "qwen3:8b"
    )

    memories = memory_database.get_memories()

    assert len(saved) == 1
    assert len(memories) == 2
