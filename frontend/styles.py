CHATGPT_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600;700&family=Orbitron:wght@500;600;700;800&display=swap');

:root {
    --bg-void: #050705;
    --glass-surface: rgba(10, 16, 12, 0.58);
    --bio-green: #00FF66;
    --bio-green-glow: 0 0 14px rgba(0, 255, 102, 0.35);
    --hazard-yellow: #FFD60A;
    --hazard-yellow-glow: 0 0 12px rgba(255, 214, 10, 0.3);
    --text-primary: #E6F4EA;
    --text-muted: #8FA898;
}

html, body, [class*="css"] {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
    color: var(--text-primary);
}

/* 1. Void Black Background + Toxic Ambient Light + Faint Tactical Grid */
.stApp {
    background-color: #050705;
    background-image:
        radial-gradient(circle at 50% 0%, rgba(0, 255, 102, 0.08), transparent 60%),
        radial-gradient(circle at 85% 90%, rgba(255, 214, 10, 0.04), transparent 45%),
        linear-gradient(rgba(0, 255, 102, 0.03) 1px, transparent 1px),
        linear-gradient(90deg, rgba(0, 255, 102, 0.03) 1px, transparent 1px);
    background-size: 100% 100%, 100% 100%, 38px 38px, 38px 38px;
    background-attachment: fixed;
    color: var(--text-primary);
}

/* Minimal translucent Streamlit top bar */
header[data-testid="stHeader"] {
    background: rgba(5, 7, 5, 0.72);
    backdrop-filter: blur(16px);
    -webkit-backdrop-filter: blur(16px);
    border-bottom: 1px solid rgba(0, 255, 102, 0.14);
}

div[data-testid="stDecoration"] {
    display: none;
}

footer {
    visibility: hidden;
}

/* 2. Floating Glassmorphic Top Menu */
@keyframes doomPulse {
    0%, 100% {
        opacity: 1;
        box-shadow: 0 0 8px #00FF66, 0 0 14px rgba(0, 255, 102, 0.55);
        transform: scale(1);
    }
    50% {
        opacity: 0.55;
        box-shadow: 0 0 4px #00FF66;
        transform: scale(0.88);
    }
}

.doom-navbar {
    position: sticky;
    top: 0.5rem;
    z-index: 99;
    display: flex;
    align-items: center;
    justify-content: space-between;
    flex-wrap: wrap;
    gap: 0.75rem;
    padding: 0.65rem 1.1rem;
    margin-bottom: 1.5rem;
    background: rgba(12, 18, 14, 0.55);
    backdrop-filter: blur(18px);
    -webkit-backdrop-filter: blur(18px);
    border: 1px solid rgba(255, 214, 10, 0.28);
    border-radius: 14px;
    box-shadow: 0 10px 30px rgba(0, 0, 0, 0.45), inset 0 1px 0 rgba(0, 255, 102, 0.10);
}

.doom-navbar-left {
    display: flex;
    align-items: center;
    gap: 0.75rem;
}

.doom-navbar-logo {
    width: 36px;
    height: 36px;
    border-radius: 50%;
    object-fit: cover;
    border: 2px solid #00FF66;
    box-shadow: 0 0 14px rgba(0, 255, 102, 0.45);
    flex-shrink: 0;
}

.doom-navbar-title {
    font-family: 'Orbitron', 'JetBrains Mono', monospace;
    font-size: 0.98rem;
    font-weight: 700;
    letter-spacing: 0.08em;
    color: #00FF66;
    text-shadow: 0 0 12px rgba(0, 255, 102, 0.35);
    line-height: 1.15;
}

.doom-navbar-sub {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.66rem;
    color: #8FA898;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    margin-top: 2px;
}

.doom-navbar-pills {
    display: flex;
    align-items: center;
    flex-wrap: wrap;
    gap: 0.5rem;
}

