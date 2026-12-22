CHATGPT_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
}

/* App background - sleek Doomsday obsidian + deep Pakistan green glow */
.stApp {
    background:
        radial-gradient(ellipse 65% 45% at 75% 0%, rgba(16, 185, 129, 0.12), transparent 60%),
        radial-gradient(ellipse 50% 40% at 15% 100%, rgba(1, 65, 28, 0.28), transparent 60%),
        #090d0b;
    color: #eef5f1;
}

/* Keep Streamlit top bar minimal and dark */
header[data-testid="stHeader"] {
    background: rgba(9, 13, 11, 0.85);
    backdrop-filter: blur(12px);
    border-bottom: 1px solid rgba(52, 211, 153, 0.14);
}

/* Hide Streamlit decoration strip & footer */
div[data-testid="stDecoration"] {
    display: none;
}
footer {
    visibility: hidden;
}

/* Custom top navbar inside main area */
.pak-navbar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 0.65rem 1.1rem;
    margin-bottom: 1.5rem;
    border-radius: 14px;
    background: rgba(13, 21, 17, 0.82);
    border: 1px solid rgba(52, 211, 153, 0.20);
    backdrop-filter: blur(12px);
    box-shadow: 0 8px 28px rgba(0, 0, 0, 0.28);
}

.pak-navbar-left {
    display: flex;
    align-items: center;
    gap: 0.7rem;
}

.pak-navbar-logo {
    width: 34px;
    height: 34px;
    border-radius: 50%;
    object-fit: cover;
    border: 1.5px solid rgba(52, 211, 153, 0.55);
    box-shadow: 0 0 12px rgba(16, 185, 129, 0.28);
}

.pak-navbar-title {
    font-size: 1.05rem;
    font-weight: 700;
    letter-spacing: 0.02em;
    color: #f3faf6;
    line-height: 1.1;
}

.pak-navbar-sub {
    font-size: 0.72rem;
    color: #8ab39e;
    margin-top: 1px;
}

.pak-navbar-badge {
    font-size: 0.72rem;
    font-weight: 600;
    color: #6ee7b7;
    background: rgba(1, 65, 28, 0.45);
    border: 1px solid rgba(52, 211, 153, 0.35);
    padding: 0.28rem 0.68rem;
    border-radius: 999px;
    letter-spacing: 0.02em;
}

/* Sidebar styling */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #070b09 0%, #0b120e 100%);
    border-right: 1px solid rgba(52, 211, 153, 0.16);
    min-width: 265px;
}

section[data-testid="stSidebar"] > div {
    padding-top: 1.1rem;
}

.sidebar-brand-row {
    display: flex;
    align-items: center;
    gap: 0.7rem;
    padding: 0.25rem 0.25rem 0.9rem 0.25rem;
    margin-bottom: 0.85rem;
    border-bottom: 1px solid rgba(52, 211, 153, 0.16);
}

.sidebar-logo {
    width: 36px;
    height: 36px;
    border-radius: 50%;
    object-fit: cover;
    border: 1.5px solid rgba(52, 211, 153, 0.60);
    box-shadow: 0 0 14px rgba(16, 185, 129, 0.30);
    flex-shrink: 0;
}

