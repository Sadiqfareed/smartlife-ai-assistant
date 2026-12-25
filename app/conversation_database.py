
from datetime import datetime, timezone
from uuid import UUID

from sqlalchemy import select

from app.db_connection import SessionLocal
from app.models import Conversation, Message


VALID_ROLES = ["user", "assistant"]


def _parse_conversation_id(conversation_id):
    """Validate and convert a conversation ID to UUID."""

    try:
        return UUID(str(conversation_id))
    except (ValueError, TypeError, AttributeError):
        return None


def create_conversation(title="New conversation"):

    session = SessionLocal()

    try:
        conversation = Conversation(
            title=title.strip() or "New conversation",
            created_at=datetime.now(timezone.utc),
            updated_at=datetime.now(timezone.utc)
        )

        session.add(conversation)
        session.commit()
        session.refresh(conversation)

        return {
            "id": str(conversation.id),
            "title": conversation.title,
            "created_at": conversation.created_at.isoformat(),
            "updated_at": conversation.updated_at.isoformat()
        }

    except Exception:
        session.rollback()
        raise

    finally:
        session.close()


def rename_conversation(conversation_id, new_title):
    """Rename an existing conversation."""

    parsed_id = _parse_conversation_id(conversation_id)

    if parsed_id is None:
        return {"error": "Invalid conversation ID"}

    if not isinstance(new_title, str):
        return {"error": "Conversation title must be text"}

    new_title = new_title.strip()

    if not new_title:
        return {"error": "Conversation title cannot be empty"}

    session = SessionLocal()

    try:
        conversation = session.get(Conversation, parsed_id)

        if conversation is None:
            return {"error": "Conversation not found"}

        conversation.title = new_title
        conversation.updated_at = datetime.now(timezone.utc)

        session.commit()
        session.refresh(conversation)

        return {
            "id": str(conversation.id),
            "title": conversation.title,
            "created_at": conversation.created_at.isoformat(),
            "updated_at": conversation.updated_at.isoformat()
        }

    except Exception:
        session.rollback()
        raise

    finally:
        session.close()



def delete_conversation(conversation_id):
    """Delete a conversation and all its associated messages."""

    parsed_id = _parse_conversation_id(conversation_id)

    if parsed_id is None:
        return {"error": "Invalid conversation ID"}

    session = SessionLocal()

    try:
        conversation = session.get(Conversation, parsed_id)

        if conversation is None:
            return {"error": "Conversation not found"}

        session.delete(conversation)
        session.commit()

        return {
            "success": True,
            "id": str(parsed_id),
            "message": "Conversation deleted successfully"
        }

    except Exception:
        session.rollback()
        raise

    finally:
        session.close()



def save_message(conversation_id, role, content):
    """Save a user or assistant message."""

    parsed_id = _parse_conversation_id(conversation_id)

    if parsed_id is None:
        return {"error": "Invalid conversation ID"}

    if role not in VALID_ROLES:
        return {"error": "Invalid message role"}

    if not isinstance(content, str):
        return {"error": "Message content must be text"}

    session = SessionLocal()

    try:
        conversation = session.get(Conversation, parsed_id)

        if conversation is None:
            return {"error": "Conversation not found"}

        message = Message(
            conversation_id=parsed_id,
            role=role,
            content=content,
            created_at=datetime.now(timezone.utc)
        )

        conversation.updated_at = datetime.now(timezone.utc)

        session.add(message)
        session.commit()
        session.refresh(message)

        return {
            "id": str(message.id),
            "conversation_id": str(message.conversation_id),
            "role": message.role,
            "content": message.content,
            "created_at": message.created_at.isoformat()
        }

    except Exception:
        session.rollback()
        raise

    finally:
        session.close()


def get_conversation_history(conversation_id):
    """Retrieve messages from a conversation in chronological order."""

    parsed_id = _parse_conversation_id(conversation_id)

    if parsed_id is None:
        return {"error": "Invalid conversation ID"}

    session = SessionLocal()

    try:
        conversation = session.get(Conversation, parsed_id)

        if conversation is None:
            return {"error": "Conversation not found"}

        statement = (
            select(Message)
            .where(Message.conversation_id == parsed_id)
            .order_by(Message.created_at.asc())
        )

        messages = session.execute(statement).scalars().all()

        return [
            {
                "role": message.role,
                "content": message.content
            }
            for message in messages
        ]

    finally:
        session.close()


def list_conversations():
    """Retrieve all conversations, newest activity first."""

    session = SessionLocal()

    try:
        statement = select(Conversation).order_by(
            Conversation.updated_at.desc()
        )

        conversations = session.execute(
            statement
        ).scalars().all()

        return [
            {
                "id": str(conversation.id),
                "title": conversation.title,
                "created_at": conversation.created_at.isoformat(),
                "updated_at": conversation.updated_at.isoformat()
            }
            for conversation in conversations
        ]

    finally:
        session.close()