.doom-pill {
    display: inline-flex;
    align-items: center;
    gap: 0.45rem;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.68rem;
    font-weight: 600;
    letter-spacing: 0.08em;
    color: #E6F4EA;
    background: rgba(10, 16, 12, 0.58);
    backdrop-filter: blur(12px);
    -webkit-backdrop-filter: blur(12px);
    border: 1px solid rgba(0, 255, 102, 0.30);
    border-radius: 999px;
    padding: 0.32rem 0.72rem;
    transition: all 0.2s ease;
    cursor: default;
}

.doom-pill:hover {
    border-color: #FFD60A;
    color: #FFD60A;
    box-shadow: 0 0 12px rgba(255, 214, 10, 0.30);
}

.doom-pill-status {
    color: #00FF66;
    border-color: rgba(0, 255, 102, 0.45);
    box-shadow: 0 0 10px rgba(0, 255, 102, 0.16);
}

.doom-status-dot {
    width: 7px;
    height: 7px;
    border-radius: 50%;
    background-color: #00FF66;
    animation: doomPulse 1.8s infinite ease-in-out;
    display: inline-block;
}

/* 3. Glass Sidebar */
section[data-testid="stSidebar"] {
    background: rgba(7, 11, 8, 0.72);
    backdrop-filter: blur(18px);
    -webkit-backdrop-filter: blur(18px);
    border-right: 1px solid rgba(0, 255, 102, 0.22);
    box-shadow: inset -1px 0 22px rgba(0, 255, 102, 0.05);
    min-width: 270px;
}

section[data-testid="stSidebar"] > div {
    padding-top: 1.05rem;
}

.sidebar-brand-row {
    display: flex;
    align-items: center;
    gap: 0.7rem;
    padding: 0.25rem 0.25rem 0.9rem 0.25rem;
    margin-bottom: 0.95rem;
    border-bottom: 1px solid rgba(255, 214, 10, 0.24);
}

.sidebar-logo {
    width: 38px;
    height: 38px;
    border-radius: 50%;
    object-fit: cover;
    border: 2px solid #00FF66;
    box-shadow: 0 0 14px rgba(0, 255, 102, 0.42);
    flex-shrink: 0;
}

.sidebar-brand-text {
    font-family: 'Orbitron', 'JetBrains Mono', monospace;
    font-size: 1.08rem;
    font-weight: 700;
    letter-spacing: 0.08em;
    color: #00FF66;
    text-shadow: 0 0 12px rgba(0, 255, 102, 0.35);
    line-height: 1.1;
}

.sidebar-brand-tag {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.64rem;
    color: #FFD60A;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    margin-top: 3px;
}

/* "+ New Chat" Primary Button */
section[data-testid="stSidebar"] .stButton > button[kind="primary"] {
    font-family: 'Orbitron', 'JetBrains Mono', monospace;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    font-size: 0.78rem;
    font-weight: 700;
    justify-content: center;
    background: rgba(10, 16, 12, 0.62);
    backdrop-filter: blur(12px);
    -webkit-backdrop-filter: blur(12px);
    border: 1px solid #FFD60A;
    color: #00FF66;
    border-radius: 10px;
    padding: 0.65rem 0.9rem;
    margin-bottom: 0.55rem;
    box-shadow: 0 0 12px rgba(255, 214, 10, 0.18);
    transition: all 0.2s ease;
}

section[data-testid="stSidebar"] .stButton > button[kind="primary"]:hover {
    background: rgba(0, 255, 102, 0.12);
    border-color: #00FF66;
    color: #FFD60A;
    box-shadow: 0 0 16px rgba(0, 255, 102, 0.38), 0 0 10px rgba(255, 214, 10, 0.30);
}

/* Chat History Glass Pills */
section[data-testid="stSidebar"] .stButton > button {
    width: 100%;
    text-align: left;
    justify-content: flex-start;
    border-radius: 10px;
    background: rgba(255, 255, 255, 0.03);
    border: 1px solid rgba(0, 255, 102, 0.12);
    color: #E6F4EA;
    padding: 0.55rem 0.78rem;
    font-size: 0.87rem;
    font-weight: 400;
    transition: all 0.18s ease;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}

