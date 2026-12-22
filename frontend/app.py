import streamlit as st

from api_client import APIClientError, ChatAPIClient
from styles import CHATGPT_CSS

st.set_page_config(
    page_title="Simple GPT",
    page_icon="💬",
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
    st.markdown('<div class="sidebar-brand">Simple GPT</div>', unsafe_allow_html=True)

    if st.button("+ New Chat", type="primary", key="new_chat_btn", use_container_width=True):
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
    with st.expander("Permanent Memory", expanded=False):
        try:
            memory_data = api.get_memory()
            facts = memory_data.get("memories", [])
            if not facts:
                st.caption("No saved facts yet.")
            else:
                for item in facts:
                    st.markdown(
                        f'<div class="memory-fact">• {item["fact"]}</div>',
                        unsafe_allow_html=True,
                    )
        except APIClientError as exc:
            st.caption(f"Unavailable: {exc}")

# --- Main Chat Area ---
if st.session_state.error_message:
    st.error(st.session_state.error_message)

if not st.session_state.messages:
    st.markdown(
        """
        <div class="welcome-container">
            <div class="welcome-title">What can I help with?</div>
            <div class="welcome-subtitle">
                Start a conversation below. Each chat keeps its own context, and key facts about you are remembered across chats.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
else:
    for msg in st.session_state.messages:
        role = msg.get("role", "assistant")
        with st.chat_message(role):
            st.markdown(msg.get("content", ""))

# --- Chat Input ---
prompt = st.chat_input("Message Simple GPT...")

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

        with st.chat_message("user"):
            st.markdown(cleaned_prompt)

        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                try:
                    response = api.send_message(st.session_state.active_chat_id, cleaned_prompt)
                    st.session_state.messages.append(response["user_message"])
                    st.session_state.messages.append(response["assistant_message"])
                    st.session_state.error_message = None
                    _refresh_chats()
                    st.rerun()
                except APIClientError as exc:
                    st.error(str(exc))
