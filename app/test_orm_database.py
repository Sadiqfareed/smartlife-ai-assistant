
from app.orm_database import (
    create_task,
    list_tasks,
    update_task,
    delete_task
)
from app.orm_database import update_task, delete_task, create_task


def test_create_task():

    task = create_task(
        title="Build SmartLife AI Assistant",
        description="Test PostgreSQL CRUD operations",
        due_date="2026-12-10",
        priority="high"
    )

    print("\nTask created successfully!")
    print("ID:", task.id)
    print("Title:", task.title)
    print("Description:", task.description)
    print("Due date:", task.due_date)
    print("Priority:", task.priority)
    print("Status:", task.status)


def test_list_tasks():

    tasks = list_tasks()

    print("\nTasks retrieved from PostgreSQL:")
    print("Total tasks:", len(tasks))

    for task in tasks:
        print("\n--------------------")
        print("ID:", task.id)
        print("Title:", task.title)
        print("Priority:", task.priority)
        print("Status:", task.status)


if __name__ == "__main__":
    test_list_tasks()

def test_filter_tasks():

    tasks = list_tasks(status="pending")

    print("\nPending tasks:")
    print("Total pending tasks:", len(tasks))

    for task in tasks:
        print(task.title)

if __name__ == "__main__":
    test_filter_tasks()



from app.orm_database import create_task, list_tasks, update_task


def test_update_task():

    task_id = "e96ade33-ffb6-4bb6-b0c6-e060b626281b"

    updated_task = update_task(
        task_id=task_id,
        status="in_progress"
    )

    print("\nTask updated successfully!")
    print("ID:", updated_task.id)
    print("Title:", updated_task.title)
    print("New status:", updated_task.status)



if __name__ == "__main__":
    test_update_task()

def test_verify_update():

    tasks = list_tasks()

    print("\nCurrent task statuses:")

    for task in tasks:
        print(task.title, "->", task.status)


if __name__ == "__main__":
    test_verify_update()


def test_delete_task():

    # Create a temporary task
    task = create_task(
        title="Temporary task for deletion",
        description="Testing DELETE operation",
        priority="low"
    )

    task_id = str(task.id)

    print("\nTemporary task created:", task_id)

    # Delete the temporary task
    result = delete_task(task_id)

    print("Delete result:", result)

    # Verify that the task no longer exists
    remaining_tasks = list_tasks()

    task_exists = any(
        str(item.id) == task_id
        for item in remaining_tasks
    )

    print("Task still exists:", task_exists)


if __name__ == "__main__":
    test_delete_task()

def test_error_handling():

    print("\n--- Testing invalid UUID ---")

    result = update_task(
        task_id="invalid-uuid",
        status="completed"
    )

    print("Invalid UUID:", result)

    print("\n--- Testing missing task ---")

    result = delete_task(
        task_id="00000000-0000-0000-0000-000000000000"
    )

    print("Missing task:", result)

    print("\n--- Testing invalid priority ---")

    try:
        create_task(
            title="Invalid priority test",
            priority="urgent"
        )
    except ValueError as error:
        print("Invalid priority:", error)

    print("\n--- Testing empty title ---")

    try:
        create_task(
            title="   "
        )
    except ValueError as error:
        print("Empty title:", error)


if __name__ == "__main__":
    test_error_handling()