section[data-testid="stSidebar"] .stButton > button:hover {
    background: rgba(0, 255, 102, 0.08);
    border-color: rgba(255, 214, 10, 0.45);
    color: #FFFFFF;
}

/* Active Chat Highlight */
.active-chat-btn .stButton > button {
    background: rgba(0, 255, 102, 0.10) !important;
    border: 1px solid rgba(0, 255, 102, 0.32) !important;
    border-left: 3px solid #FFD60A !important;
    color: #FFFFFF !important;
    font-weight: 500 !important;
    box-shadow: 0 0 12px rgba(0, 255, 102, 0.14) !important;
}

.sidebar-section-label {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.66rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.12em;
    color: #FFD60A;
    opacity: 0.88;
    margin: 1rem 0 0.42rem 0.3rem;
}

/* Permanent Memory Tactical Glass Vault */
div[data-testid="stExpander"] {
    background: rgba(10, 16, 12, 0.58);
    backdrop-filter: blur(14px);
    -webkit-backdrop-filter: blur(14px);
    border: 1px solid rgba(255, 214, 10, 0.35);
    border-radius: 12px;
    box-shadow: 0 0 14px rgba(255, 214, 10, 0.08);
}

div[data-testid="stExpander"] summary {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.78rem;
    font-weight: 600;
    letter-spacing: 0.05em;
    color: #FFD60A;
}

.memory-fact {
    font-size: 0.81rem;
    color: #E6F4EA;
    padding: 0.36rem 0.1rem;
    border-bottom: 1px solid rgba(0, 255, 102, 0.14);
}

/* Main Content Container */
.main .block-container {
    max-width: 860px;
    padding-top: 1rem;
    padding-bottom: 6.5rem;
}

/* 4. Welcome Screen Card */
.welcome-container {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    text-align: center;
    margin: 6vh auto 2rem auto;
    padding: 2.6rem 2rem;
    max-width: 620px;
    background: rgba(10, 16, 12, 0.58);
    backdrop-filter: blur(16px);
    -webkit-backdrop-filter: blur(16px);
    border: 1px solid rgba(0, 255, 102, 0.30);
    border-top: 2px solid #FFD60A;
    border-radius: 18px;
    box-shadow: 0 18px 46px rgba(0, 0, 0, 0.55), 0 0 28px rgba(0, 255, 102, 0.12);
}

.welcome-logo {
    width: 84px;
    height: 84px;
    border-radius: 50%;
    object-fit: cover;
    margin-bottom: 1.15rem;
    border: 2px solid #00FF66;
    box-shadow: 0 0 20px rgba(0, 255, 102, 0.45);
}

.welcome-title {
    font-family: 'Orbitron', 'JetBrains Mono', monospace;
    font-size: 1.85rem;
    font-weight: 700;
    letter-spacing: 0.08em;
    color: #00FF66;
    text-shadow: 0 0 14px rgba(0, 255, 102, 0.35);
    margin-bottom: 0.45rem;
}

.welcome-tagline {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.74rem;
    font-weight: 600;
    letter-spacing: 0.14em;
    text-transform: uppercase;
    color: #FFD60A;
    text-shadow: 0 0 10px rgba(255, 214, 10, 0.25);
    margin-bottom: 0.9rem;
}

.welcome-subtitle {
    font-family: 'Inter', sans-serif;
    font-size: 0.94rem;
    color: #8FA898;
    max-width: 450px;
    line-height: 1.62;
}

/* 5. Chat Message Cards */
/* Assistant Message Card (default) */
div[data-testid="stChatMessage"] {
    background: rgba(10, 22, 14, 0.62);
    backdrop-filter: blur(12px);
    -webkit-backdrop-filter: blur(12px);
    border: 1px solid rgba(0, 255, 102, 0.35);
    border-left: 3px solid #00FF66;
    padding: 0.95rem 1.15rem;
    border-radius: 14px;
    margin-bottom: 0.85rem;
    box-shadow: 0 8px 24px rgba(0, 0, 0, 0.35);
}

