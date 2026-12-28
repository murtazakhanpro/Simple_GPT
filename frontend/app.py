import base64
import logging
from html import escape
from pathlib import Path
from uuid import uuid4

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


def _make_short_title(text: str, max_len: int = 44) -> str:
    cleaned = " ".join(text.strip().split())
    if not cleaned:
        return "New Chat"
    return cleaned if len(cleaned) <= max_len else cleaned[: max_len - 3].rstrip() + "..."


def _init_state() -> None:
    defaults = {
        # Verified account state
        "auth_token": None,
        "auth_user_id": None,
        "auth_username": None,
        "auth_feedback": None,
        "pending_verify_email": "",
        "pending_verify_code": "",
        # Account chats (synced from SQLite via Bearer token)
        "active_chat_id": None,
        "chats": [],
        "messages": [],
        # Ephemeral Guest Mode chats (strictly in st.session_state, never saved to SQLite)
        "guest_chats": [],
        "guest_active_chat_id": None,
        # Shared UI state
        "error_message": None,
        "custom_gemini_api_key": "",
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def _is_logged_in() -> bool:
    return bool(st.session_state.get("auth_token"))


def _get_guest_chat(chat_id: str | None) -> dict | None:
    if not chat_id:
        return None
    return next((c for c in st.session_state.guest_chats if c["chat_id"] == chat_id), None)


def _refresh_account_chats() -> None:
    token = st.session_state.get("auth_token")
    if not token:
        return
    try:
        st.session_state.chats = api.list_chats(access_token=token)
        st.session_state.error_message = None
    except APIClientError as exc:
        st.session_state.error_message = str(exc)


def _select_chat(chat_id: str) -> None:
    if _is_logged_in():
        st.session_state.active_chat_id = chat_id
        try:
            st.session_state.messages = api.get_messages(
                chat_id,
                access_token=st.session_state.auth_token,
            )
            st.session_state.error_message = None
        except APIClientError as exc:
            st.session_state.messages = []
            st.session_state.error_message = str(exc)
    else:
        st.session_state.guest_active_chat_id = chat_id
        st.session_state.error_message = None


def _create_new_chat() -> dict | None:
    if _is_logged_in():
        try:
            new_chat = api.create_chat(access_token=st.session_state.auth_token)
            st.session_state.active_chat_id = new_chat["chat_id"]
            st.session_state.messages = []
            st.session_state.error_message = None
            _refresh_account_chats()
            return new_chat
        except APIClientError as exc:
            st.session_state.error_message = str(exc)
            return None
    else:
        new_chat = {
            "chat_id": f"guest_{uuid4().hex}",
            "title": "New Chat",
            "messages": [],
        }
        st.session_state.guest_chats.insert(0, new_chat)
        st.session_state.guest_active_chat_id = new_chat["chat_id"]
        st.session_state.error_message = None
        logger.info("Created ephemeral Guest Mode chat_id=%s", new_chat["chat_id"])
        return new_chat


def _delete_chat(chat_id: str) -> None:
    if _is_logged_in():
        logger.info("Frontend triggered account delete for chat_id=%s", chat_id)
        was_active = st.session_state.active_chat_id == chat_id
        try:
            api.delete_chat(chat_id, access_token=st.session_state.auth_token)
            if was_active:
                st.session_state.active_chat_id = None
                st.session_state.messages = []
                logger.info("Active account chat deleted; reset to New Chat (chat_id=%s)", chat_id)
            else:
                logger.info("Inactive account chat deleted (chat_id=%s)", chat_id)
            st.session_state.error_message = None
            _refresh_account_chats()
        except APIClientError as exc:
            logger.warning("Failed to delete account chat_id=%s: %s", chat_id, exc)
            st.session_state.error_message = str(exc)
    else:
        was_active = st.session_state.guest_active_chat_id == chat_id
        st.session_state.guest_chats = [
            c for c in st.session_state.guest_chats if c["chat_id"] != chat_id
        ]
        if was_active:
            st.session_state.guest_active_chat_id = None
        logger.info("Deleted ephemeral Guest Mode chat_id=%s (was_active=%s)", chat_id, was_active)
        st.session_state.error_message = None


def _logout() -> None:
    logger.info("User logged out: username=%s; switching to Guest Mode", st.session_state.auth_username)
    st.session_state.auth_token = None
    st.session_state.auth_user_id = None
    st.session_state.auth_username = None
    st.session_state.active_chat_id = None
    st.session_state.chats = []
    st.session_state.messages = []
    st.session_state.guest_active_chat_id = None
    st.session_state.error_message = None
    st.session_state.auth_feedback = ("info", "Logged out. Switched back to Guest Mode.")


def _message(role: str, index: int):
    """Chat bubble inside a keyed container, so styles.py can target it by role."""
    return st.container(key=f"{role}_{index}").chat_message(role, avatar=AVATARS.get(role))


_init_state()

if _is_logged_in():
    _refresh_account_chats()
    if st.session_state.active_chat_id and not any(
        chat["chat_id"] == st.session_state.active_chat_id for chat in st.session_state.chats
    ):
        st.session_state.active_chat_id = None
        st.session_state.messages = []
    if st.session_state.active_chat_id and not st.session_state.messages:
        try:
            st.session_state.messages = api.get_messages(
                st.session_state.active_chat_id,
                access_token=st.session_state.auth_token,
            )
        except APIClientError:
            pass
    displayed_chats = st.session_state.chats
    active_chat_id = st.session_state.active_chat_id
    displayed_messages = st.session_state.messages
else:
    active_guest = _get_guest_chat(st.session_state.guest_active_chat_id)
    if st.session_state.guest_active_chat_id and not active_guest:
        st.session_state.guest_active_chat_id = None
    displayed_chats = st.session_state.guest_chats
    active_chat_id = st.session_state.guest_active_chat_id
    displayed_messages = active_guest["messages"] if active_guest else []

# --- Sidebar ---
with st.sidebar:
    st.markdown(
        f'<div class="sidebar-brand"><img src="{LOGO_URI}" alt="DoomsDay GPT logo">DoomsDay GPT</div>',
        unsafe_allow_html=True,
    )

    if _is_logged_in():
        st.markdown(
            f'<div class="mode-badge mode-badge--account">Logged in as: {escape(st.session_state.auth_username)}</div>',
            unsafe_allow_html=True,
        )
        if st.button("Logout", key="logout_btn", use_container_width=True):
            _logout()
            st.rerun()
    else:
        st.markdown(
            '<div class="mode-badge mode-badge--guest">Guest Mode (Temporary Session)</div>',
            unsafe_allow_html=True,
        )

    if st.button("New chat", type="primary", key="new_chat_btn", use_container_width=True):
        _create_new_chat()
        st.rerun()

    st.markdown('<div class="sidebar-section-label">Chats</div>', unsafe_allow_html=True)

    if not displayed_chats:
        st.caption("No conversations yet.")
    else:
        for chat in displayed_chats:
            chat_id = chat["chat_id"]
            title = chat.get("title") or "New Chat"
            is_active = chat_id == active_chat_id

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
        if not _is_logged_in():
            st.caption("Guest Mode does not save permanent memories. Log in to enable cross-chat memory.")
        else:
            try:
                memory_data = api.get_memory(access_token=st.session_state.auth_token)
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

    if not _is_logged_in():
        with st.expander("Account", expanded=bool(st.session_state.pending_verify_email)):
            if st.session_state.auth_feedback:
                level, msg = st.session_state.auth_feedback
                if level == "success":
                    st.success(msg)
                elif level == "error":
                    st.error(msg)
                else:
                    st.info(msg)

            login_tab, signup_tab, verify_tab = st.tabs(["Login", "Sign Up", "Verify"])

            with login_tab:
                with st.form("login_form", clear_on_submit=False):
                    login_email = st.text_input("Email or username", key="login_email")
                    login_password = st.text_input("Password", type="password", key="login_password")
                    login_submit = st.form_submit_button("Login", use_container_width=True)
                if login_submit:
                    try:
                        data = api.login(email=login_email, password=login_password)
                        st.session_state.auth_token = data["access_token"]
                        st.session_state.auth_user_id = data["user_id"]
                        st.session_state.auth_username = data["username"]
                        st.session_state.active_chat_id = None
                        st.session_state.messages = []
                        st.session_state.chats = []
                        st.session_state.pending_verify_email = ""
                        st.session_state.pending_verify_code = ""
                        st.session_state.auth_feedback = None
                        logger.info("Switched to Account Mode for user=%s", data["username"])
                        st.rerun()
                    except APIClientError as exc:
                        st.session_state.auth_feedback = ("error", str(exc))
                        st.rerun()

            with signup_tab:
                with st.form("signup_form", clear_on_submit=False):
                    su_username = st.text_input("Username", key="su_username")
                    su_email = st.text_input("Email", key="su_email")
                    su_password = st.text_input("Password (min 6 chars)", type="password", key="su_password")
                    su_submit = st.form_submit_button("Create Account", use_container_width=True)
                if su_submit:
                    try:
                        data = api.signup(username=su_username, email=su_email, password=su_password)
                        st.session_state.pending_verify_email = data["email"]
                        st.session_state.pending_verify_code = data["verification_code"]
                        st.session_state.auth_feedback = (
                            "success",
                            f"Account created! Demo verification code: {data['verification_code']}",
                        )
                        logger.info("Frontend signup submitted for user=%s", data["username"])
                        st.rerun()
                    except APIClientError as exc:
                        st.session_state.auth_feedback = ("error", str(exc))
                        st.rerun()

            with verify_tab:
                with st.form("verify_form", clear_on_submit=False):
                    v_email = st.text_input(
                        "Email",
                        value=st.session_state.pending_verify_email,
                        key="v_email",
                    )
                    v_code = st.text_input(
                        "6-digit code",
                        value=st.session_state.pending_verify_code,
                        key="v_code",
                    )
                    v_submit = st.form_submit_button("Verify Account", use_container_width=True)
                if v_submit:
                    try:
                        data = api.verify(email=v_email, verification_code=v_code)
                        st.session_state.pending_verify_email = ""
                        st.session_state.pending_verify_code = ""
                        st.session_state.auth_feedback = ("success", data["message"])
                        logger.info("Frontend account verification succeeded for email=%s", data["email"])
                        st.rerun()
                    except APIClientError as exc:
                        st.session_state.auth_feedback = ("error", str(exc))
                        st.rerun()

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
if not displayed_messages:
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
    for index, msg in enumerate(displayed_messages):
        with _message(msg.get("role", "assistant"), index):
            st.markdown(msg.get("content", ""))

# --- Chat Input ---
prompt = st.chat_input("Ask Doom anything")

if prompt:
    cleaned_prompt = prompt.strip()
    if not cleaned_prompt:
        st.warning("Please enter a non-empty message.")
    elif _is_logged_in():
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
                        access_token=st.session_state.auth_token,
                        custom_api_key=st.session_state.get("custom_gemini_api_key", ""),
                    )
                    st.session_state.messages.append(response["user_message"])
                    st.session_state.messages.append(response["assistant_message"])
                    st.session_state.error_message = None
                    _refresh_account_chats()
                    st.rerun()
                except APIClientError as exc:
                    st.error(str(exc))
    else:
        # Guest Mode: ephemeral in st.session_state ONLY (zero SQLite persistence)
        active_guest = _get_guest_chat(st.session_state.guest_active_chat_id)
        if not active_guest:
            active_guest = _create_new_chat()

        welcome.empty()
        next_index = len(active_guest["messages"])
        with _message("user", next_index):
            st.markdown(cleaned_prompt)

        with _message("assistant", next_index + 1):
            with st.spinner("Doom is thinking…"):
                try:
                    history = [
                        {"role": m["role"], "content": m["content"]}
                        for m in active_guest["messages"]
                    ] + [{"role": "user", "content": cleaned_prompt}]

                    response = api.guest_chat(
                        messages=history,
                        custom_api_key=st.session_state.get("custom_gemini_api_key", ""),
                    )
                    active_guest["messages"].append({"role": "user", "content": cleaned_prompt})
                    active_guest["messages"].append(
                        {"role": "assistant", "content": response["assistant_message"]}
                    )
                    if active_guest["title"] == "New Chat":
                        active_guest["title"] = _make_short_title(cleaned_prompt)
                    st.session_state.error_message = None
                    st.rerun()
                except APIClientError as exc:
                    st.error(str(exc))
