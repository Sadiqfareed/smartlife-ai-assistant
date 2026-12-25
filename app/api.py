
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Optional, Literal

from app import orm_database as db
from app import conversation_database as conversations
from app import memory_database as memories

from app.agent import (
    ask_agent,
    generate_conversation_title,
    client,
    MODEL
)

from app.memory_extractor import extract_and_save_memories


# --------------------------------------------------
# Create FastAPI application
# --------------------------------------------------

app = FastAPI(
    title="SmartLife AI Assistant API",
    description="Backend API for SmartLife AI Assistant",
    version="1.0.0"
)


# --------------------------------------------------
# CORS configuration
# --------------------------------------------------

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


# --------------------------------------------------
# Helper functions
# --------------------------------------------------

def serialize_task(task):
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


def handle_conversation_error(result):
    """Convert conversation database errors into HTTP errors."""

    if isinstance(result, dict) and "error" in result:
        error = result["error"]

        if error == "Invalid conversation ID":
            raise HTTPException(
                status_code=400,
                detail=error
            )

        if error == "Conversation not found":
            raise HTTPException(
                status_code=404,
                detail=error
            )

        raise HTTPException(
            status_code=400,
            detail=error
        )


# --------------------------------------------------
# Home and health endpoints
# --------------------------------------------------

@app.get("/")
def home():
    return {
        "application": "SmartLife AI Assistant",
        "message": "Welcome to SmartLife API!",
        "status": "running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "application": "SmartLife AI Assistant"
    }


# --------------------------------------------------
# Task request models
# --------------------------------------------------

class TaskCreate(BaseModel):
    title: str = Field(min_length=1)
    description: str = ""
    due_date: Optional[str] = None
    priority: Literal["low", "medium", "high"] = "medium"


class TaskUpdate(BaseModel):
    title: Optional[str] = None
    status: Optional[
        Literal["pending", "in_progress", "completed"]
    ] = None


# --------------------------------------------------
# Task endpoints
# --------------------------------------------------

@app.post("/tasks", status_code=201)
def create_task(task: TaskCreate):
    try:
        new_task = db.create_task(
            title=task.title,
            description=task.description,
            due_date=task.due_date,
            priority=task.priority
        )

        return {
            "message": "Task created successfully",
            "task": serialize_task(new_task)
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Internal server error"
        )


@app.get("/tasks")
def get_tasks(status: Optional[str] = None):

    if status is not None:
        status = status.strip().lower()

        if status not in [
            "pending",
            "in_progress",
            "completed"
        ]:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid task status: {status}"
            )

    try:
        tasks = db.list_tasks(status=status)

        return {
            "total": len(tasks),
            "tasks": [
                serialize_task(task)
                for task in tasks
            ]
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Internal server error"
        )


@app.get("/tasks/{task_id}")
def get_task(task_id: str):

    result = db.get_task(task_id)

    if isinstance(result, dict) and "error" in result:

        if result["error"] == "Invalid task ID":
            raise HTTPException(
                status_code=400,
                detail="Invalid task ID"
            )

        raise HTTPException(
            status_code=404,
            detail="Task not found"
        )

    return serialize_task(result)


@app.patch("/tasks/{task_id}")
def update_task(task_id: str, update: TaskUpdate):

    try:
        updated_task = db.update_task(
            task_id=task_id,
            title=update.title,
            status=update.status
        )

        if isinstance(updated_task, dict) and "error" in updated_task:

            if updated_task["error"] == "Invalid task ID":
                raise HTTPException(
                    status_code=400,
                    detail="Invalid task ID"
                )

            raise HTTPException(
                status_code=404,
                detail="Task not found"
            )

        return {
            "message": "Task updated successfully",
            "task": serialize_task(updated_task)
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except HTTPException:
        raise

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Internal server error"
        )


@app.delete("/tasks/{task_id}")
def delete_task(task_id: str):

    result = db.delete_task(task_id)

    if isinstance(result, dict) and "error" in result:

        if result["error"] == "Invalid task ID":
            raise HTTPException(
                status_code=400,
                detail="Invalid task ID"
            )

        raise HTTPException(
            status_code=404,
            detail="Task not found"
        )

    return {
        "message": "Task deleted successfully",
        "task_id": task_id
    }


# --------------------------------------------------
# Chat request models
# --------------------------------------------------

class ChatRequest(BaseModel):
    message: str = Field(min_length=1)
    conversation_id: Optional[str] = None


class ConversationRename(BaseModel):
    title: str = Field(min_length=1)


class MemoryCreate(BaseModel):
    category: Literal[
        "preference",
        "project",
        "goal",
        "learning",
        "technical_context"
    ]
    content: str = Field(min_length=1)


class MemoryUpdate(BaseModel):
    category: Optional[
        Literal[
            "preference",
            "project",
            "goal",
            "learning",
            "technical_context"
        ]
    ] = None
    content: Optional[str] = None
# --------------------------------------------------
# Chat endpoint
# --------------------------------------------------

