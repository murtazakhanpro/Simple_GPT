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
  <a href="#quick-start">Quick start</a> ·
  <a href="#how-memory-works">How memory works</a> ·
  <a href="#configuration">Configuration</a> ·
  <a href="#api">API</a> ·
  <a href="#troubleshooting">Troubleshooting</a> ·
  <a href="#credits">Credits</a>
</p>

**DoomsDay GPT** is a ChatGPT-style AI assistant you run on your own computer. Every chat keeps its own context, and lasting facts about you carry over seamlessly across new conversations. Chats and permanent memories live in a local SQLite database, while responses are powered by **Google Gemini** (`gemini-3.5-flash-lite`) orchestrated through **LangGraph** and **FastAPI**.

<img src="docs/home.jpg" alt="DoomsDay GPT home screen: Doctor Doom in front of a green storm, with the question 'What do you ask of Doom?'" width="100%">

## Tech Stack

| Layer | Technology | Role |
|---|---|---|
| **Core Language** | **Python 3.10+** | Backend API, LangGraph orchestration, SQLite storage, and UI logic |
| **Frontend UI** | **Streamlit (1.56+)** | Interactive chat interface styled with the Doomsday theme, `Inter` / `Plus Jakarta Sans` (OpenAI Sans-style) typography, and live WebGL backdrop |
| **Workflow & Memory** | **LangGraph** | Stateful graph (`load_memory → generate_response → save_memory`) with SQLite checkpointing and cross-chat permanent memory |
| **LLM Engine** | **Google Gemini (`gemini-3.5-flash-lite`)** | Fast, structured reasoning and memory extraction via the `google-genai` / `langchain-google-genai` SDK |
| **Development Workflow** | **Antigravity** | AI-assisted IDE and engineering workflow used to build, refine, and verify the application |

## Features

- **Separate chats.** Each conversation maintains its own history and context, and you can switch back to any chat anytime.
- **Permanent memory.** Share your name, goals, or preferences once, and **DoomsDay GPT** remembers them across every new chat.
- **Survives restarts.** All threads and extracted facts persist in a local SQLite file (`chat.db`).
- **Automatic titles.** Every chat is automatically titled from your first message.
- **Strict DoomsDay GPT persona.** Built to deliver structured, step-by-step, actionable solutions across coding, debugging, system architecture, logic, math, and daily workflows.
- **A living backdrop.** Interactive WebGL lighting follows your pointer, lightning strikes across the storm, and Doom's green glow illuminates the interface.

<table>
  <tr>
    <td width="76%"><img src="docs/chat.jpg" alt="A DoomsDay GPT chat with saved facts open in the Permanent memory panel"></td>
    <td width="24%"><img src="docs/phone.jpg" alt="The DoomsDay GPT home screen on a phone"></td>
  </tr>
  <tr>
    <td align="center"><sub>Active chat with cross-chat Permanent memory panel</sub></td>
    <td align="center"><sub>Mobile view</sub></td>
  </tr>
</table>

## Quick start

