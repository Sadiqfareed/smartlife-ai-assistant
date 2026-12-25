
def test_create_task_api(client):
    response = client.post(
        "/tasks",
        json={
            "title": "Learn API",
            "description": "Test FastAPI automatically",
            "priority": "high"
        }
    )

    assert response.status_code == 201
    data = response.json()
    task = data["task"]

    assert task["title"] == "Learn API"
    assert task["priority"] == "high"
    assert task["status"] == "pending"


def test_get_tasks_api(client):
    client.post("/tasks", json={"title": "Learn Python", "priority": "high"})
    client.post("/tasks", json={"title": "Learn FastAPI", "priority": "medium"})

    response = client.get("/tasks")

    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 2
    assert len(data["tasks"]) == 2


def test_filter_tasks_by_status_api(client):
    client.post("/tasks", json={"title": "Pending task"})

    create_response = client.post(
        "/tasks",
        json={"title": "Completed task"}
    )
    task_id = create_response.json()["task"]["id"]

    client.patch(
        f"/tasks/{task_id}",
        json={"status": "completed"}
    )

    response = client.get("/tasks?status=completed")

    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 1
    assert data["tasks"][0]["status"] == "completed"


def test_update_task_api(client):
    create_response = client.post(
        "/tasks",
        json={"title": "Learn Python"}
    )

    task_id = create_response.json()["task"]["id"]

    response = client.patch(
        f"/tasks/{task_id}",
        json={
            "title": "Learn Python and FastAPI",
            "status": "in_progress"
        }
    )

    assert response.status_code == 200
    updated_task = response.json()["task"]

    assert updated_task["title"] == "Learn Python and FastAPI"
    assert updated_task["status"] == "in_progress"


def test_delete_task_api(client):
    create_response = client.post(
        "/tasks",
        json={"title": "Temporary task"}
    )

    task_id = create_response.json()["task"]["id"]

    response = client.delete(f"/tasks/{task_id}")

    assert response.status_code == 200

    get_response = client.get(f"/tasks/{task_id}")
    assert get_response.status_code == 404


def test_invalid_task_priority_api(client):
    response = client.post(
        "/tasks",
        json={
            "title": "Test task",
            "priority": "urgent"
        }
    )

    assert response.status_code == 422


def test_get_missing_task_api(client):
    response = client.get(
        "/tasks/00000000-0000-0000-0000-000000000000"
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Task not found"


def test_invalid_task_status_api(client):
    response = client.get("/tasks?status=unknown")

    assert response.status_code == 400
    assert "Invalid task status" in response.json()["detail"]


def test_home_api(client):
    response = client.get("/")

    assert response.status_code == 200
    data = response.json()

    assert data["application"] == "SmartLife AI Assistant"
    assert data["message"] == "Welcome to SmartLife API!"
    assert data["status"] == "running"


def test_health_api(client):
    response = client.get("/health")

    assert response.status_code == 200
    data = response.json()

    assert data["status"] == "healthy"
    assert data["application"] == "SmartLife AI Assistant"


def test_create_task_database_error_api(client, monkeypatch):
    def mock_create_task(**kwargs):
        raise Exception("Database connection failed")

    from app import orm_database

    monkeypatch.setattr(
        orm_database,
        "create_task",
        mock_create_task
    )

    response = client.post(
        "/tasks",
        json={"title": "Test database failure"}
    )

    assert response.status_code == 500
    assert response.json()["detail"] == "Internal server error"


def test_update_missing_task_api(client):
    response = client.patch(
        "/tasks/00000000-0000-0000-0000-000000000000",
        json={"status": "completed"}
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Task not found"


def test_delete_missing_task_api(client):
    response = client.delete(
        "/tasks/00000000-0000-0000-0000-000000000000"
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Task not found"


def test_get_task_by_id_api(client):
    create_response = client.post(
        "/tasks",
        json={
            "title": "Learn SQLAlchemy",
            "priority": "high"
        }
    )

    task_id = create_response.json()["task"]["id"]

    response = client.get(f"/tasks/{task_id}")

    assert response.status_code == 200
    task = response.json()

    assert task["id"] == task_id
    assert task["title"] == "Learn SQLAlchemy"
    assert task["priority"] == "high"