@app.post("/chat")
def chat(request: ChatRequest):

    user_message = request.message.strip()

    if not user_message:
        raise HTTPException(
            status_code=400,
            detail="Message cannot be empty"
        )

    try:

        # Step 1: Create a new conversation if needed.

        if request.conversation_id is None:

            title = generate_conversation_title(user_message)

            conversation = conversations.create_conversation(
                title=title
            )

            conversation_id = conversation["id"]

            history = []

        else:

            conversation_id = request.conversation_id

            # Step 2: Retrieve previous conversation history.

            history = conversations.get_conversation_history(
                conversation_id
            )

            handle_conversation_error(history)

        # Step 3: Save the new user message.

        saved_user_message = conversations.save_message(
            conversation_id,
            "user",
            user_message
        )

        handle_conversation_error(saved_user_message)

        # Step 4: Ask the existing Qwen3 agent.

        answer, updated_history = ask_agent(
            user_message,
            history
        )

        # Step 5: Save the assistant response.

        saved_assistant_message = conversations.save_message(
            conversation_id,
            "assistant",
            answer
        )

        handle_conversation_error(saved_assistant_message)

        # Step 6: Extract long-term memories.
        # Memory errors must not interrupt a successful chat.

        try:
            extract_and_save_memories(
                user_message,
                client,
                MODEL
            )

        except Exception as error:
            print("\nMemory extraction error:", error)

        # Step 7: Return the response to React.

        return {
            "conversation_id": conversation_id,
            "answer": answer,
            "history": updated_history
        }

    except HTTPException:
        raise

    except Exception as error:
        print("\nChat endpoint error:", error)

        raise HTTPException(
            status_code=500,
            detail="Unable to process chat message"
        )


# --------------------------------------------------
# Conversation endpoints
# --------------------------------------------------

@app.get("/conversations")
def get_conversations():

    try:
        return {
            "conversations": conversations.list_conversations()
        }

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve conversations"
        )


@app.get("/conversations/{conversation_id}")
def get_conversation(conversation_id: str):

    try:
        history = conversations.get_conversation_history(
            conversation_id
        )

        handle_conversation_error(history)

        return {
            "conversation_id": conversation_id,
            "messages": history
        }

    except HTTPException:
        raise

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve conversation"
        )


@app.patch("/conversations/{conversation_id}")
def rename_conversation(
    conversation_id: str,
    request: ConversationRename
):

    try:
        result = conversations.rename_conversation(
            conversation_id,
            request.title
        )

        handle_conversation_error(result)

        return {
            "message": "Conversation renamed successfully",
            "conversation": result
        }

    except HTTPException:
        raise

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Unable to rename conversation"
        )


@app.delete("/conversations/{conversation_id}")
def delete_conversation(conversation_id: str):

    try:
        result = conversations.delete_conversation(
            conversation_id
        )

        handle_conversation_error(result)

        return result

    except HTTPException:
        raise

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Unable to delete conversation"
        )


# --------------------------------------------------
# Memory management endpoints
# --------------------------------------------------

@app.get("/memories")
def get_memories(category: Optional[str] = None):

    try:
        if category is not None:
            category = category.strip().lower()

            allowed_categories = {
                "preference",
                "project",
                "goal",
                "learning",
                "technical_context"
            }

            if category not in allowed_categories:
                raise HTTPException(
                    status_code=400,
                    detail="Invalid memory category"
                )

        memory_list = memories.get_memories(
            category=category
        )

        return {
            "total": len(memory_list),
            "memories": [
                {
                    **memory,
                    "created_at": memory["created_at"].isoformat(),
                    "updated_at": memory["updated_at"].isoformat()
                }
                for memory in memory_list
            ]
        }

    except HTTPException:
        raise

    except Exception as error:
        print("\nMemory retrieval error:", error)

        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve memories"
        )


@app.post("/memories", status_code=201)
def create_memory(request: MemoryCreate):

    try:
        memory = memories.save_memory(
            category=request.category,
            content=request.content
        )

        return {
            "message": "Memory created successfully",
            "memory": {
                **memory,
                "created_at": memory["created_at"].isoformat(),
                "updated_at": memory["updated_at"].isoformat()
            }
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception as error:
        print("\nMemory creation error:", error)

        raise HTTPException(
            status_code=500,
            detail="Unable to create memory"
        )


@app.patch("/memories/{memory_id}")
def update_memory(
    memory_id: str,
    request: MemoryUpdate
):

    try:
        updated_memory = memories.update_memory(
            memory_id=memory_id,
            category=request.category,
            content=request.content
        )

        return {
            "message": "Memory updated successfully",
            "memory": {
                **updated_memory,
                "created_at": updated_memory["created_at"].isoformat(),
                "updated_at": updated_memory["updated_at"].isoformat()
            }
        }

    except ValueError as error:

        status_code = (
            404 if str(error) == "Memory not found"
            else 400
        )

        raise HTTPException(
            status_code=status_code,
            detail=str(error)
        )

    except Exception as error:
        print("\nMemory update error:", error)

        raise HTTPException(
            status_code=500,
            detail="Unable to update memory"
        )


@app.delete("/memories/{memory_id}")
def delete_memory(memory_id: str):

    try:
        result = memories.delete_memory(memory_id)

        return {
            "message": "Memory deleted successfully",
            "id": result["id"]
        }

    except ValueError as error:

        status_code = (
            404 if str(error) == "Memory not found"
            else 400
        )

        raise HTTPException(
            status_code=status_code,
            detail=str(error)
        )

    except Exception as error:
        print("\nMemory deletion error:", error)

        raise HTTPException(
            status_code=500,
            detail="Unable to delete memory"
        )