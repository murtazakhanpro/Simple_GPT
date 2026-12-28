Act as a Senior Full-Stack AI Engineer and update this entire repository (`Simple_GPT`) according to the exact specifications below. Do not break any existing FastAPI, SQLite, or Google Gemini (`gemini-3.5-flash-lite`) backend functionality.

### 1. Rebranding to "DoomsDay GPT" & Typography Update
- **Global Rename:** Replace all occurrences of `"Pak GPT"` and `"GPT_Nano"` across the entire codebase (`frontend/app.py`, `.streamlit/config.toml`, `readme.md`, etc.) with **`DoomsDay GPT`**.
- **Preserve Doomsday Theme & Backdrop:** Keep the existing Doomsday green/gold color palette, CSS effects in `frontend/styles.py`, and the WebGL animated backdrop (`frontend/stage.html`) completely intact.
- **Font Upgrade (`Caviar Dreams`):** Update `frontend/styles.py` (and `frontend/static/` if local font files or `@font-face` / Google Font fallbacks are used) to apply **`Caviar Dreams`** (with clean geometric sans-serif fallback) for crisp, sleek headings and UI typography.
- **Asset Cleanup:** Remove or replace references to `pak_flag_logo.png` if it conflicts with the `DoomsDay GPT` branding.

### 2. AI Identity, System Prompt & LangGraph State Rules (`graph/` & `llm/`)
- **Strict Identity & Creator Attribution:** Update the LangGraph workflow (`graph/`) and Gemini LLM prompt (`llm/`) with a strict system prompt and state instruction:
  - Whenever a user asks *"Who are you?"*, *"Tum kaun ho?"*, *"Who created/made you?"*, or similar identity questions, the assistant must identify itself strictly as **DoomsDay GPT**, created and architected by **Ghulam Murtaza Khan**, and provide his official social links:
    - GitHub: https://github.com
    - LinkedIn: https://linkedin.com
    - X (Twitter): https://x.com
    - Portfolio: https://vercel.app
  - Never identify as a generic AI, Google, or Gemini model; always stay in the authoritative, helpful **DoomsDay GPT** persona.
- **Universal Problem-Solving Ruleset:** Instruct the model in its system prompt that its core mission is to solve any user problem—whether coding, debugging, system architecture, logic, math, or daily workflows—with accurate, structured, step-by-step, and actionable solutions.
- **Memory Integration:** Ensure this system prompt is cleanly injected in the LangGraph `generate_response` node alongside loaded SQLite permanent memories.

### 3. Complete `readme.md` Overhaul & Live Screenshots
- **Rebrand & Tech Stack:** Rewrite `readme.md` for **DoomsDay GPT**, highlighting the exact 5-part tech stack in badges and sections:
  1. **Python**
  2. **Streamlit** (Frontend UI)
  3. **LangGraph** (Stateful workflow & SQLite cross-chat memory)
  4. **Google Gemini** (`gemini-3.5-flash-lite` via `google-genai` SDK)
  5. **Antigravity** (AI-assisted IDE & development workflow)
- **Architecture & Configuration:** Update the Mermaid architecture diagram to show **Google Gemini** instead of Groq, and update the Quick Start & Configuration tables to use **`GEMINI_API_KEY`** (from Google AI Studio) and default model **`gemini-3.5-flash-lite`**.
- **Credits Section:** Explicitly credit:
  - **Built & Architected by:** Ghulam Murtaza Khan (`murtazakhanpro`) with his social links.
  - **Doomsday Theme & UI Design by:** Vikram (`vikramdotcom`).
- **Live Screenshots in `docs/`:** Start both the FastAPI backend (`uvicorn backend.main:app`) and Streamlit frontend (`streamlit run frontend/app.py`), capture fresh screenshots of the updated **DoomsDay GPT** UI (home screen, active chat with permanent memory panel, and mobile view), save them into `docs/` (`docs/home.jpg`, `docs/chat.jpg`, `docs/phone.jpg`, and update `docs/banner.jpg`), and verify all image links render properly in `readme.md`.

Execute these changes cleanly, verify there are no syntax or runtime errors, and summarize every modified file at the end.
