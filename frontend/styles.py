CHATGPT_CSS = """
<style>
/* Global app background */
.stApp {
    background-color: #212121;
    color: #ececec;
}

/* Header transparency */
header[data-testid="stHeader"] {
    background-color: #212121;
    border-bottom: 1px solid rgba(255, 255, 255, 0.06);
}

/* Sidebar styling */
section[data-testid="stSidebar"] {
    background-color: #171717;
    border-right: 1px solid rgba(255, 255, 255, 0.08);
    min-width: 260px;
}

section[data-testid="stSidebar"] .stButton > button {
    width: 100%;
    text-align: left;
    justify-content: flex-start;
    border-radius: 10px;
    border: 1px solid transparent;
    background-color: transparent;
    color: #ececec;
    padding: 0.55rem 0.75rem;
    font-size: 0.9rem;
    font-weight: 400;
    transition: background-color 0.15s ease, border-color 0.15s ease;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}

section[data-testid="stSidebar"] .stButton > button:hover {
    background-color: #262626;
    border-color: rgba(255, 255, 255, 0.08);
}

/* Primary button (New Chat) */
section[data-testid="stSidebar"] .stButton > button[kind="primary"] {
    background-color: #2f2f2f;
    border: 1px solid rgba(255, 255, 255, 0.14);
    font-weight: 500;
    justify-content: center;
    margin-bottom: 0.5rem;
}

section[data-testid="stSidebar"] .stButton > button[kind="primary"]:hover {
    background-color: #3a3a3a;
}

/* Active chat button inside sidebar */
.active-chat-btn .stButton > button {
    background-color: #2a2a2a !important;
    border-color: rgba(255, 255, 255, 0.12) !important;
    font-weight: 500 !important;
}

.sidebar-brand {
    font-size: 1.05rem;
    font-weight: 600;
    color: #ffffff;
    letter-spacing: -0.01em;
    padding: 0.25rem 0.2rem 0.75rem 0.2rem;
}

.sidebar-section-label {
    font-size: 0.72rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    color: #8e8e8e;
    margin: 0.9rem 0 0.4rem 0.35rem;
}

/* Main chat container width */
.main .block-container {
    max-width: 820px;
    padding-top: 2rem;
    padding-bottom: 6rem;
}

/* Empty state welcome screen */
.welcome-container {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    text-align: center;
    margin-top: 16vh;
    padding: 1.5rem;
}

.welcome-title {
    font-size: 2rem;
    font-weight: 600;
    color: #ececec;
    margin-bottom: 0.5rem;
}

.welcome-subtitle {
    font-size: 0.98rem;
    color: #a0a0a0;
    max-width: 460px;
}

/* Chat messages */
div[data-testid="stChatMessage"] {
    background-color: transparent;
    padding: 0.9rem 0.5rem;
    border-radius: 12px;
}

div[data-testid="stChatMessage"]:has(div[data-testid="chatAvatarIcon-user"]) {
    background-color: #2f2f2f;
    padding: 0.9rem 1.1rem;
    margin-left: auto;
    margin-bottom: 0.75rem;
    max-width: 85%;
    border-radius: 18px;
}

div[data-testid="stChatMessage"] p {
    color: #ececec;
    font-size: 0.97rem;
    line-height: 1.6;
}

/* Bottom chat input */
div[data-testid="stChatInput"] {
    background-color: #2f2f2f;
    border: 1px solid rgba(255, 255, 255, 0.12);
    border-radius: 24px;
    max-width: 820px;
    margin: 0 auto;
}

div[data-testid="stChatInput"] textarea {
    color: #ececec;
}

/* Hide Streamlit footer */
footer {
    visibility: hidden;
}

/* Memory expander styling */
.memory-fact {
    font-size: 0.82rem;
    color: #c9c9c9;
    padding: 0.25rem 0;
    border-bottom: 1px solid rgba(255, 255, 255, 0.06);
}
</style>
"""
