import base64
from io import BytesIO
from pathlib import Path

import streamlit as st
from PIL import Image

from api_client import APIClientError, ChatAPIClient
from styles import CHATGPT_CSS

LOGO_PATH = Path(__file__).resolve().parent.parent / "pak_flag_logo.png"


@st.cache_data
def _load_logo_assets() -> tuple[bytes | None, str | None]:
    if not LOGO_PATH.exists():
        return None, None
    img = Image.open(LOGO_PATH).convert("RGBA")
    buffer = BytesIO()
    img.save(buffer, format="PNG")
    png_bytes = buffer.getvalue()
    data_uri = f"data:image/png;base64,{base64.b64encode(png_bytes).decode('ascii')}"
    return png_bytes, data_uri


logo_bytes, logo_data_uri = _load_logo_assets()

st.set_page_config(
    page_title="Pak GPT // Doomsday Core",
    page_icon=Image.open(BytesIO(logo_bytes)) if logo_bytes else "🇵🇰",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(CHATGPT_CSS, unsafe_allow_html=True)

api = ChatAPIClient()


def _init_state() -> None:
    if "active_chat_id" not in st.session_state:
        st.session_state.active_chat_id = None
    if "chats" not in st.session_state:
        st.session_state.chats = []
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "error_message" not in st.session_state:
        st.session_state.error_message = None


def _refresh_chats() -> None:
    try:
        st.session_state.chats = api.list_chats()
        st.session_state.error_message = None
    except APIClientError as exc:
        st.session_state.error_message = str(exc)


def _select_chat(chat_id: str) -> None:
    st.session_state.active_chat_id = chat_id
    try:
        st.session_state.messages = api.get_messages(chat_id)
        st.session_state.error_message = None
    except APIClientError as exc:
        st.session_state.messages = []
        st.session_state.error_message = str(exc)


def _create_new_chat() -> dict | None:
    try:
        new_chat = api.create_chat()
        st.session_state.active_chat_id = new_chat["chat_id"]
        st.session_state.messages = []
        st.session_state.error_message = None
        _refresh_chats()
        return new_chat
    except APIClientError as exc:
        st.session_state.error_message = str(exc)
        return None


_init_state()
_refresh_chats()

if st.session_state.active_chat_id and not any(
    chat["chat_id"] == st.session_state.active_chat_id for chat in st.session_state.chats
):
    st.session_state.active_chat_id = None
    st.session_state.messages = []

if st.session_state.active_chat_id and not st.session_state.messages:
    try:
        st.session_state.messages = api.get_messages(st.session_state.active_chat_id)
    except APIClientError:
        pass

# --- Glass Sidebar ---
with st.sidebar:
    sidebar_logo_html = (
        f'<img src="{logo_data_uri}" class="sidebar-logo" alt="Pak GPT Logo" />'
        if logo_data_uri
        else ""
    )
    st.markdown(
        f"""
        <div class="sidebar-brand-row">
            {sidebar_logo_html}
            <div>
                <div class="sidebar-brand-text">PAK GPT</div>
                <div class="sidebar-brand-tag">Doomsday Core</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if st.button("+ New Chat", type="primary", key="new_chat_btn", use_container_width=True):
        _create_new_chat()
        st.rerun()

    st.markdown('<div class="sidebar-section-label">Mission Logs</div>', unsafe_allow_html=True)

    if not st.session_state.chats:
        st.caption("No conversations yet.")
    else:
        for chat in st.session_state.chats:
            chat_id = chat["chat_id"]
            title = chat.get("title") or "New Chat"
            is_active = chat_id == st.session_state.active_chat_id

            container = st.container()
            if is_active:
                container.markdown('<div class="active-chat-btn">', unsafe_allow_html=True)
            if container.button(title, key=f"chat_{chat_id}", use_container_width=True):
                if not is_active:
                    _select_chat(chat_id)
                    st.rerun()
            if is_active:
                container.markdown("</div>", unsafe_allow_html=True)

    st.markdown("---")
    with st.expander("MEMORY BANK // VAULT", expanded=False):
        try:
            memory_data = api.get_memory()
            facts = memory_data.get("memories", [])
            if not facts:
                st.caption("No saved facts yet.")
            else:
                for item in facts:
                    st.markdown(
                        f'<div class="memory-fact">▸ {item["fact"]}</div>',
                        unsafe_allow_html=True,
                    )
        except APIClientError as exc:
            st.caption(f"Unavailable: {exc}")

# --- Floating Glassmorphic Top Menu ---
navbar_logo_html = (
    f'<img src="{logo_data_uri}" class="doom-navbar-logo" alt="Pak GPT Logo" />'
    if logo_data_uri
    else ""
)
st.markdown(
    f"""
    <div class="doom-navbar">
        <div class="doom-navbar-left">
            {navbar_logo_html}
            <div>
                <div class="doom-navbar-title">PAK GPT // DOOMSDAY CORE</div>
                <div class="doom-navbar-sub">Tactical Neural Interface</div>
            </div>
        </div>
        <div class="doom-navbar-pills">
            <span class="doom-pill">CHAT TERMINAL</span>
            <span class="doom-pill">MEMORY BANK</span>
            <span class="doom-pill doom-pill-status">
                <span class="doom-status-dot"></span>
                SYSTEM: ONLINE
            </span>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# --- Main Chat Area ---
if st.session_state.error_message:
    st.error(st.session_state.error_message)

if not st.session_state.messages:
    welcome_logo_html = (
        f'<img src="{logo_data_uri}" class="welcome-logo" alt="Pak GPT Logo" />'
        if logo_data_uri
        else ""
    )
    st.markdown(
        f"""
        <div class="welcome-container">
            {welcome_logo_html}
            <div class="welcome-title">PAK GPT</div>
            <div class="welcome-tagline">DOOMSDAY CORE // TACTICAL AI READY</div>
            <div class="welcome-subtitle">
                Start a conversation below. Each chat keeps its own isolated context, and key facts about you are preserved permanently across sessions.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
else:
    for msg in st.session_state.messages:
        role = msg.get("role", "assistant")
        avatar = (
            Image.open(BytesIO(logo_bytes))
            if (role == "assistant" and logo_bytes)
            else None
        )
        with st.chat_message(role, avatar=avatar):
            st.markdown(msg.get("content", ""))

# --- Floating Frosted Glass Chat Input ---
prompt = st.chat_input("Transmit command to Pak GPT...")

if prompt:
    cleaned_prompt = prompt.strip()
    if not cleaned_prompt:
        st.warning("Please enter a non-empty message.")
    else:
        if not st.session_state.active_chat_id:
            created = _create_new_chat()
            if not created:
                st.error(st.session_state.error_message or "Could not create a new chat.")
                st.stop()

        with st.chat_message("user"):
            st.markdown(cleaned_prompt)

        assistant_avatar = Image.open(BytesIO(logo_bytes)) if logo_bytes else None
        with st.chat_message("assistant", avatar=assistant_avatar):
            with st.spinner("Processing..."):
                try:
                    response = api.send_message(st.session_state.active_chat_id, cleaned_prompt)
                    st.session_state.messages.append(response["user_message"])
                    st.session_state.messages.append(response["assistant_message"])
                    st.session_state.error_message = None
                    _refresh_chats()
                    st.rerun()
                except APIClientError as exc:
                    st.error(str(exc))
