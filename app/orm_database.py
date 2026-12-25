
from datetime import date, datetime, timezone
from uuid import UUID

from sqlalchemy import case, select

from app.db_connection import SessionLocal
from app.models import Task


VALID_STATUSES = ["pending", "in_progress", "completed"]
VALID_PRIORITIES = ["low", "medium", "high"]


def _parse_task_id(task_id):
    """Convert a task ID into a UUID safely."""

    try:
        return UUID(str(task_id))
    except (ValueError, TypeError, AttributeError):
        return None


def create_task(
    title,
    description="",
    due_date=None,
    priority="medium"
):
    if not isinstance(title, str) or not title.strip():
        raise ValueError("Task title cannot be empty")

    if priority not in VALID_PRIORITIES:
        raise ValueError("Invalid priority")

    if due_date is None:
        parsed_due_date = None

    elif isinstance(due_date, datetime):
        parsed_due_date = due_date.date()

    elif isinstance(due_date, date):
        parsed_due_date = due_date

    elif isinstance(due_date, str):
        try:
            parsed_due_date = date.fromisoformat(due_date)
        except ValueError:
            raise ValueError("Invalid due date. Use YYYY-MM-DD")

    else:
        raise ValueError("Invalid due date")

    session = SessionLocal()

    try:
        task = Task(
            title=title.strip(),
            description=description,
            due_date=parsed_due_date,
            priority=priority,
            status="pending",
            created_at=datetime.now(timezone.utc)
        )

        session.add(task)
        session.commit()
        session.refresh(task)

        return task

    except Exception:
        session.rollback()
        raise

    finally:
        session.close()


def list_tasks(status=None):

    if status is not None and status not in VALID_STATUSES:
        raise ValueError("Invalid status")

    session = SessionLocal()

    try:
        statement = select(Task)

        if status is not None:
            statement = statement.where(Task.status == status)

        status_order = case(
            (Task.status == "pending", 0),
            (Task.status == "in_progress", 1),
            (Task.status == "completed", 2),
            else_=3
        )

        priority_order = case(
            (Task.priority == "high", 0),
            (Task.priority == "medium", 1),
            (Task.priority == "low", 2),
            else_=3
        )

        statement = statement.order_by(
            status_order,
            priority_order,
            Task.due_date.asc().nulls_last()
        )

        result = session.execute(statement)

        return result.scalars().all()

    finally:
        session.close()



def get_task(task_id):

    parsed_id = _parse_task_id(task_id)

    if parsed_id is None:
        return {"error": "Invalid task ID"}

    session = SessionLocal()

    try:
        task = session.get(Task, parsed_id)

        if task is None:
            return {"error": "Task not found"}

        return task

    finally:
        session.close()


def update_task(task_id, status=None, title=None):

    parsed_id = _parse_task_id(task_id)

    if parsed_id is None:
        return {"error": "Invalid task ID"}

    if status is not None and status not in VALID_STATUSES:
        raise ValueError("Invalid status")

    if title is not None:
        if not isinstance(title, str) or not title.strip():
            raise ValueError("Task title cannot be empty")

    session = SessionLocal()

    try:
        task = session.get(Task, parsed_id)

        if task is None:
            return {"error": "Task not found"}

        if status is not None:
            task.status = status

        if title is not None:
            task.title = title.strip()

        session.commit()
        session.refresh(task)

        return task

    except Exception:
        session.rollback()
        raise

    finally:
        session.close()


def delete_task(task_id):

    parsed_id = _parse_task_id(task_id)

    if parsed_id is None:
        return {"error": "Invalid task ID"}

    session = SessionLocal()

    try:
        task = session.get(Task, parsed_id)

        if task is None:
            return {"error": "Task not found"}

        session.delete(task)
        session.commit()

        return {
            "success": True,
            "message": "Task deleted"
        }

    except Exception:
        session.rollback()
        raise

    finally:
        session.close()
