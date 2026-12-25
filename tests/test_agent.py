
from types import SimpleNamespace

from app import agent
import pytest

@pytest.fixture(autouse=True)
def mock_saved_memories(monkeypatch):
    monkeypatch.setattr(
        agent,
        "get_memories",
        lambda: []
    )


def test_agent_receives_previous_conversation(monkeypatch):
    previous_history = [
        {
            "role": "user",
            "content": "My preferred language is Python."
        },
        {
            "role": "assistant",
            "content": "I'll keep that in mind."
        }
    ]

    captured_messages = []

    response = SimpleNamespace(
        message=SimpleNamespace(
            content="Your preferred language is Python.",
            tool_calls=[]
        )
    )

    def fake_chat(**kwargs):
        captured_messages.extend(kwargs["messages"])
        return response

    monkeypatch.setattr(agent.client, "chat", fake_chat)

    answer, updated_history = agent.ask_agent(
        "What is my preferred language?",
        previous_history
    )

    assert answer == "Your preferred language is Python."

    assert captured_messages[1:3] == previous_history

    assert captured_messages[-1] == {
        "role": "user",
        "content": "What is my preferred language?"
    }

    assert updated_history == previous_history + [
        {
            "role": "user",
            "content": "What is my preferred language?"
        },
        {
            "role": "assistant",
            "content": "Your preferred language is Python."
        }
    ]


def test_agent_does_not_return_internal_tool_messages(monkeypatch):
    tool_call = SimpleNamespace(
        function=SimpleNamespace(
            name="list_tasks",
            arguments={"status": "pending"}
        )
    )

    tool_response = SimpleNamespace(
        message=SimpleNamespace(
            content="",
            tool_calls=[tool_call]
        )
    )

    final_response = SimpleNamespace(
        message=SimpleNamespace(
            content="You have one pending task.",
            tool_calls=[]
        )
    )

    responses = iter([tool_response, final_response])
    captured_calls = []

    def fake_chat(**kwargs):
        captured_calls.append(list(kwargs["messages"]))
        return next(responses)

    def fake_execute_tool(tool_name, arguments):
        assert tool_name == "list_tasks"
        assert arguments == {"status": "pending"}

        return [{"title": "Learn Python"}]

    monkeypatch.setattr(agent.client, "chat", fake_chat)
    monkeypatch.setattr(agent, "execute_tool", fake_execute_tool)

    answer, updated_history = agent.ask_agent(
        "Show my pending tasks."
    )

    assert answer == "You have one pending task."

    # The model receives the internal tool result.
    assert captured_calls[1][-1]["role"] == "tool"

    # The returned history contains only visible messages.
    assert all(
        message["role"] in ["user", "assistant"]
        for message in updated_history
    )

    assert updated_history == [
        {
            "role": "user",
            "content": "Show my pending tasks."
        },
        {
            "role": "assistant",
            "content": "You have one pending task."
        }
    ]


def test_agent_limits_conversation_history(monkeypatch):
    previous_history = []

    for number in range(25):
        previous_history.append({
            "role": "user",
            "content": f"Message {number}"
        })

    captured_messages = []

    response = SimpleNamespace(
        message=SimpleNamespace(
            content="History test completed.",
            tool_calls=[]
        )
    )

    def fake_chat(**kwargs):
        captured_messages.extend(kwargs["messages"])
        return response

    monkeypatch.setattr(agent.client, "chat", fake_chat)

    answer, updated_history = agent.ask_agent(
        "Continue our conversation.",
        previous_history
    )

    assert answer == "History test completed."

    # The system message is followed by the latest 20
    # previous messages and the current user message.
    assert len(captured_messages) == 22

    assert captured_messages[1]["content"] == "Message 5"
    assert captured_messages[20]["content"] == "Message 24"

    # Returned history is limited to 20 messages.
    assert len(updated_history) == agent.MAX_HISTORY_MESSAGES

    assert updated_history[-2]["content"] == "Continue our conversation."



def test_generate_conversation_title(monkeypatch):
    response = SimpleNamespace(
        message=SimpleNamespace(
            content="Learning Python Programming"
        )
    )

    def fake_chat(**kwargs):
        return response

    monkeypatch.setattr(agent.client, "chat", fake_chat)

    title = agent.generate_conversation_title(
        "I want to learn Python."
    )

    assert title == "Learning Python Programming"


def test_generate_title_uses_fallback_for_empty_response(monkeypatch):
    response = SimpleNamespace(
        message=SimpleNamespace(content="   ")
    )

    def fake_chat(**kwargs):
        return response

    monkeypatch.setattr(agent.client, "chat", fake_chat)

    title = agent.generate_conversation_title(
        "Help me learn Python"
    )

    assert title == "Help me learn Python"


def test_generate_title_uses_fallback_on_error(monkeypatch):
    def fake_chat(**kwargs):
        raise RuntimeError("Ollama unavailable")

    monkeypatch.setattr(agent.client, "chat", fake_chat)

    title = agent.generate_conversation_title(
        "Help me learn Python"
    )

    assert title == "Help me learn Python"


def test_generate_title_limits_fallback_length(monkeypatch):
    def fake_chat(**kwargs):
        raise RuntimeError("Ollama unavailable")

    monkeypatch.setattr(agent.client, "chat", fake_chat)

    long_message = "Python programming " * 20

    title = agent.generate_conversation_title(long_message)

    assert len(title) <= 60
    assert title.endswith("...")



def test_agent_includes_saved_memories_in_system_prompt(monkeypatch):

    saved_memories = [
        {
            "category": "preference",
            "content": "I prefer step-by-step explanations."
        },
        {
            "category": "project",
            "content": "I am developing SmartLife AI Assistant."
        }
    ]

    captured_messages = []

    response = SimpleNamespace(
        message=SimpleNamespace(
            content="I will explain step by step.",
            tool_calls=[]
        )
    )

    def fake_get_memories():
        return saved_memories

    def fake_chat(**kwargs):
        captured_messages.extend(kwargs["messages"])
        return response

    monkeypatch.setattr(
        agent,
        "get_memories",
        fake_get_memories
    )

    monkeypatch.setattr(
        agent.client,
        "chat",
        fake_chat
    )

    answer, history = agent.ask_agent(
        "How should you explain things to me?"
    )

    system_prompt = captured_messages[0]["content"]

    assert "I prefer step-by-step explanations." in system_prompt
    assert "I am developing SmartLife AI Assistant." in system_prompt

    assert answer == "I will explain step by step."


