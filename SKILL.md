---
name: chatgpt-like-chat-app
description: Build or modify a ChatGPT-like AI chat application using Streamlit, FastAPI, LangGraph, the Groq API and SQLite, with New Chat, chat history, resume chat, short-term memory and permanent cross-chat memory. Use this skill whenever the user asks to create, extend or debug this chat app, its UI, its API, its LangGraph persistence or its memory, even if they only mention one part.
---

# ChatGPT-Like AI Chat Application

## Goal
Build a working chat application with a ChatGPT-like interface and core chat features.

## Stack (Python only)
| Layer | Technology |
|---|---|
| Frontend | Streamlit |
| Backend | FastAPI |
| AI workflow | LangGraph |
| LLM | Groq API (`langchain-groq`) |
| Database | SQLite |
| Persistence | LangGraph checkpointer and Store |

## Scope
Implement only what this file lists. Do NOT add voice, video, image generation, file or PDF uploads, web search, RAG, agents or other unrelated features.

## UI reference
The user's ChatGPT screenshot is the primary UI reference. Analyze it before writing UI code and match the sidebar, chat area, message layout and overall design as closely as Streamlit allows. If no image has been provided, ask for it first.

## Features
1. **Interface:** sidebar with chat history, New Chat button, main chat area, user and AI messages, chat input.
2. **New Chat:** generate a unique `chat_id` and `thread_id`, save the chat to the database, keep all previous chats.
3. **Resume Chat:** list all chats in the sidebar; clicking one loads its full history; new messages use the same `chat_id` and `thread_id`.
4. **Isolation:** every chat has its own LangGraph state. Messages and short-term context never mix between chats.
5. **Short-term memory:** LangGraph checkpointer keyed by `thread_id`.
6. **Permanent memory:** relevant user facts kept in a LangGraph Store keyed by `user_id`, available in every chat and after restarts.

## Project structure
```
chat-app/
├── backend/
│   ├── main.py            # FastAPI app and startup
│   ├── api/routes.py      # endpoints
│   ├── schemas.py         # Pydantic models
│   └── services.py        # chat logic
├── graph/
│   ├── state.py
│   ├── nodes.py
│   └── workflow.py
├── database/
│   ├── connection.py
│   └── repository.py
├── memory/
│   ├── checkpointer.py    # short-term
│   └── store.py           # permanent
├── llm/
│   └── groq_client.py
├── config/settings.py     # reads .env
├── frontend/
│   ├── app.py
│   ├── api_client.py
│   └── styles.py
├── .env.example
├── requirements.txt
└── README.md
```

## Data design
- `chats`: `chat_id` (PK), `thread_id` (unique), `user_id`, `title`, `created_at`, `updated_at`
- `messages`: `id` (PK), `chat_id` (FK), `role`, `content`, `created_at`
- Checkpoints and permanent memory use the tables created by LangGraph.
- Generate IDs with `uuid4`, not counters. Use a single `user_id` (`user_001`) unless the user asks for accounts.
- Title a new chat from its first user message.

## LangGraph workflow
Flow: `START -> load_memory -> generate_response -> save_memory -> END`

- Use `SqliteSaver` and `SqliteStore` from `langgraph-checkpoint-sqlite`, and call `setup()` on both.
- Keep their connections open for the life of the app, with `check_same_thread=False`.
- Compile with `builder.compile(checkpointer=..., store=...)`.
- Invoke with `config={"configurable": {"thread_id": ..., "user_id": ...}}`.
- Pass only the new user message on each turn; the checkpointer restores earlier ones.
- `load_memory` reads the namespace `("memories", user_id)` and adds the facts to the system prompt.
- `save_memory` asks the model for durable facts (name, preferences, goals) and stores only those. Never store passwords or API keys. A failure here must not fail the reply.

## API endpoints
| Method | Path | Purpose |
|---|---|---|
| POST | `/chats` | Create a chat |
| GET | `/chats` | List chats, newest first |
| GET | `/chats/{chat_id}/messages` | Load history |
| POST | `/chats/{chat_id}/messages` | Send a message, return the AI reply |
| GET | `/memory` | Read permanent memory |

The backend looks up `thread_id` from `chat_id`; the frontend never invents it.

## Frontend rules
- Talk to FastAPI over HTTP only; never import backend modules or open the database.
- Keep the active `chat_id` in `st.session_state`.
- Use `st.sidebar`, `st.chat_message` and `st.chat_input`, with custom CSS to match the screenshot.
- Show a loading indicator and readable error messages.

## Configuration
`.env.example`:
```
GROQ_API_KEY=your_key_here
GROQ_MODEL=model_id_from_groq_docs
DATABASE_PATH=chat.db
BACKEND_URL=http://127.0.0.1:8000
```
Never hardcode keys. Check Groq's current model list before choosing a model ID.

## Error handling
Return clear errors for an unknown chat (404), an empty message (422) and a Groq failure (502). Stop at startup with a clear message if `GROQ_API_KEY` is missing.

## Build order
1. Analyze the screenshot and plan the architecture.
2. Create the folders and config.
3. Implement the database.
4. Implement the workflow and persistence.
5. Integrate Groq.
6. Build the FastAPI endpoints.
7. Build the Streamlit UI.
8. Connect and test.

## Deliverables
Complete working code for every file, with no placeholder implementations, plus `requirements.txt`, `.env.example` and a README with these Windows commands:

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

## Done when
- [ ] New Chat creates a separate `chat_id` and `thread_id`.
- [ ] Old chats load fully and continue with context.
- [ ] One chat's messages never appear in another.
- [ ] A fact shared in one chat is recalled in a new chat.
- [ ] History and memory survive restarting both servers.
