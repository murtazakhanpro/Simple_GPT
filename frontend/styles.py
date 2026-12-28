DOOM_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Plus+Jakarta+Sans:wght@500;600;700;800&display=swap');
@font-face { font-family: "Grenze Gotisch"; src: url("/app/static/fonts/GrenzeGotisch.ttf"); font-weight: 100 900; font-display: swap; }
@font-face { font-family: "Alegreya Sans"; src: url("/app/static/fonts/AlegreyaSans-Regular.ttf"); font-weight: 400; font-display: swap; }
@font-face { font-family: "Alegreya Sans"; src: url("/app/static/fonts/AlegreyaSans-Italic.ttf"); font-weight: 400; font-style: italic; font-display: swap; }
@font-face { font-family: "Alegreya Sans"; src: url("/app/static/fonts/AlegreyaSans-Medium.ttf"); font-weight: 500; font-display: swap; }
@font-face { font-family: "Alegreya Sans"; src: url("/app/static/fonts/AlegreyaSans-Bold.ttf"); font-weight: 700; font-display: swap; }

:root {
    --night: #060a08;
    --cloak-deep: #0b1b13;
    --cloak: #17492f;
    --arcane: #6dffab;
    --steel: #dfe8e1;
    --steel-dim: #a3b3a9;
    --gold: #d2ab55;
    --gold-line: rgba(210, 171, 85, 0.38);
    --display: "OpenAI Sans", "Plus Jakarta Sans", "Inter", -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
    --body: "OpenAI Sans", "Inter", "Plus Jakarta Sans", -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
}

/* Base */
.stApp { background: var(--night); color: var(--steel); }
.stApp, .stApp p, .stApp li, .stApp button, .stApp textarea, .stApp label { font-family: var(--body); }
.stApp ::selection { background: var(--cloak); color: #fff; }
header[data-testid="stHeader"] { background: transparent; }
footer { visibility: hidden; }
:focus-visible { outline: 2px solid var(--arcane) !important; outline-offset: 2px; }

/* Animated backdrop (stage.html) sits behind everything and takes no space */
.st-key-stage { position: absolute; height: 0; overflow: visible; }
.st-key-stage iframe {
    position: fixed; inset: 0; width: 100vw; height: 100vh;
    border: 0; z-index: 0; pointer-events: none;
}
[data-testid="stMainBlockContainer"] > div > *:not(.st-key-stage) { position: relative; z-index: 1; }
[data-testid="stBottom"] { z-index: 2; }

/* Sidebar */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0c1f16 0%, #07100c 55%, #060a08 100%);
    border-right: 1px solid var(--gold-line);
    z-index: 5;
}
.sidebar-brand {
    font-family: var(--display); font-size: 1.45rem; font-weight: 700; line-height: 1.1;
    letter-spacing: -0.02em;
    color: var(--steel); padding: 0 0.2rem 0.9rem;
    display: flex; align-items: center; gap: 0.65rem;
}
.sidebar-brand img { width: 2.4rem; height: 2.4rem; border-radius: 50%; box-shadow: 0 0 0 1px var(--gold-line); }
.sidebar-section-label { font-size: 0.95rem; font-weight: 500; color: var(--gold); margin: 0.9rem 0 0.75rem 0.75rem; }
section[data-testid="stSidebar"] hr { border-color: var(--gold-line); }

section[data-testid="stSidebar"] [data-testid="stVerticalBlock"] { gap: 0.4rem; }
section[data-testid="stSidebar"] .stButton > button {
    justify-content: flex-start; text-align: left;
    min-height: 2.6rem; padding: 0.45rem 0.75rem;
    border: 0; border-radius: 4px; background: transparent; color: var(--steel-dim);
    transition: background-color 0.15s ease, color 0.15s ease;
}
section[data-testid="stSidebar"] .stButton > button > div { min-width: 0; justify-content: flex-start; }
section[data-testid="stSidebar"] .stButton > button p {
    font-size: 1.02rem; white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
}
section[data-testid="stSidebar"] .stButton > button:hover { background: rgba(109, 255, 171, 0.08); color: var(--steel); }
section[data-testid="stSidebar"] .st-key-active_chat .stButton > button {
    background: var(--cloak); color: #fff; box-shadow: inset 0 0 0 1px rgba(109, 255, 171, 0.25);
}

