# Simple GPT

A ChatGPT-like AI chat application built with **Streamlit**, **FastAPI**, **LangGraph**, **Groq API**, and **SQLite**.

## Features
- ChatGPT-style interface with sidebar chat history, **New Chat** button, and main chat area
- Create new chats with unique `chat_id` and `thread_id` (UUID4)
- Resume previous chats with full message history and isolated context
- Short-term per-chat memory via LangGraph `SqliteSaver` checkpointer
- Permanent cross-chat user memory via LangGraph `SqliteStore`
- Doomsday theme: a photo backdrop with a live WebGL storm; his green light flares while the AI is thinking
- Automatic chat titles generated from the first user message

## Project Structure
```text
Simple_GPT/
├── backend/
│   ├── main.py            # FastAPI app and startup
│   ├── api/routes.py      # REST endpoints
│   ├── schemas.py         # Pydantic models
│   └── services.py        # Chat logic
├── graph/
│   ├── state.py
│   ├── nodes.py
│   └── workflow.py
├── database/
│   ├── connection.py
│   └── repository.py
├── memory/
│   ├── checkpointer.py    # Short-term memory
│   └── store.py           # Permanent memory
├── llm/
│   └── groq_client.py
├── config/
│   └── settings.py        # Reads .env
├── frontend/
│   ├── app.py
│   ├── api_client.py
│   ├── styles.py          # Doomsday theme CSS
│   ├── stage.html         # Animated WebGL backdrop
│   └── static/            # Photo, avatars and bundled fonts (OFL)
├── .streamlit/config.toml # Theme colours, static file serving
├── .env.example
├── requirements.txt
└── readme.md
```

## Setup & Run (Windows)
```bat
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env

:: Terminal 1
uvicorn backend.main:app --reload

:: Terminal 2 (activate venv first)
streamlit run frontend/app.py
```

## API Endpoints
| Method | Path | Purpose |
|---|---|---|
| `POST` | `/chats` | Create a new chat |
| `GET` | `/chats` | List chats, newest first |
| `GET` | `/chats/{chat_id}/messages` | Load chat history |
| `POST` | `/chats/{chat_id}/messages` | Send a message and return AI reply |
| `GET` | `/memory` | Read permanent user memory |
