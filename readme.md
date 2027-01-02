<p align="center">
  <img src="docs/banner.jpg" alt="DoomsDay GPT: an AI chat app that remembers you, on a stage built for Doom" width="100%">
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10+-d2ab55?style=for-the-badge&labelColor=0b1b13&logo=python&logoColor=d2ab55" alt="Python 3.10+">
  <img src="https://img.shields.io/badge/Streamlit-1.56+-1f6b43?style=for-the-badge&labelColor=0b1b13&logo=streamlit&logoColor=6dffab" alt="Streamlit 1.56+">
  <img src="https://img.shields.io/badge/LangGraph-memory-1f6b43?style=for-the-badge&labelColor=0b1b13&logo=langgraph&logoColor=6dffab" alt="LangGraph memory">
  <img src="https://img.shields.io/badge/Google_Gemini-gemini--3.5--flash--lite-d2ab55?style=for-the-badge&labelColor=0b1b13&logo=googlegemini&logoColor=d2ab55" alt="Google Gemini">
  <img src="https://img.shields.io/badge/Antigravity-IDE_Workflow-1f6b43?style=for-the-badge&labelColor=0b1b13" alt="Antigravity">
</p>

<p align="center">
  <a href="#tech-stack">Tech stack</a> ·
  <a href="#features">Features</a> ·
  <a href="#architecture">Architecture</a> ·
  <a href="#how-memory-works">How memory works</a> ·
  <a href="#quick-start">Quick start</a> ·
  <a href="#configuration">Configuration</a> ·
  <a href="#api">API</a> ·
  <a href="#credits">Credits</a>
</p>

**DoomsDay GPT** is a full-stack ChatGPT-style AI assistant you run on your own computer. It features dual-mode isolation (**Guest Mode** vs. **Verified Account Mode**), strict per-user SQLite chat & cross-chat memory scoping, one-click chat deletion, **BYOK** (Bring Your Own Gemini API Key), and a living Doctor Doom WebGL backdrop paired with crisp **`OpenAI Sans` / `Inter` / `Plus Jakarta Sans`** typography.

<img src="docs/home.jpg" alt="DoomsDay GPT home screen with Guest Mode badge, Account expander, API Key Settings, and Doctor Doom WebGL backdrop" width="100%">

## Tech Stack

| Layer | Technology | Role |
|---|---|---|
| **Core Language** | **Python 3.10+** | Backend API, LangGraph orchestration, authentication, SQLite storage, and UI logic |
| **Frontend UI** | **Streamlit (1.56+)** | Dual-mode chat interface styled with the Doomsday theme, `OpenAI Sans` / `Inter` / `Plus Jakarta Sans` typography, and live WebGL backdrop |
| **Workflow & Memory** | **LangGraph** | Stateful workflow (`load_memory → generate_response → save_memory`) with SQLite checkpointing (`SqliteSaver`) and user-isolated cross-chat memory (`SqliteStore`) |
| **LLM Engine** | **Google Gemini (`gemini-3.5-flash-lite`)** | Fast, structured reasoning and permanent fact extraction via the `google-genai` / `langchain-google-genai` SDK |
| **Development Workflow** | **Antigravity** | AI-assisted IDE and engineering workflow used to build, refine, and SQA-verify the application |

## Features

- **Dual Mode Architecture (Guest Mode vs. Verified Account Mode).**
  - **Guest Mode (Default):** Ephemeral browser-session chats live strictly in `st.session_state` with **zero SQLite persistence**. Closing or refreshing the tab cleanly resets guest history.
  - **Verified Account Mode:** Persistent chat history and cross-chat memory saved in SQLite, strictly isolated per verified `user_id`.
- **Verifiable Authentication & Data Isolation.** Secure signup, 6-digit verification code flow (`POST /auth/verify`), PBKDF2-HMAC password hashing, signed HMAC-SHA256 session tokens (`Authorization: Bearer <token>`), and strict ownership checks on every chat, message, delete, and memory endpoint.
- **Cross-Chat Permanent Memory.** Remembers durable user facts (name, role, preferences, ongoing projects) across all chats inside the verified user's isolated namespace: `("memories", user_id)`.
- **Sidebar Chat Deletion.** One-click **`✕`** delete button next to every chat in both Guest Mode and Account Mode, with atomic SQLite + LangGraph checkpoint cleanup and safe active-chat reset to the home screen.
- **BYOK (Bring Your Own Key).** Optional session-only **Custom Gemini API Key** field in the sidebar (`X-Gemini-Api-Key` header) kept strictly in memory via `contextvars.ContextVar` (never written to SQLite or logs), with automatic fallback to `.env`.
- **DoomsDay GPT Persona & Problem-Solving Engine.** Strict system prompt identity built by **Ghulam Murtaza Khan**, delivering structured, step-by-step solutions across coding, debugging, system architecture, logic, math, and daily workflows.
- **A Living Backdrop.** Interactive WebGL storm lighting follows your pointer, lightning strikes randomly, and Doom's emerald glow illuminates the interface.

