
import json
from pathlib import Path
from uuid import uuid4
from datetime import datetime, timezone

PROJECT_DIR = Path(__file__).resolve().parent.parent

TASK_FILE = PROJECT_DIR / "data" / "tasks.json"


def initialize_database():

    TASK_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    if not TASK_FILE.exists():
        TASK_FILE.write_text(
            "[]",
            encoding="utf-8"
        )


def load_tasks():
    initialize_database()

    return json.loads(
        TASK_FILE.read_text(encoding="utf-8")
    )


def save_tasks(tasks):
    initialize_database()

    temp_file = TASK_FILE.with_suffix(".tmp")

    temp_file.write_text(
        json.dumps(tasks, indent=4),
        encoding="utf-8"
    )

    temp_file.replace(TASK_FILE)


def create_task(
    title,
    description="",
    due_date=None,
    priority="medium"
):

    tasks = load_tasks()

    task = {
    "id": str(uuid4()),
    "title": title,
    "description": description,
    "due_date": due_date,
    "priority": priority,
    "status": "pending",
    "created_at": datetime.now(
        timezone.utc
    ).isoformat()
    }

    tasks.append(task)
    save_tasks(tasks)

    return task




def list_tasks(status=None):

    tasks = load_tasks()

    # Give older tasks a default priority.
    changed = False

    for task in tasks:
        if "priority" not in task:
            task["priority"] = "medium"
            changed = True

    if changed:
        save_tasks(tasks)

    # Filter tasks by status, if requested.
    if status is not None:
        tasks = [
            task for task in tasks
            if task.get("status") == status
        ]

    # Define sorting order.
    priority_order = {
        "high": 0,
        "medium": 1,
        "low": 2
    }

    status_order = {
        "pending": 0,
        "in_progress": 1,
        "completed": 2
    }

    # Sort tasks.
    sorted_tasks = sorted(
        tasks,
        key=lambda task: (
            status_order.get(task.get("status"), 3),
            priority_order.get(
                task.get("priority", "medium"), 1
            ),
            task.get("due_date") or "9999-12-31"
        )
    )

    return sorted_tasks



def update_task(task_id, status=None, title=None):

    tasks = load_tasks()

    for task in tasks:

        if task["id"] == task_id:

            if status is not None:
                if status not in [
                    "pending",
                    "in_progress",
                    "completed"
                ]:
                    raise ValueError("Invalid status")

                task["status"] = status

            if title is not None:
                task["title"] = title

            save_tasks(tasks)

            return task

    return {"error": "Task not found"}


def delete_task(task_id):

    tasks = load_tasks()

    updated = [
        task for task in tasks
        if task["id"] != task_id
    ]

    if len(updated) == len(tasks):
        return {"error": "Task not found"}

    save_tasks(updated)

    return {
        "success": True,
        "message": "Task deleted"
    }


initialize_database()