/* Sidebar chat row delete button */
section[data-testid="stSidebar"] [class*="st-key-del_chat_wrap_"] .stButton > button {
    justify-content: center; text-align: center;
    min-height: 2.2rem; width: 2.2rem; padding: 0;
    border-radius: 4px; background: transparent;
    color: rgba(163, 179, 169, 0.58);
    border: 1px solid transparent;
    transition: background-color 0.15s ease, color 0.15s ease, border-color 0.15s ease;
}
section[data-testid="stSidebar"] [class*="st-key-del_chat_wrap_"] .stButton > button > div {
    justify-content: center;
}
section[data-testid="stSidebar"] [class*="st-key-del_chat_wrap_"] .stButton > button p {
    font-size: 0.85rem; line-height: 1;
}
section[data-testid="stSidebar"] [class*="st-key-del_chat_wrap_"] .stButton > button:hover {
    background: rgba(180, 58, 42, 0.22);
    border-color: rgba(255, 120, 102, 0.45);
    color: #ffb8ac;
}

/* New chat: a struck gold plate */
section[data-testid="stSidebar"] .st-key-new_chat_btn button {
    justify-content: center;
    background: linear-gradient(180deg, #ecca7c, #b98f3c);
    color: #1b1404; box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.45), 0 2px 10px rgba(0, 0, 0, 0.5);
}
section[data-testid="stSidebar"] .st-key-new_chat_btn button > div { justify-content: center; }
section[data-testid="stSidebar"] .st-key-new_chat_btn button p { font-weight: 700; }
section[data-testid="stSidebar"] .st-key-new_chat_btn button:hover {
    background: linear-gradient(180deg, #f6da97, #c99d47); color: #1b1404;
}

/* Permanent memory */
section[data-testid="stSidebar"] [data-testid="stExpander"] details {
    background: rgba(0, 0, 0, 0.25); border: 1px solid var(--gold-line); border-radius: 4px;
}
.memory-fact { font-size: 0.98rem; line-height: 1.4; color: var(--steel-dim); padding: 0.4rem 0; border-bottom: 1px solid rgba(210, 171, 85, 0.16); }
.memory-fact:last-child { border-bottom: 0; }

/* Mode badge (Guest vs Verified Account) */
.mode-badge {
    display: block; width: 100%; margin: 0 0 0.6rem; padding: 0.35rem 0.65rem;
    border-radius: 4px; font-size: 0.8rem; font-weight: 600; letter-spacing: 0.02em;
    text-align: center;
}
.mode-badge--guest {
    background: rgba(210, 171, 85, 0.12); color: var(--gold);
    border: 1px solid var(--gold-line);
}
.mode-badge--account {
    background: rgba(109, 255, 171, 0.12); color: var(--arcane);
    border: 1px solid rgba(109, 255, 171, 0.38);
}

/* API Key Settings badge */
.api-key-badge {
    display: inline-block; margin-top: 0.35rem; padding: 0.22rem 0.6rem;
    border-radius: 999px; font-size: 0.78rem; font-weight: 600; letter-spacing: 0.02em;
}
.api-key-badge--custom {
    background: rgba(109, 255, 171, 0.12); color: var(--arcane);
    border: 1px solid rgba(109, 255, 171, 0.38);
}
.api-key-badge--default {
    background: rgba(210, 171, 85, 0.12); color: var(--gold);
    border: 1px solid var(--gold-line);
}

/* Welcome */
[data-testid="stMainBlockContainer"] { max-width: 820px; padding-top: 3.5rem; padding-bottom: 7rem; }
[data-testid="stMainBlockContainer"]:has(.welcome-container) { max-width: 1320px; padding-bottom: 1rem; }
.welcome-container { display: flex; flex-direction: column; justify-content: center; min-height: calc(100vh - 15rem); max-width: 27rem; }
.stApp .welcome-title {
    font-family: var(--display); font-weight: 700; font-size: clamp(2.8rem, 4.3vw, 5rem); line-height: 1.02;
    letter-spacing: -0.03em;
    background: linear-gradient(176deg, #f6fbf7 12%, #9fb0a6 48%, #e4ece7 56%, #5d6f65 96%);
    -webkit-background-clip: text; background-clip: text; color: transparent;
    padding-bottom: 0.12em; text-wrap: balance;
}
.welcome-subtitle { font-size: 1.2rem; line-height: 1.5; color: #c3d0c8; max-width: 23rem; margin-top: 0.9rem; text-shadow: 0 1px 8px #000; text-wrap: pretty; }

/* Messages */
div[data-testid="stChatMessage"] { background: transparent; padding: 0.9rem 0; gap: 0.9rem; }
div[data-testid="stChatMessage"] p, div[data-testid="stChatMessage"] li { color: var(--steel); font-size: 1.12rem; line-height: 1.6; }
div[data-testid="stChatMessage"] :is(h1, h2, h3) { font-family: var(--display); font-weight: 600; color: #f1f6f2; }
div[data-testid="stChatMessage"] a { color: var(--arcane); }
div[data-testid="stChatMessage"] img[data-testid^="stChatMessageAvatar"], div[data-testid="stChatMessage"] > img { width: 2.25rem; height: 2.25rem; border-radius: 6px; }
div[data-testid="stChatMessage"] pre { background: rgba(3, 7, 5, 0.88); border: 1px solid rgba(163, 179, 169, 0.2); border-radius: 4px; }
[class*="st-key-assistant_"] div[data-testid="stChatMessage"] {
    background: rgba(6, 11, 8, 0.8); padding: 1rem 1.1rem; border-radius: 6px;
}
[class*="st-key-user_"] div[data-testid="stChatMessage"] {
    width: fit-content; max-width: 85%; margin-left: auto; padding: 0.75rem 1.1rem; border-radius: 6px;
    background: linear-gradient(180deg, #1b5236, #123a26); border: 1px solid var(--gold-line);
}
[class*="st-key-user_"] div[data-testid="stChatMessage"] p { color: #f2f8f4; }

/* Thinking */
[data-testid="stSpinner"] p { color: var(--arcane) !important; font-style: italic; }
[data-testid="stSpinner"] i { border-color: var(--arcane) rgba(109, 255, 171, 0.2) rgba(109, 255, 171, 0.2) !important; }

/* Input */
[data-testid="stBottom"], [data-testid="stBottom"] > div { background: transparent !important; }
[data-testid="stBottomBlockContainer"] { max-width: 820px; padding-bottom: 1.6rem; }
.stApp:has(.welcome-container) [data-testid="stBottomBlockContainer"] { max-width: 1320px; }
.stApp:has(.welcome-container) [data-testid="stChatInput"] { max-width: 34rem; }
div[data-testid="stChatInput"] { border-radius: 6px; background: transparent; }
div[data-testid="stChatInput"] > div {
    background: rgba(8, 17, 12, 0.94); border: 1px solid var(--gold-line); border-radius: 6px;
    box-shadow: 0 8px 28px rgba(0, 0, 0, 0.55); transition: border-color 0.2s ease, box-shadow 0.2s ease;
}
div[data-testid="stChatInput"] > div:focus-within { border-color: var(--arcane); box-shadow: 0 0 22px rgba(109, 255, 171, 0.18); }
div[data-testid="stChatInput"] textarea { color: var(--steel); font-size: 1.1rem; outline: none !important; }
div[data-testid="stChatInput"] textarea::placeholder { color: #93a69b; }
div[data-testid="stChatInput"] button:not(:disabled) { background: var(--gold); color: #1b1404; border-radius: 4px; }

[data-testid="stAlert"] > div { background: rgba(58, 17, 10, 0.94); color: #ffd9c8; border-radius: 6px; }

@media (max-width: 760px) {
    .welcome-container { justify-content: flex-end; min-height: calc(100vh - 13rem); }
    [data-testid="stMainBlockContainer"] { padding-left: 1rem; padding-right: 1rem; }
    .welcome-subtitle { font-size: 1.08rem; margin-top: 0.4rem; }
}
@media (prefers-reduced-motion: reduce) { .stApp * { transition: none !important; } }
</style>
"""
