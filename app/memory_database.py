
from datetime import datetime, timezone
from uuid import UUID

from sqlalchemy import select

from app.db_connection import SessionLocal
from app.models import UserMemory


def _parse_memory_id(memory_id):
    """Validate and convert a memory ID into a UUID."""

    try:
        return UUID(str(memory_id))
    except (ValueError, TypeError, AttributeError):
        raise ValueError("Invalid memory ID")


def save_memory(category, content):
    """Save a new personal memory."""

    if not isinstance(category, str) or not category.strip():
        raise ValueError("Category cannot be empty")

    if not isinstance(content, str) or not content.strip():
        raise ValueError("Memory content cannot be empty")

    with SessionLocal() as session:
        memory = UserMemory(
            category=category.strip(),
            content=content.strip()
        )

        session.add(memory)
        session.commit()
        session.refresh(memory)

        return {
            "id": str(memory.id),
            "category": memory.category,
            "content": memory.content,
            "created_at": memory.created_at,
            "updated_at": memory.updated_at
        }


def get_memories(category=None):
    """Retrieve all memories, optionally filtered by category."""

    statement = select(UserMemory)

    if category is not None:
        if not isinstance(category, str) or not category.strip():
            raise ValueError("Invalid memory category")

        statement = statement.where(
            UserMemory.category == category.strip()
        )

    statement = statement.order_by(UserMemory.updated_at.desc())

    with SessionLocal() as session:
        memories = session.scalars(statement).all()

        return [
            {
                "id": str(memory.id),
                "category": memory.category,
                "content": memory.content,
                "created_at": memory.created_at,
                "updated_at": memory.updated_at
            }
            for memory in memories
        ]


def update_memory(memory_id, category=None, content=None):
    """Update an existing memory."""

    memory_id = _parse_memory_id(memory_id)

    if category is None and content is None:
        raise ValueError("Provide a category or content to update")

    if category is not None:
        if not isinstance(category, str) or not category.strip():
            raise ValueError("Category cannot be empty")

    if content is not None:
        if not isinstance(content, str) or not content.strip():
            raise ValueError("Memory content cannot be empty")

    with SessionLocal() as session:
        memory = session.get(UserMemory, memory_id)

        if memory is None:
            raise ValueError("Memory not found")

        if category is not None:
            memory.category = category.strip()

        if content is not None:
            memory.content = content.strip()

        memory.updated_at = datetime.now(timezone.utc)

        session.commit()
        session.refresh(memory)

        return {
            "id": str(memory.id),
            "category": memory.category,
            "content": memory.content,
            "created_at": memory.created_at,
            "updated_at": memory.updated_at
        }


def delete_memory(memory_id):
    """Delete an existing memory."""

    memory_id = _parse_memory_id(memory_id)

    with SessionLocal() as session:
        memory = session.get(UserMemory, memory_id)

        if memory is None:
            raise ValueError("Memory not found")

        session.delete(memory)
        session.commit()

        return {
            "success": True,
            "id": str(memory_id)
        }
