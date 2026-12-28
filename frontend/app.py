import base64
import logging
from html import escape
from pathlib import Path

import streamlit as st

from api_client import APIClientError, ChatAPIClient
from styles import DOOM_CSS

logger = logging.getLogger(__name__)

FRONTEND_DIR = Path(__file__).resolve().parent
LOGO_PATH = FRONTEND_DIR / "static" / "doom-avatar.png"
LOGO_URI = f"data:image/png;base64,{base64.b64encode(LOGO_PATH.read_bytes()).decode('ascii')}"
AVATARS = {
    "user": str(FRONTEND_DIR / "static" / "user.svg"),
    "assistant": str(FRONTEND_DIR / "static" / "doom-avatar.png"),
}

st.set_page_config(
    page_title="DoomsDay GPT",
    page_icon=str(LOGO_PATH),
    layout="wide",
    initial_sidebar_state="auto",
)

st.markdown(DOOM_CSS, unsafe_allow_html=True)

# Animated backdrop. Its HTML never changes, so Streamlit keeps it alive across reruns.
with st.container(key="stage"):
    st.iframe((FRONTEND_DIR / "stage.html").read_text(encoding="utf-8"), height=1)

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
    if "custom_gemini_api_key" not in st.session_state:
        st.session_state.custom_gemini_api_key = ""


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


def _delete_chat(chat_id: str) -> None:
    logger.info("Frontend triggered delete for chat_id=%s", chat_id)
    was_active = st.session_state.active_chat_id == chat_id
    try:
        api.delete_chat(chat_id)
        if was_active:
            st.session_state.active_chat_id = None
            st.session_state.messages = []
            logger.info("Active chat deleted; reset UI to New Chat state (chat_id=%s)", chat_id)
        else:
            logger.info("Inactive chat deleted; kept active chat open (chat_id=%s)", chat_id)
        st.session_state.error_message = None
        _refresh_chats()
    except APIClientError as exc:
        logger.warning("Failed to delete chat_id=%s: %s", chat_id, exc)
        st.session_state.error_message = str(exc)


def _message(role: str, index: int):
    """Chat bubble inside a keyed container, so styles.py can target it by role."""
    return st.container(key=f"{role}_{index}").chat_message(role, avatar=AVATARS.get(role))


_init_state()
_refresh_chats()

# If active_chat_id was deleted or missing on first load, load the first available chat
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

# --- Sidebar ---
with st.sidebar:
    st.markdown(
        f'<div class="sidebar-brand"><img src="{LOGO_URI}" alt="DoomsDay GPT logo">DoomsDay GPT</div>',
        unsafe_allow_html=True,
    )

    if st.button("New chat", type="primary", key="new_chat_btn", use_container_width=True):
        _create_new_chat()
        st.rerun()

    st.markdown('<div class="sidebar-section-label">Chats</div>', unsafe_allow_html=True)

    if not st.session_state.chats:
        st.caption("No conversations yet.")
    else:
        for chat in st.session_state.chats:
            chat_id = chat["chat_id"]
            title = chat.get("title") or "New Chat"
            is_active = chat_id == st.session_state.active_chat_id

            row_key = f"active_chat_row_{chat_id}" if is_active else f"chat_row_{chat_id}"
            with st.container(key=row_key):
                title_col, del_col = st.columns([0.84, 0.16], gap="small", vertical_alignment="center")
                title_container = title_col.container(key="active_chat") if is_active else title_col.container()
                if title_container.button(title, key=f"chat_{chat_id}", use_container_width=True):
                    if not is_active:
                        _select_chat(chat_id)
                        st.rerun()
                with del_col.container(key=f"del_chat_wrap_{chat_id}"):
                    if st.button("✕", key=f"del_chat_{chat_id}", help="Delete chat"):
                        _delete_chat(chat_id)
                        st.rerun()

    st.markdown("---")
    with st.expander("Permanent memory", expanded=False):
        try:
            memory_data = api.get_memory()
            facts = memory_data.get("memories", [])
            if not facts:
                st.caption("No saved facts yet.")
            else:
                for item in facts:
                    st.markdown(
                        f'<div class="memory-fact">{escape(item["fact"])}</div>',
                        unsafe_allow_html=True,
                    )
        except APIClientError as exc:
            st.caption(f"Unavailable: {exc}")

    with st.expander("API Key Settings", expanded=False):
        st.text_input(
            "Custom Gemini API Key",
            type="password",
            key="custom_gemini_api_key",
            placeholder="AIza...",
            help="Optional: Enter your own Google Gemini API key for this session. Leave empty to use the server default.",
        )
        st.caption(
            "Optional: Enter your own Google Gemini API key for this session. "
            "Leave empty to use the server default."
        )
        if st.session_state.custom_gemini_api_key.strip():
            st.markdown(
                '<div class="api-key-badge api-key-badge--custom">Custom Session Key</div>',
                unsafe_allow_html=True,
            )
        else:
            st.markdown(
                '<div class="api-key-badge api-key-badge--default">Default Server Key</div>',
                unsafe_allow_html=True,
            )

# --- Main Chat Area ---
if st.session_state.error_message:
    st.error(st.session_state.error_message)

welcome = st.empty()
if not st.session_state.messages:
    welcome.markdown(
        """
        <div class="welcome-container">
            <div class="welcome-title">What do you ask of Doom?</div>
            <div class="welcome-subtitle">
                Each chat keeps its own context. Key facts about you are remembered across all of them.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
else:
    for index, msg in enumerate(st.session_state.messages):
        with _message(msg.get("role", "assistant"), index):
            st.markdown(msg.get("content", ""))

# --- Chat Input ---
prompt = st.chat_input("Ask Doom anything")

if prompt:
    cleaned_prompt = prompt.strip()
    if not cleaned_prompt:
        st.warning("Please enter a non-empty message.")
    else:
        # Automatically create a new chat if none is selected
        if not st.session_state.active_chat_id:
            created = _create_new_chat()
            if not created:
                st.error(st.session_state.error_message or "Could not create a new chat.")
                st.stop()

        welcome.empty()
        next_index = len(st.session_state.messages)
        with _message("user", next_index):
            st.markdown(cleaned_prompt)

        with _message("assistant", next_index + 1):
            with st.spinner("Doom is thinking…"):
                try:
                    response = api.send_message(
                        st.session_state.active_chat_id,
                        cleaned_prompt,
                        custom_api_key=st.session_state.get("custom_gemini_api_key", ""),
                    )
                    st.session_state.messages.append(response["user_message"])
                    st.session_state.messages.append(response["assistant_message"])
                    st.session_state.error_message = None
                    _refresh_chats()
                    st.rerun()
                except APIClientError as exc:
                    st.error(str(exc))
