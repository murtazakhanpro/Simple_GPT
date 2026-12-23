<p align="center">
  <img src="docs/banner.jpg" alt="Pak GPT: an AI chat app that remembers you, on a stage built for Doom" width="100%">
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10+-d2ab55?style=for-the-badge&labelColor=0b1b13&logo=python&logoColor=d2ab55" alt="Python 3.10+">
  <img src="https://img.shields.io/badge/Streamlit-1.56+-1f6b43?style=for-the-badge&labelColor=0b1b13&logo=streamlit&logoColor=6dffab" alt="Streamlit 1.56+">
  <img src="https://img.shields.io/badge/FastAPI-backend-1f6b43?style=for-the-badge&labelColor=0b1b13&logo=fastapi&logoColor=6dffab" alt="FastAPI backend">
  <img src="https://img.shields.io/badge/LangGraph-memory-1f6b43?style=for-the-badge&labelColor=0b1b13&logo=langgraph&logoColor=6dffab" alt="LangGraph memory">
  <img src="https://img.shields.io/badge/Groq-LLM-d2ab55?style=for-the-badge&labelColor=0b1b13" alt="Groq LLM">
</p>

<p align="center">
  <a href="#quick-start">Quick start</a> ·
  <a href="#how-memory-works">How memory works</a> ·
  <a href="#configuration">Configuration</a> ·
  <a href="#api">API</a> ·
  <a href="#troubleshooting">Troubleshooting</a>
</p>

Pak GPT is a ChatGPT-style app you run on your own computer. Every chat keeps its own context, and lasting facts about you carry over to new ones. Chats and memories are stored in a local SQLite file. Your messages go to Groq, which generates the replies.

<img src="docs/home.jpg" alt="Home screen: Doctor Doom in front of a green storm, with the question 'What do you ask of Doom?'" width="100%">

## Features

- **Separate chats.** Each one has its own history and context, and you can pick any of them up again later.
- **Permanent memory.** Tell it your name or how you like your answers once, and it remembers in every chat.
- **Survives restarts.** Chats and memories are still there after you close the app.
- **Automatic titles.** Each chat is named after your first message.
- **A living backdrop.** The light follows your pointer, lightning strikes at random, and Doom's green glow flares while the AI is thinking.

<table>
  <tr>
    <td width="76%"><img src="docs/chat.jpg" alt="A chat about Python, with saved facts open in the Permanent memory panel"></td>
    <td width="24%"><img src="docs/phone.jpg" alt="The home screen on a phone"></td>
  </tr>
  <tr>
    <td align="center"><sub>A new chat that already knows the user is learning Python</sub></td>
    <td align="center"><sub>On a phone</sub></td>
  </tr>
</table>

## Quick start

