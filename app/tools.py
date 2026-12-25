
from datetime import date, datetime

from app import orm_database as db


VALID_STATUSES = [
    "pending",
    "in_progress",
    "completed"
]

VALID_PRIORITIES = [
    "low",
    "medium",
    "high"
]


def serialize_task(task):
    """Convert a SQLAlchemy Task object into a JSON-compatible dictionary."""

    if isinstance(task, dict):
        return task

    return {
        "id": str(task.id),
        "title": task.title,
        "description": task.description,
        "due_date": (
            task.due_date.isoformat()
            if task.due_date else None
        ),
        "priority": task.priority,
        "status": task.status,
        "created_at": task.created_at.isoformat()
    }


def serialize_result(result):
    """Convert database results into JSON-compatible values."""

    if isinstance(result, list):
        return [serialize_task(task) for task in result]

    if isinstance(result, dict):
        return result

    if hasattr(result, "id"):
        return serialize_task(result)

    return result


def create_task(
    title,
    description="",
    due_date=None,
    priority="medium"
):
    if not isinstance(title, str) or not title.strip():
        return {"error": "Task title cannot be empty."}

    if due_date:
        try:
            date.fromisoformat(due_date)
        except ValueError:
            return {
                "error": "Due date must use YYYY-MM-DD format."
            }

    if priority not in VALID_PRIORITIES:
        return {"error": "Invalid priority."}

    result = db.create_task(
        title=title,
        description=description,
        due_date=due_date,
        priority=priority
    )

    return serialize_result(result)


def list_tasks(status=None):

    if status is not None and status not in VALID_STATUSES:
        return {
            "error": "Invalid status. Choose pending, in_progress, or completed."
        }

    result = db.list_tasks(status=status)

    return serialize_result(result)


def update_task(task_id, status=None, title=None):

    if status is not None and status not in VALID_STATUSES:
        return {"error": "Invalid status."}

    if title is not None:
        if not isinstance(title, str) or not title.strip():
            return {"error": "Task title cannot be empty."}

    result = db.update_task(
        task_id=task_id,
        status=status,
        title=title
    )

    return serialize_result(result)


def delete_task(task_id):

    result = db.delete_task(task_id)

    return serialize_result(result)


# Tool definitions supplied to Ollama.

TOOLS = [

    {
        "type": "function",
        "function": {
            "name": "create_task",
            "description": "Create a new personal task.",
            "parameters": {
                "type": "object",
                "properties": {
                    "title": {
                        "type": "string",
                        "description": "Task title."
                    },
                    "description": {
                        "type": "string",
                        "description": "Task description."
                    },
                    "due_date": {
                        "type": "string",
                        "description": "Due date in YYYY-MM-DD format."
                    },
                    "priority": {
                        "type": "string",
                        "enum": ["low", "medium", "high"],
                        "description": "Importance of the task."
                    }
                },
                "required": ["title"],
                "additionalProperties": False
            }
        }
    },

    {
        "type": "function",
        "function": {
            "name": "list_tasks",
            "description": "List all tasks, optionally filtered by status.",
            "parameters": {
                "type": "object",
                "properties": {
                    "status": {
                        "type": "string",
                        "enum": [
                            "pending",
                            "in_progress",
                            "completed"
                        ],
                        "description": "Optional status filter."
                    }
                },
                "required": [],
                "additionalProperties": False
            }
        }
    },

    {
        "type": "function",
        "function": {
            "name": "update_task",
            "description": "Update an existing task's title or status.",
            "parameters": {
                "type": "object",
                "properties": {
                    "task_id": {
                        "type": "string",
                        "description": "UUID of the task."
                    },
                    "status": {
                        "type": "string",
                        "enum": [
                            "pending",
                            "in_progress",
                            "completed"
                        ]
                    },
                    "title": {
                        "type": "string"
                    }
                },
                "required": ["task_id"],
                "additionalProperties": False
            }
        }
    },

    {
        "type": "function",
        "function": {
            "name": "delete_task",
            "description": "Delete an existing task using its UUID.",
            "parameters": {
                "type": "object",
                "properties": {
                    "task_id": {
                        "type": "string",
                        "description": "UUID of the task to delete."
                    }
                },
                "required": ["task_id"],
                "additionalProperties": False
            }
        }
    }

]


# Map model-selected tool names to Python functions.

AVAILABLE_FUNCTIONS = {
    "create_task": create_task,
    "list_tasks": list_tasks,
    "update_task": update_task,
    "delete_task": delete_task
}


def execute_tool(tool_name, arguments):

    function = AVAILABLE_FUNCTIONS.get(tool_name)

    if function is None:
        return {"error": "Unknown tool."}

    try:
        result = function(**arguments)
        return serialize_result(result)

    except Exception as error:
        return {
            "error": str(error)
        }