<table>
  <tr>
    <td width="76%"><img src="docs/chat.jpg" alt="DoomsDay GPT active chat showing Logged-in Account mode, delete chat buttons, Permanent memory panel, and API Key Settings"></td>
    <td width="24%"><img src="docs/phone.jpg" alt="DoomsDay GPT responsive mobile home screen"></td>
  </tr>
  <tr>
    <td align="center"><sub>Verified Account Mode with chat delete icons, Permanent memory & BYOK API Key Settings</sub></td>
    <td align="center"><sub>Responsive mobile view</sub></td>
  </tr>
</table>

## Architecture

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#17492f","primaryTextColor":"#f2f8f4","primaryBorderColor":"#d2ab55","lineColor":"#4fa877","tertiaryColor":"#0b1b13"}}}%%
flowchart TD
    UI["Streamlit Frontend<br/>(Guest Mode / Verified Account + BYOK Header)"]
    UI -->|"POST /guest/chat<br/>(optional X-Gemini-Api-Key)"| Guest["Stateless Guest Route<br/>(Zero DB Writes)"]
    UI -->|"POST /auth/signup, /verify, /login"| Auth["Auth Service<br/>(PBKDF2-HMAC + Signed Tokens)"]
    UI -->|"Bearer Token + optional X-Gemini-Api-Key<br/>(/chats, /messages, DELETE, /memory)"| Protected["Protected Account Routes<br/>(Strict user_id Ownership)"]

    Auth --> Users[("SQLite: users")]
    Guest --> Gemini["Google Gemini<br/>(gemini-3.5-flash-lite)"]
    Protected --> Graph["LangGraph Workflow<br/>(load → generate → save)"]
    Graph <--> Gemini
    Graph <--> DB[("SQLite: chats, messages,<br/>SqliteSaver & SqliteStore")]
```

## How Memory Works

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#17492f","primaryTextColor":"#f2f8f4","primaryBorderColor":"#d2ab55","lineColor":"#4fa877","tertiaryColor":"#0b1b13"}}}%%
flowchart LR
    subgraph Guest["Guest Mode (Temporary Session)"]
        G1["User Prompt"] --> G2["st.session_state"]
        G2 --> G3["POST /guest/chat"]
        G3 --> G4["Gemini Reply<br/>(Zero SQLite Writes)"]
    end

    subgraph Account["Verified Account Mode (user_id Isolated)"]
        A1["load_memory<br/>('memories', user_id)"] --> A2["generate_response<br/>(DoomsDay Prompt + Context)"]
        A2 --> A3["save_memory<br/>('memories', user_id)"]
        A3 <--> DB[("SQLite<br/>(chat.db)")]
    end
```

| Mode / Memory | Lasts for | Stored by | Isolation |
|---|---|---|---|
| **Guest Mode chats** | Current browser tab only | `st.session_state` | Ephemeral (zero DB writes) |
| **Account chat context** | Per conversation | LangGraph `SqliteSaver` (`checkpoints`, `writes`) | Strict `user_id` + `thread_id` |
| **Permanent memory** | Across all chats | LangGraph `SqliteStore` | Namespace `("memories", user_id)` |

Custom session API keys (`X-Gemini-Api-Key`) are scoped via Python `contextvars.ContextVar` and are **never** stored in `ChatState`, SQLite checkpoints, or log output.

## Quick start

