
from datetime import date

from app.db_connection import SessionLocal
from app.models import Task


def create_test_task():

    # Open a database session
    session = SessionLocal()

    try:
        # Create a new Task object
        new_task = Task(
            title="Learn SQLAlchemy",
            description="Insert my first task into PostgreSQL",
            due_date=date(2026, 12, 5),
            priority="high",
            status="pending"
        )

        # Add task to the session
        session.add(new_task)

        # Save changes to PostgreSQL
        session.commit()

        # Refresh to retrieve generated database values
        session.refresh(new_task)

        print("Task created successfully!")
        print("ID:", new_task.id)
        print("Title:", new_task.title)
        print("Priority:", new_task.priority)
        print("Status:", new_task.status)

    except Exception:
        session.rollback()
        raise

    finally:
        session.close()


if __name__ == "__main__":
    create_test_task()