You need Python 3.10 or newer, Git, and a free API key from [Google AI Studio](https://aistudio.google.com/).

**1. Get the code and install the packages**

Windows (PowerShell):

```powershell
git clone https://github.com/murtazakhanpro/Simple_GPT.git
cd Simple_GPT
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
copy .env.example .env
```

<details>
<summary>macOS and Linux</summary>

```bash
git clone https://github.com/murtazakhanpro/Simple_GPT.git
cd Simple_GPT
python3 -m venv .venv
./.venv/bin/python -m pip install -r requirements.txt
cp .env.example .env
```

In the steps below, use `./.venv/bin/python` instead of `.\.venv\Scripts\python`.

</details>

**2. Add your Google Gemini API key**

Open `.env` and replace `your_key_here` with your key from Google AI Studio:

```ini
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=gemini-3.5-flash-lite
```

Git ignores `.env`, so your API key stays out of version control.

**3. Start the FastAPI backend**

Windows (PowerShell):

```powershell
.\.venv\Scripts\python -m uvicorn backend.main:app
```

macOS and Linux:

```bash
./.venv/bin/python -m uvicorn backend.main:app
```

**4. Start the Streamlit frontend in a second terminal**

Run this from the `Simple_GPT` folder:

Windows (PowerShell):

```powershell
.\.venv\Scripts\python -m streamlit run frontend/app.py
```

macOS and Linux:

```bash
./.venv/bin/python -m streamlit run frontend/app.py
```

Open <http://localhost:8501> in your browser. Now ask Doom.

## How memory works

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#17492f","primaryTextColor":"#f2f8f4","primaryBorderColor":"#d2ab55","lineColor":"#4fa877","tertiaryColor":"#0b1b13"}}}%%
flowchart LR
    UI["Streamlit UI<br/>(DoomsDay GPT)"] -->|HTTP| API["FastAPI Backend"]
    API --> L["load_memory"]
    subgraph LangGraph
        L --> G["generate_response"] --> S["save_memory"]
    end
    G <--> Gemini["Google Gemini<br/>(gemini-3.5-flash-lite)"]
    S --> Gemini
    LangGraph <--> DB[("SQLite<br/>(chat.db)")]
```

For every message, the LangGraph workflow:

1. **Loads** durable facts saved about you from SQLite.
2. **Generates** a response using the **DoomsDay GPT** system prompt, loaded permanent memories, and current thread context via **Google Gemini**.
3. **Saves** any new long-term facts (such as your name, role, preferences, or ongoing projects) back into SQLite.

| Memory | Lasts for | Stored by |
|---|---|---|
| Chat context | One chat | LangGraph `SqliteSaver` |
| Facts about you | Every chat | LangGraph `SqliteStore` |

If a message looks like it contains a password, token, or API key, nothing from it is extracted into permanent memory. Avoid pasting sensitive credentials into any chat.

## Configuration

Settings live in `.env`.

| Setting | Default | What it does |
|---|---|---|
| `GEMINI_API_KEY` | none | Your Google AI Studio API key. Required. |
| `GEMINI_MODEL` | `gemini-3.5-flash-lite` | The Google Gemini model used for replies and memory extraction |
| `DATABASE_PATH` | `chat.db` | Local SQLite path where chats and memories are stored |
| `BACKEND_URL` | `http://127.0.0.1:8000` | URL where the Streamlit frontend connects to the backend |

To reset all chats and memories, stop the backend and delete `chat.db`, `chat.db-shm`, and `chat.db-wal`.

## API

With the backend running, interactive Swagger docs are available at <http://127.0.0.1:8000/docs>.

| Method | Path | Purpose |
|---|---|---|
| `POST` | `/chats` | Create a new chat |
| `GET` | `/chats` | List chats, most recently used first |
| `GET` | `/chats/{chat_id}/messages` | Load a chat's history |
| `POST` | `/chats/{chat_id}/messages` | Send a message and get the reply |
| `GET` | `/memory` | Read saved permanent memory facts |
| `GET` | `/health` | Check backend health |

<details>
<summary><b>Project structure</b></summary>

```text
Simple_GPT/
├── backend/               # FastAPI app, routes, schemas, and chat service
├── graph/                 # LangGraph workflow: state, load, generate, save
├── memory/                # Per-chat checkpointer and permanent SQLite store
├── database/              # SQLite connection and repository queries
├── llm/                   # Google Gemini client and DoomsDay GPT system prompt
├── config/                # Environment settings loader (.env)
├── frontend/
│   ├── app.py             # Streamlit app (DoomsDay GPT)
│   ├── api_client.py      # HTTP client for the FastAPI backend
│   ├── styles.py          # Doomsday theme CSS & Inter / Plus Jakarta Sans typography
│   ├── stage.html         # Animated WebGL backdrop
│   └── static/            # Avatar, artwork, and bundled fallback fonts
├── .streamlit/config.toml # Theme colors and static file serving
├── docs/                  # Screenshots and banner for README
├── .env.example
└── requirements.txt
```

</details>

## Troubleshooting

| What you see | Fix |
|---|---|
| `GEMINI_API_KEY is missing or not configured` | Add your Google AI Studio key to `.env` as `GEMINI_API_KEY=...`, then restart the backend. |
| `Cannot connect to backend` | Make sure the FastAPI backend (step 3) is running in its own terminal. |
| `module 'streamlit' has no attribute 'iframe'` | Upgrade Streamlit to `1.56+` by re-running `pip install -r requirements.txt`. |
| Missing avatar or plain fonts | Start Streamlit from the `Simple_GPT` root folder, not from inside `frontend/`. |
| `Filename too long` on Windows clone | Clone into a shorter directory path. |

## Credits

- **Built & Architected by:** **Ghulam Murtaza Khan** ([`murtazakhanpro`](https://github.com/murtazakhanpro))
  - GitHub: [https://github.com](https://github.com)
  - LinkedIn: [https://linkedin.com](https://linkedin.com)
  - X (Twitter): [https://x.com](https://x.com)
  - Portfolio: [https://vercel.app](https://vercel.app)
- **Doomsday Theme & UI Design by:** **Vikram** ([`vikramdotcom`](https://github.com/vikramdotcom))

Typography: **Inter** & **Plus Jakarta Sans** (clean neo-grotesque pairing inspired by OpenAI Sans).

<sub>This is an unofficial fan project, not affiliated with or endorsed by Marvel. Doctor Doom belongs to Marvel.</sub>