You need Python 3.10 or newer, Git, and an API key from [Google AI Studio](https://aistudio.google.com/).

**1. Get the code and install packages**

Windows (PowerShell):

```powershell
git clone https://github.com/themurtazakhan/Simple_GPT.git
cd Simple_GPT
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
copy .env.example .env
```

<details>
<summary>macOS and Linux</summary>

```bash
git clone https://github.com/themurtazakhan/Simple_GPT.git
cd Simple_GPT
python3 -m venv .venv
./.venv/bin/python -m pip install -r requirements.txt
cp .env.example .env
```

In the steps below, use `./.venv/bin/python` instead of `.\.venv\Scripts\python`.

</details>

**2. Add your configuration in `.env`**

Open `.env` and set your Google Gemini API key:

```ini
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=gemini-3.5-flash-lite
SECRET_KEY=replace-with-a-strong-random-secret
```

Git ignores `.env`, `chat.db`, and agent/todo files so secrets and local state stay out of the repo.

**3. Start the FastAPI backend**

```powershell
.\.venv\Scripts\python -m uvicorn backend.main:app
```

**4. Start the Streamlit frontend in a second terminal**

```powershell
.\.venv\Scripts\python -m streamlit run frontend/app.py
```

Open <http://localhost:8501>. Start instantly in **Guest Mode**, or open **Account** in the sidebar to sign up, verify with the 6-digit code, and unlock persistent cross-chat memory.

## Configuration

Settings live in `.env`.

| Setting | Default | What it does |
|---|---|---|
| `GEMINI_API_KEY` | none | Your Google AI Studio API key. Required as the server default. |
| `GEMINI_MODEL` | `gemini-3.5-flash-lite` | Google Gemini model used for replies and memory extraction |
| `SECRET_KEY` | dev fallback | Secret key used to sign HMAC-SHA256 session tokens |
| `DATABASE_PATH` | `chat.db` | Local SQLite file storing `users`, `chats`, `messages`, checkpoints, and memories |
| `BACKEND_URL` | `http://127.0.0.1:8000` | URL where the Streamlit frontend connects to the FastAPI backend |

## API

With the backend running, interactive Swagger docs are available at <http://127.0.0.1:8000/docs>.

| Method | Path | Auth | Purpose |
|---|---|---|---|
| `POST` | `/auth/signup` | Public | Register a new user (`is_verified=0`) and generate a 6-digit verification code |
| `POST` | `/auth/verify` | Public | Verify an account with `email` + 6-digit `verification_code` |
| `POST` | `/auth/login` | Public | Log in and receive a signed Bearer token (`403` if unverified) |
| `POST` | `/guest/chat` | Public | Stateless Guest Mode chat (supports optional `X-Gemini-Api-Key`, zero DB writes) |
| `POST` | `/chats` | Bearer | Create a new persisted chat owned by the authenticated user |
| `GET` | `/chats` | Bearer | List only the authenticated user's chats |
| `GET` | `/chats/{chat_id}/messages` | Bearer | Load messages for an owned chat (`403` on cross-user access) |
| `POST` | `/chats/{chat_id}/messages` | Bearer | Send a message and get a Gemini reply (supports optional `X-Gemini-Api-Key`) |
| `DELETE` | `/chats/{chat_id}` | Bearer | Atomically delete an owned chat, its messages, and LangGraph checkpoints |
| `GET` | `/memory` | Bearer | Read saved permanent memory facts for the authenticated user |
| `GET` | `/health` | Public | Backend health check |

<details>
<summary><b>Project structure</b></summary>

```text
Simple_GPT/
├── backend/
│   ├── api/
│   │   └── routes.py          # Auth, Guest Mode, and Bearer-protected chat/memory routes
│   ├── auth.py                # PBKDF2-HMAC password hashing & HMAC-SHA256 signed tokens
│   ├── main.py                # FastAPI app bootstrap, logging, and lifespan
│   ├── schemas.py             # Pydantic request/response models
│   └── services.py            # AuthService & user-scoped ChatService
├── config/
│   └── settings.py            # Loads .env (GEMINI_API_KEY, GEMINI_MODEL, SECRET_KEY)
├── database/
│   ├── connection.py          # SQLite WAL setup + users/chats/messages schema & migration
│   └── repository.py          # UserRepository & atomic ChatRepository (with delete_chat)
├── graph/
│   ├── nodes.py               # load_memory, generate_response, save_memory nodes
│   ├── state.py               # LangGraph ChatState TypedDict
│   └── workflow.py            # StateGraph builder compiled with SqliteSaver & SqliteStore
├── llm/
│   ├── gemini_client.py       # Google Gemini client, DoomsDay prompt, ContextVar BYOK key
│   └── groq_client.py         # Legacy module (unused)
├── memory/
│   ├── checkpointer.py        # Per-chat SqliteSaver checkpointer
│   └── store.py               # Cross-chat SqliteStore namespaced by ("memories", user_id)
├── frontend/
│   ├── app.py                 # Streamlit UI (Guest/Account Mode, BYOK, Delete, Memory)
│   ├── api_client.py          # HTTP client (Bearer token & X-Gemini-Api-Key headers)
│   ├── styles.py              # Doomsday theme CSS & OpenAI Sans/Inter/Plus Jakarta Sans
│   ├── stage.html             # Animated WebGL backdrop
│   └── static/                # Avatar, artwork, and bundled fallback fonts
├── .streamlit/config.toml     # Theme colors and static file serving
├── docs/                      # Banner and screenshots for this README
├── .env.example
├── .gitignore
└── requirements.txt
```

</details>

## Troubleshooting

| What you see | Fix |
|---|---|
| `GEMINI_API_KEY is missing or not configured` | Add your Google AI Studio key to `.env` as `GEMINI_API_KEY=...`, then restart the backend. |
| `Invalid or expired Gemini API key` (`401`) | Verify your custom key in **API Key Settings**, or clear it to fall back to the server `.env` key. |
| `Your account is not verified yet` (`403`) | Open **Account → Verify** and enter the 6-digit code shown on signup (and backend logs). |
| `Cannot connect to backend` | Make sure FastAPI is running (`uvicorn backend.main:app`) in a separate terminal. |
| `module 'streamlit' has no attribute 'iframe'` | Upgrade Streamlit to `1.56+` via `pip install -r requirements.txt`. |

## Credits

- **Built & Architected by:** **Ghulam Murtaza Khan** ([GitHub](https://github.com/themurtazakhan) | [LinkedIn](https://www.linkedin.com/in/themurtazakhan/) | [YouTube](https://www.youtube.com/@themurtazakhan))
- **Doomsday Theme & UI Design by:** **Vikram** (`vikramdotcom`)

Typography: **Inter** & **Plus Jakarta Sans** (clean neo-grotesque pairing inspired by **OpenAI Sans**).

<sub>This is an unofficial fan project, not affiliated with or endorsed by Marvel. Doctor Doom belongs to Marvel.</sub>