.sidebar-brand-text {
    font-size: 1.18rem;
    font-weight: 700;
    letter-spacing: 0.03em;
    background: linear-gradient(90deg, #f3faf6 0%, #6ee7b7 70%, #10b981 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    line-height: 1.1;
}

.sidebar-brand-tag {
    font-size: 0.68rem;
    color: #7ea38f;
    letter-spacing: 0.04em;
    text-transform: uppercase;
    margin-top: 2px;
}

/* Sidebar buttons */
section[data-testid="stSidebar"] .stButton > button {
    width: 100%;
    text-align: left;
    justify-content: flex-start;
    border-radius: 10px;
    border: 1px solid transparent;
    background-color: transparent;
    color: #d4e3db;
    padding: 0.56rem 0.8rem;
    font-size: 0.88rem;
    font-weight: 400;
    transition: all 0.16s ease;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}

section[data-testid="stSidebar"] .stButton > button:hover {
    background: rgba(16, 185, 129, 0.10);
    border-color: rgba(52, 211, 153, 0.28);
    color: #ffffff;
}

/* New Chat primary button */
section[data-testid="stSidebar"] .stButton > button[kind="primary"] {
    background: linear-gradient(135deg, #01411c 0%, #065f46 100%);
    border: 1px solid rgba(52, 211, 153, 0.55);
    color: #f3faf6;
    font-weight: 600;
    justify-content: center;
    padding: 0.62rem 0.9rem;
    margin-bottom: 0.45rem;
    box-shadow: 0 4px 16px rgba(1, 65, 28, 0.45);
}

section[data-testid="stSidebar"] .stButton > button[kind="primary"]:hover {
    background: linear-gradient(135deg, #025726 0%, #047857 100%);
    border-color: #6ee7b7;
    box-shadow: 0 6px 20px rgba(16, 185, 129, 0.35);
}

/* Active chat item */
.active-chat-btn .stButton > button {
    background: linear-gradient(90deg, rgba(16, 185, 129, 0.20), rgba(1, 65, 28, 0.12)) !important;
    border: 1px solid rgba(52, 211, 153, 0.35) !important;
    border-left: 3px solid #34d399 !important;
    color: #ffffff !important;
    font-weight: 500 !important;
}

.sidebar-section-label {
    font-size: 0.68rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.1em;
    color: #6ee7b7;
    opacity: 0.78;
    margin: 1rem 0 0.4rem 0.35rem;
}

/* Main chat container width */
.main .block-container {
    max-width: 840px;
    padding-top: 1.1rem;
    padding-bottom: 6.5rem;
}

/* Welcome hero card */
.welcome-container {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    text-align: center;
    margin: 8vh auto 2rem auto;
    padding: 2.6rem 2rem;
    max-width: 600px;
    border-radius: 20px;
    background: linear-gradient(165deg, rgba(14, 24, 19, 0.85), rgba(8, 13, 10, 0.90));
    border: 1px solid rgba(52, 211, 153, 0.24);
    box-shadow: 0 20px 50px rgba(0, 0, 0, 0.38), 0 0 40px rgba(16, 185, 129, 0.08);
}

.welcome-logo {
    width: 78px;
    height: 78px;
    border-radius: 50%;
    object-fit: cover;
    margin-bottom: 1.15rem;
    border: 2px solid rgba(52, 211, 153, 0.65);
    box-shadow: 0 0 28px rgba(16, 185, 129, 0.36);
}

.welcome-title {
    font-size: 2rem;
    font-weight: 700;
    letter-spacing: -0.01em;
    background: linear-gradient(90deg, #ffffff 0%, #6ee7b7 60%, #10b981 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin-bottom: 0.55rem;
}

.welcome-subtitle {
    font-size: 0.95rem;
    color: #9ec0ae;
    max-width: 440px;
    line-height: 1.6;
}

/* Chat messages */
div[data-testid="stChatMessage"] {
    background: rgba(14, 22, 18, 0.72);
    border: 1px solid rgba(52, 211, 153, 0.14);
    padding: 0.95rem 1.15rem;
    border-radius: 16px;
    margin-bottom: 0.8rem;
}

div[data-testid="stChatMessage"]:has(div[data-testid="chatAvatarIcon-user"]) {
    background: linear-gradient(135deg, #01411c 0%, #0a3624 100%);
    border: 1px solid rgba(52, 211, 153, 0.42);
    box-shadow: 0 4px 16px rgba(1, 65, 28, 0.30);
    margin-left: auto;
    max-width: 82%;
    border-radius: 18px 18px 4px 18px;
}

div[data-testid="stChatMessage"] p {
    color: #eef5f1;
    font-size: 0.96rem;
    line-height: 1.62;
}

/* Round avatar images inside chat messages */
div[data-testid="stChatMessageAvatarCustom"] img,
div[data-testid="stChatMessage"] img {
    border-radius: 50%;
}

/* Bottom chat input container */
div[data-testid="stChatInput"] {
    background: rgba(13, 21, 17, 0.95);
    border: 1px solid rgba(52, 211, 153, 0.38);
    border-radius: 24px;
    max-width: 840px;
    margin: 0 auto;
    box-shadow: 0 8px 30px rgba(0, 0, 0, 0.42), 0 0 18px rgba(16, 185, 129, 0.12);
}

div[data-testid="stChatInput"]:focus-within {
    border-color: #34d399;
    box-shadow: 0 8px 30px rgba(0, 0, 0, 0.48), 0 0 24px rgba(52, 211, 153, 0.25);
}

div[data-testid="stChatInput"] textarea {
    color: #f3faf6;
    font-size: 0.95rem;
}

/* Memory expander styling */
div[data-testid="stExpander"] {
    background-color: rgba(12, 20, 16, 0.80);
    border: 1px solid rgba(52, 211, 153, 0.20);
    border-radius: 12px;
}

.memory-fact {
    font-size: 0.82rem;
    color: #c2ded0;
    padding: 0.35rem 0;
    border-bottom: 1px solid rgba(52, 211, 153, 0.12);
}
</style>
"""