/* Assistant Avatar Ring (Bio-Green) */
div[data-testid="stChatMessage"] div[data-testid="stChatMessageAvatarCustom"] img,
div[data-testid="stChatMessage"] img {
    border-radius: 50%;
    border: 2px solid #00FF66;
    box-shadow: 0 0 10px rgba(0, 255, 102, 0.40);
}

/* User Message Card */
div[data-testid="stChatMessage"]:has(div[data-testid="chatAvatarIcon-user"]) {
    background: rgba(22, 20, 9, 0.58);
    backdrop-filter: blur(12px);
    -webkit-backdrop-filter: blur(12px);
    border: 1px solid rgba(255, 214, 10, 0.35);
    border-left: 3px solid #FFD60A;
    margin-left: auto;
    max-width: 84%;
    border-radius: 14px;
    box-shadow: 0 8px 24px rgba(0, 0, 0, 0.35), 0 0 12px rgba(255, 214, 10, 0.08);
}

/* User Avatar Ring (Hazard Yellow) */
div[data-testid="chatAvatarIcon-user"] {
    background: rgba(255, 214, 10, 0.16) !important;
    color: #FFD60A !important;
    border: 2px solid #FFD60A !important;
    border-radius: 50% !important;
    box-shadow: 0 0 12px rgba(255, 214, 10, 0.35) !important;
}

div[data-testid="stChatMessage"] p {
    font-family: 'Inter', sans-serif;
    color: #E6F4EA;
    font-size: 0.96rem;
    line-height: 1.64;
}

div[data-testid="stChatMessage"] code {
    font-family: 'JetBrains Mono', monospace;
    color: #00FF66;
    background: rgba(0, 255, 102, 0.08);
    border: 1px solid rgba(0, 255, 102, 0.20);
    border-radius: 5px;
    padding: 0.1rem 0.35rem;
}

/* 6. Floating Frosted Glass Chat Input Capsule */
div[data-testid="stChatInput"] {
    background: rgba(10, 15, 12, 0.78);
    backdrop-filter: blur(18px);
    -webkit-backdrop-filter: blur(18px);
    border: 1px solid rgba(255, 214, 10, 0.45);
    border-radius: 999px;
    max-width: 860px;
    margin: 0 auto;
    box-shadow: 0 10px 34px rgba(0, 0, 0, 0.52), 0 0 14px rgba(255, 214, 10, 0.14);
    transition: border-color 0.2s ease, box-shadow 0.2s ease;
}

div[data-testid="stChatInput"]:focus-within {
    border-color: #00FF66;
    box-shadow: 0 10px 34px rgba(0, 0, 0, 0.58), 0 0 18px rgba(0, 255, 102, 0.35);
}

div[data-testid="stChatInput"] textarea {
    font-family: 'Inter', sans-serif;
    color: #E6F4EA;
    font-size: 0.95rem;
}

div[data-testid="stChatInput"] textarea::placeholder {
    color: #8FA898;
}

/* Send button in Hazard Yellow with Void Black arrow icon */
div[data-testid="stChatInput"] button[data-testid="stChatInputSubmitButton"] {
    background-color: #FFD60A !important;
    color: #050705 !important;
    border: none !important;
    border-radius: 50% !important;
    box-shadow: 0 0 12px rgba(255, 214, 10, 0.35) !important;
    transition: all 0.18s ease !important;
}

div[data-testid="stChatInput"] button[data-testid="stChatInputSubmitButton"]:hover {
    background-color: #00FF66 !important;
    color: #050705 !important;
    box-shadow: 0 0 16px rgba(0, 255, 102, 0.45) !important;
}

div[data-testid="stChatInput"] button[data-testid="stChatInputSubmitButton"] svg {
    fill: #050705 !important;
    color: #050705 !important;
    stroke: #050705 !important;
}

/* Subtle horizontal divider inside sidebar */
section[data-testid="stSidebar"] hr {
    border-color: rgba(0, 255, 102, 0.18);
}
</style>
"""
