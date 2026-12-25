from app.tools import TOOLS, execute_tool


def test_all_tools_are_registered():
    tool_names = [
        tool["function"]["name"]
        for tool in TOOLS
    ]

    assert tool_names == [
        "create_task",
        "list_tasks",
        "update_task",
        "delete_task"
    ]


def test_create_task_tool(postgres_test_db):
    result = execute_tool(
        "create_task",
        {
            "title": "Test AI agent task",
            "description": "Created through the AI tool",
            "priority": "high"
        }
    )

    assert "error" not in result
    assert result["title"] == "Test AI agent task"
    assert result["priority"] == "high"
    assert result["status"] == "pending"
    assert result["id"]


def test_list_tasks_tool(postgres_test_db):
    execute_tool(
        "create_task",
        {"title": "Pending task"}
    )

    result = execute_tool(
        "list_tasks",
        {"status": "pending"}
    )

    assert isinstance(result, list)
    assert len(result) == 1
    assert result[0]["title"] == "Pending task"


def test_update_task_tool(postgres_test_db):
    created = execute_tool(
        "create_task",
        {"title": "Original title"}
    )

    result = execute_tool(
        "update_task",
        {
            "task_id": created["id"],
            "title": "Updated title",
            "status": "in_progress"
        }
    )

    assert result["title"] == "Updated title"
    assert result["status"] == "in_progress"


def test_delete_task_tool(postgres_test_db):
    created = execute_tool(
        "create_task",
        {"title": "Task to delete"}
    )

    result = execute_tool(
        "delete_task",
        {"task_id": created["id"]}
    )

    assert result["success"] is True

    remaining = execute_tool(
        "list_tasks",
        {}
    )

    assert remaining == []