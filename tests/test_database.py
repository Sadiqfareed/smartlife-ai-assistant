
import app.database as db
import json


def test_create_task(tmp_path, monkeypatch):

    # Use a separate temporary database.
    test_file = tmp_path / "test_tasks.json"

    monkeypatch.setattr(db, "TASK_FILE", test_file)

    # Create a task.
    task = db.create_task(
        title="Learn pytest",
        description="Write my first automated test",
        due_date="2026-12-01",
        priority="high"
    )

    # Check the task properties.
    assert task["title"] == "Learn pytest"
    assert task["description"] == "Write my first automated test"
    assert task["due_date"] == "2026-12-01"
    assert task["priority"] == "high"
    assert task["status"] == "pending"

    # Confirm the task was saved.
    saved_tasks = db.load_tasks()

    assert len(saved_tasks) == 1
    assert saved_tasks[0]["id"] == task["id"]


def test_filter_tasks_by_status(tmp_path, monkeypatch):

    # Use a separate temporary database.
    test_file = tmp_path / "test_tasks.json"
    monkeypatch.setattr(db, "TASK_FILE", test_file)

    # Create three tasks.
    task1 = db.create_task(
        title="Learn Python",
        priority="high"
    )

    task2 = db.create_task(
        title="Read research paper",
        priority="medium"
    )

    task3 = db.create_task(
        title="Study Swedish",
        priority="low"
    )

    # Change task statuses.
    db.update_task(task2["id"], status="completed")
    db.update_task(task3["id"], status="in_progress")

    # Filter pending tasks.
    pending = db.list_tasks(status="pending")

    assert len(pending) == 1
    assert pending[0]["title"] == "Learn Python"

    # Filter completed tasks.
    completed = db.list_tasks(status="completed")

    assert len(completed) == 1
    assert completed[0]["title"] == "Read research paper"

    # Filter in-progress tasks.
    in_progress = db.list_tasks(status="in_progress")

    assert len(in_progress) == 1
    assert in_progress[0]["title"] == "Study Swedish"



def test_task_priority_sorting(tmp_path, monkeypatch):

    # Create an isolated test database.
    test_file = tmp_path / "test_tasks.json"
    monkeypatch.setattr(db, "TASK_FILE", test_file)

    # Create tasks in a deliberately mixed order.
    low_task = db.create_task(
        title="Organize desktop",
        priority="low"
    )

    high_task = db.create_task(
        title="Finish research paper",
        priority="high"
    )

    medium_task = db.create_task(
        title="Study Python",
        priority="medium"
    )

    completed_task = db.create_task(
        title="Old assignment",
        priority="high"
    )

    # Mark one task as completed.
    db.update_task(
        completed_task["id"],
        status="completed"
    )

    # Retrieve sorted tasks.
    tasks = db.list_tasks()

    # Check the expected order.
    assert tasks[0]["title"] == "Finish research paper"
    assert tasks[1]["title"] == "Study Python"
    assert tasks[2]["title"] == "Organize desktop"
    assert tasks[3]["title"] == "Old assignment"

    # Check that completed tasks appear last.
    assert tasks[-1]["status"] == "completed"


def test_update_task(tmp_path, monkeypatch):

    test_file = tmp_path / "test_tasks.json"
    monkeypatch.setattr(db, "TASK_FILE", test_file)

    # Create a task.
    task = db.create_task(
        title="Learn Python",
        priority="medium"
    )

    # Update its status and title.
    updated = db.update_task(
        task["id"],
        status="completed",
        title="Master Python"
    )

    assert updated["title"] == "Master Python"
    assert updated["status"] == "completed"

    # Verify that changes were saved.
    saved_tasks = db.load_tasks()

    assert saved_tasks[0]["title"] == "Master Python"
    assert saved_tasks[0]["status"] == "completed"


def test_delete_task(tmp_path, monkeypatch):

    test_file = tmp_path / "test_tasks.json"
    monkeypatch.setattr(db, "TASK_FILE", test_file)

    # Create a task.
    task = db.create_task(
        title="Delete this task"
    )

    # Delete the task.
    result = db.delete_task(task["id"])

    assert result["success"] is True

    # Verify that the task no longer exists.
    saved_tasks = db.load_tasks()

    assert len(saved_tasks) == 0


import pytest


def test_invalid_task_status(tmp_path, monkeypatch):

    test_file = tmp_path / "test_tasks.json"
    monkeypatch.setattr(db, "TASK_FILE", test_file)

    task = db.create_task(
        title="Learn Python"
    )

    with pytest.raises(ValueError):
        db.update_task(
            task["id"],
            status="unknown"
        )


def test_update_missing_task(tmp_path, monkeypatch):

    test_file = tmp_path / "test_tasks.json"
    monkeypatch.setattr(db, "TASK_FILE", test_file)

    result = db.update_task(
        "non-existing-id",
        status="completed"
    )

    assert result == {"error": "Task not found"}


def test_delete_missing_task(tmp_path, monkeypatch):

    test_file = tmp_path / "test_tasks.json"
    monkeypatch.setattr(db, "TASK_FILE", test_file)

    result = db.delete_task("non-existing-id")

    assert result == {"error": "Task not found"}


def test_legacy_task_gets_default_priority(tmp_path, monkeypatch):

    # Create an isolated test database.
    test_file = tmp_path / "test_tasks.json"
    monkeypatch.setattr(db, "TASK_FILE", test_file)

    # Simulate an old task without a priority field.
    legacy_task = {
        "id": "legacy-task-001",
        "title": "Old Python task",
        "description": "A task created before priorities",
        "due_date": None,
        "status": "pending",
        "created_at": "2026-11-28T10:00:00+00:00"
    }

    test_file.write_text(
        json.dumps([legacy_task]),
        encoding="utf-8"
    )

    # Load tasks and trigger migration.
    tasks = db.list_tasks()

    # Check that the default priority was assigned.
    assert tasks[0]["priority"] == "medium"

    # Check that the migration was saved to disk.
    saved_tasks = json.loads(
        test_file.read_text(encoding="utf-8")
    )

    assert saved_tasks[0]["priority"] == "medium"
