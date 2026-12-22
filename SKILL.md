# SKILL: Doomsday Tactical Glassmorphism UI for Pak GPT

## 1. Project Architecture & Strict File Scope
- **Target Files ONLY:** Modify **ONLY** `frontend/styles.py` and `frontend/app.py` (keep `pak_flag_logo.png` asset usage intact).
- **Protected Directories (DO NOT TOUCH):** Do **NOT** modify anything inside `backend/`, `config/`, `database/`, `graph/`, `llm/`, or `memory/`. All FastAPI endpoints, LangGraph flows, SQLite (`chat.db`) persistence, Groq LLM logic, and Permanent Memory functions must remain 100% unchanged.

## 2. Exact Doomsday Color System (`frontend/styles.py`)
Replace the current `#01411c` obsidian emerald palette with this **Doomsday Bio-Hazard / Tactical** palette:
- **Void Black Background (`.stApp`):** `#050705` with subtle radial toxic green ambient lighting (`radial-gradient(circle at 50% 0%, rgba(0, 255, 102, 0.08), transparent 60%)`) and a faint tactical grid overlay.
- **Glassmorphism Surface:** `rgba(10, 16, 12, 0.58)` with `backdrop-filter: blur(16px)` and `-webkit-backdrop-filter: blur(16px)`.
- **Toxic Bio-Green (Primary Neon / AI Brand / Online Status):** `#00FF66` (Glow: `0 0 14px rgba(0, 255, 102, 0.35)`).
- **Hazard Warning Yellow (Secondary Accent / Borders / User Highlights):** `#FFD60A` (Glow: `0 0 12px rgba(255, 214, 10, 0.3)`).
- **Text Primary:** `#E6F4EA`
- **Text Secondary / Muted:** `#8FA898`

## 3. Floating Glassmorphic Top Menu (`frontend/app.py` + `frontend/styles.py`)
Add a sticky/floating **Glass-Type Tactical Header Menu** at the top of the main view inside `frontend/app.py` (rendered via `st.markdown` HTML/CSS so it doesn't break Streamlit layout):
- **Glass Container:** `background: rgba(12, 18, 14, 0.55); backdrop-filter: blur(18px); border: 1px solid rgba(255, 214, 10, 0.28); border-radius: 14px;`
- **Left Slot:** Glowing circular `pak_flag_logo.png` + `PAK GPT // DOOMSDAY CORE` title in `#00FF66`.
- **Center/Right Glass Nav Pills:** Translucent glass pills (`CHAT TERMINAL`, `MEMORY BANK`, `SYSTEM: ONLINE`) with hover borders shifting from `rgba(0, 255, 102, 0.3)` to `#FFD60A` and a pulsing `#00FF66` status dot.

## 4. Component Styling Rules (`frontend/styles.py`)
1. **Glass Sidebar (`[data-testid="stSidebar"]`):**
   - Frosted dark glass (`rgba(7, 11, 8, 0.72)`, `backdrop-filter: blur(18px)`) with a `1px solid rgba(0, 255, 102, 0.22)` right border.
   - **"+ New Chat" Button:** Translucent dark glass button with a `#FFD60A` border, `#00FF66` uppercase bold text, and glowing green/yellow hover transition.
   - **Chat History Items:** Glass pills (`rgba(255, 255, 255, 0.03)`), active chat highlighted with a `3px solid #FFD60A` left border and `rgba(0, 255, 102, 0.1)` fill.
   - **Permanent Memory Expander:** Styled as a tactical glass vault box (`border: 1px solid rgba(255, 214, 10, 0.35)`).

2. **Welcome Screen & Chat Bubbles:**
   - **Welcome Card:** Frosted glass card centered in the main area featuring the glowing circular `pak_flag_logo.png` (`box-shadow: 0 0 20px rgba(0, 255, 102, 0.45)`), `#00FF66` heading, and `#FFD60A` tactical tagline.
   - **Assistant Message Card:** Frosted glass (`rgba(10, 22, 14, 0.62)`), `backdrop-filter: blur(12px)`, `1px solid rgba(0, 255, 102, 0.35)`, left accent bar `3px solid #00FF66`, circular green-ringed `pak_flag_logo.png` avatar.
   - **User Message Card:** Frosted glass (`rgba(22, 20, 9, 0.58)`), `backdrop-filter: blur(12px)`, `1px solid rgba(255, 214, 10, 0.35)`, left accent bar `3px solid #FFD60A`, circular yellow-ringed user avatar.

3. **Bottom Chat Input (`[data-testid="stChatInput"]`):**
   - Floating frosted glass capsule (`rgba(10, 15, 12, 0.78)`, `backdrop-filter: blur(18px)`).
   - Default border `1px solid rgba(255, 214, 10, 0.45)`, focus border `#00FF66` with outer neon glow.
   - Send button styled in `#FFD60A` with `#050705` black arrow icon.

## 5. Typography
- Load `'Orbitron'` (or `'JetBrains Mono'`) for headings, badges, and the glass menu bar, paired with `'Inter'` for clean Urdu/English chat readability.
