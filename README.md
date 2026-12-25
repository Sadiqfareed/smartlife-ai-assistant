# SmartLife AI Assistant

A full-stack, AI-powered personal assistant built with Python, FastAPI, React, TypeScript, PostgreSQL, and locally hosted LLMs.

## Features

- AI conversations powered by Qwen3 and Ollama.
- Local LLM integration.
- Task management with PostgreSQL persistence.
- Persistent AI memory.
- Conversation history and automatic titles.
- Conversation search, renaming, and deletion.
- React-based dashboard.
- REST API backend.

## Technology Stack

- **Programming:** Python, TypeScript, JavaScript, SQL
- **Frontend:** React, Vite, HTML, CSS
- **Backend:** FastAPI, Pydantic
- **Database:** PostgreSQL, SQLAlchemy
- **AI:** Ollama, Qwen3
- **Testing:** Pytest
- **API Documentation:** Swagger / OpenAPI

## Architecture

- Frontend: React and TypeScript
- Backend: Python and FastAPI
- Database: PostgreSQL
- AI Engine: Qwen3 through Ollama

## Installation

### Backend

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.api:app --reload
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

### AI Model

```bash
ollama pull qwen3:8b
```

## API Documentation

http://127.0.0.1:8000/docs

## Project Status

Under active development.

## Author

Mian Muhammad Sadiq Fareed
