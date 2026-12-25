
def test_create_task_postgres(client):

    response = client.post(
        "/tasks",
        json={
            "title": "Automated PostgreSQL Test",
            "description": "Testing FastAPI with pytest",
            "due_date": "2026-12-20",
            "priority": "high"
        }
    )

    # Verify HTTP response
    assert response.status_code == 201

    data = response.json()

    # Verify task information
    assert data["message"] == "Task created successfully"

    task = data["task"]

    assert task["title"] == "Automated PostgreSQL Test"
    assert task["description"] == "Testing FastAPI with pytest"
    assert task["due_date"] == "2026-12-20"
    assert task["priority"] == "high"
    assert task["status"] == "pending"

    # Verify that PostgreSQL generated a task ID
    assert task["id"] is not None

    print("\nPostgreSQL task creation test passed!")
    print("Created task ID:", task["id"])


def test_list_tasks_postgres(client):

    # Create a task first
    create_response = client.post(
        "/tasks",
        json={
            "title": "Test PostgreSQL Read",
            "description": "Testing task retrieval",
            "priority": "medium"
        }
    )

    assert create_response.status_code == 201

    # Retrieve all tasks
    response = client.get("/tasks")

    assert response.status_code == 200

    data = response.json()

    assert data["total"] >= 1

    # Find our newly created task
    task_titles = [
        task["title"]
        for task in data["tasks"]
    ]

    assert "Test PostgreSQL Read" in task_titles

    print("\nPostgreSQL task retrieval test passed!")


def test_update_task_postgres(client):

    # Create a task
    create_response = client.post(
        "/tasks",
        json={
            "title": "Test PostgreSQL Update",
            "description": "Testing task updates",
            "priority": "medium"
        }
    )

    assert create_response.status_code == 201

    task_id = create_response.json()["task"]["id"]

    # Update the task status
    update_response = client.patch(
        f"/tasks/{task_id}",
        json={
            "status": "in_progress"
        }
    )

    assert update_response.status_code == 200

    updated_task = update_response.json()["task"]

    assert updated_task["id"] == task_id
    assert updated_task["status"] == "in_progress"

    print("\nPostgreSQL task update test passed!")


def test_delete_task_postgres(client):

    # Create a task
    create_response = client.post(
        "/tasks",
        json={
            "title": "Test PostgreSQL Delete",
            "description": "Testing task deletion",
            "priority": "low"
        }
    )

    assert create_response.status_code == 201

    task_id = create_response.json()["task"]["id"]

    # Delete the task
    delete_response = client.delete(
        f"/tasks/{task_id}"
    )

    assert delete_response.status_code == 200

    result = delete_response.json()

    assert result["message"] == "Task deleted successfully"
    assert result["task_id"] == task_id

    # Verify that the task no longer exists
    get_response = client.get(
        f"/tasks/{task_id}"
    )

    assert get_response.status_code == 404

    print("\nPostgreSQL task deletion test passed!")


def test_invalid_task_status(client):

    response = client.get(
        "/tasks?status=invalid_status"
    )

    assert response.status_code == 400

    print("\nInvalid status test passed!")


def test_invalid_task_uuid(client):

    response = client.get(
        "/tasks/not-a-valid-uuid"
    )

    assert response.status_code == 400

    print("\nInvalid UUID test passed!")


def test_missing_task(client):
    missing_id = "00000000-0000-0000-0000-000000000000"

    response = client.get(f"/tasks/{missing_id}")

    assert response.status_code == 404

    print("\nMissing task test passed!")



def test_create_task_with_whitespace_title(client):
    response = client.post(
        "/tasks",
        json={
            "title": "   ",
            "description": "This should not be created",
            "priority": "medium"
        }
    )

    assert response.status_code == 400
    assert "title" in response.json()["detail"].lower()

    print("\nWhitespace title validation test passed!")


def test_create_task_with_invalid_priority(client):
    response = client.post(
        "/tasks",
        json={
            "title": "Test invalid priority",
            "description": "This should not be created",
            "priority": "urgent"
        }
    )

    assert response.status_code == 422

    print("\nInvalid priority validation test passed!")



def test_create_task_with_invalid_due_date(client):
    response = client.post(
        "/tasks",
        json={
            "title": "Test invalid date",
            "description": "This should not be created",
            "due_date": "2026-99-99",
            "priority": "medium"
        }
    )

    assert response.status_code == 400

    print("\nInvalid due date validation test passed!")


def test_update_task_with_whitespace_title(client):
    # First, create a valid task
    create_response = client.post(
        "/tasks",
        json={"title": "Original task"}
    )

    print("\nCreate response status:", create_response.status_code)
    print("Create response body:", create_response.json())
    assert create_response.status_code == 201, (
    f"Task creation failed: {create_response.text}" 
    )
    
    task_id = create_response.json()["task"]["id"]

    # Attempt to update it with whitespace only
    update_response = client.patch(
        f"/tasks/{task_id}",
        json={"title": "   "}
    )

    assert update_response.status_code == 400
    assert "title" in update_response.json()["detail"].lower()

    print("\nWhitespace title update test passed!")