You need Python 3.10 or newer, Git, and an API key from [console.groq.com](https://console.groq.com).

**1. Get the code and install the packages**

Windows (PowerShell):

```powershell
git clone https://github.com/murtazakhanpro/Simple_GPT.git
cd Simple_GPT
python -m venv venv
.\venv\Scripts\python -m pip install -r requirements.txt
copy .env.example .env
```

<details>
<summary>macOS and Linux</summary>

```bash
git clone https://github.com/murtazakhanpro/Simple_GPT.git
cd Simple_GPT
python3 -m venv venv
./venv/bin/python -m pip install -r requirements.txt
cp .env.example .env
```

In the steps below, use `./venv/bin/python` instead of `.\venv\Scripts\python`.

</details>

**2. Add your key**

Open `.env` and replace `your_key_here`:

```ini
GROQ_API_KEY=gsk_...
```

Git ignores `.env`, so your key stays out of the repo.

**3. Start the backend**

Windows (PowerShell):

```powershell
.\venv\Scripts\python -m uvicorn backend.main:app
```

macOS and Linux:

```bash
./venv/bin/python -m uvicorn backend.main:app
```

**4. Start the app in a second terminal**

Run this from the `Simple_GPT` folder too:

Windows (PowerShell):

```powershell
.\venv\Scripts\python -m streamlit run frontend/app.py
```

macOS and Linux:

```bash
./venv/bin/python -m streamlit run frontend/app.py
```

It opens at <http://localhost:8501>. Now ask Doom.

## How memory works

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#17492f","primaryTextColor":"#f2f8f4","primaryBorderColor":"#d2ab55","lineColor":"#4fa877","tertiaryColor":"#0b1b13"}}}%%
flowchart LR
    UI["Streamlit app"] -->|HTTP| API["FastAPI"]
    API --> L["load_memory"]
    subgraph LangGraph
        L --> G["generate_response"] --> S["save_memory"]
    end
    G <--> Groq["Groq LLM"]
    S --> Groq
    LangGraph <--> DB[("SQLite")]
```

For every message, the graph:

1. **Loads** the facts it has saved about you.
2. **Generates** a reply from those facts and the current chat.
3. **Saves** any new lasting facts, such as your name, preferences or goals.

| Memory | Lasts for | Stored by |
|---|---|---|
| Chat context | One chat | LangGraph `SqliteSaver` |
| Facts about you | Every chat | LangGraph `SqliteStore` |

If a message looks like it contains a password or key, nothing from it is saved as a fact. It still stays in that chat's history and is sent to Groq, so don't paste secrets into a chat.

## Configuration

Settings live in `.env`.

| Setting | Default | What it does |
|---|---|---|
| `GROQ_API_KEY` | none | Your Groq key. Required. |
| `GROQ_MODEL` | `openai/gpt-oss-120b` | The Groq model that writes the replies |
| `DATABASE_PATH` | `chat.db` | Where chats and memories are stored |
| `BACKEND_URL` | `http://127.0.0.1:8000` | Where the app looks for the backend |

To start over with no chats or memories, stop the backend and delete `chat.db`, `chat.db-shm` and `chat.db-wal`.

## API

With the backend running, interactive docs are at <http://127.0.0.1:8000/docs>.

| Method | Path | Purpose |
|---|---|---|
| `POST` | `/chats` | Create a chat |
| `GET` | `/chats` | List chats, most recently used first |
| `GET` | `/chats/{chat_id}/messages` | Load a chat's history |
| `POST` | `/chats/{chat_id}/messages` | Send a message and get the reply |
| `GET` | `/memory` | Read the saved facts |
| `GET` | `/health` | Check that the backend is up |

<details>
<summary><b>Project structure</b></summary>

```text
Simple_GPT/
├── backend/               # FastAPI app, routes, schemas and chat logic
├── graph/                 # LangGraph workflow: load, generate, save
├── memory/                # Per-chat context and permanent facts
├── database/              # SQLite connection and queries
├── llm/                   # Groq client
├── config/                # Reads .env
├── frontend/
│   ├── app.py             # Streamlit app
│   ├── api_client.py      # Calls the backend
│   ├── styles.py          # Doom theme CSS
│   ├── stage.html         # Animated WebGL backdrop
│   └── static/            # Photo, avatars and fonts
├── .streamlit/config.toml # Theme colours and static file serving
├── docs/                  # Images for this page
├── .env.example
└── requirements.txt
```

</details>

## Troubleshooting

| What you see | Fix |
|---|---|
| `GROQ_API_KEY is missing or not configured` | Add your key to `.env`, then restart the backend. |
| `Cannot connect to backend` | Start the backend (step 3) and keep that terminal open. |
| `module 'streamlit' has no attribute 'iframe'` | Your Streamlit is older than 1.56. Run step 1's `pip install` line again. |
| No Doom photo, or plain fonts | Start Streamlit from the `Simple_GPT` folder, not from `frontend`. |
| `Filename too long` when cloning on Windows | Clone into a shorter path, such as your Desktop. |

## Credits

Created by [murtazakhanpro](https://github.com/murtazakhanpro). Doom theme by [vikramdotcom](https://github.com/vikramdotcom).

Fonts: [Grenze Gotisch](https://fonts.google.com/specimen/Grenze+Gotisch) and [Alegreya Sans](https://fonts.google.com/specimen/Alegreya+Sans), both under the SIL Open Font License.

<sub>This is an unofficial fan project, not affiliated with or endorsed by Marvel. Doctor Doom belongs to Marvel.</sub>
