import json
import logging
import re
from typing import Any
from uuid import uuid4

from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.runnables import RunnableConfig
from langgraph.store.base import BaseStore

from config.settings import Settings
from graph.state import ChatState
from llm.gemini_client import (
    DOOMSDAY_SYSTEM_PROMPT,
    create_gemini_llm,
    get_request_gemini_api_key,
)
from memory.store import memory_namespace

logger = logging.getLogger(__name__)

BASE_SYSTEM_PROMPT = DOOMSDAY_SYSTEM_PROMPT

MEMORY_EXTRACTION_PROMPT = """You extract durable, long-term facts about the user from their latest message so they can be remembered across future chats.

Only extract clear, lasting personal facts such as:
- Name or preferred nickname
- Profession, role, or field of study
- Long-term preferences (e.g., favorite language, coding style, communication preference)
- Ongoing goals or projects
- Location or timezone if voluntarily shared

Rules:
- NEVER store passwords, API keys, access tokens, secrets, PINs, or private credentials.
- Do NOT store greetings, questions, one-off requests, or temporary chatter.
- Do NOT repeat facts that are already listed below.
- If there are no new durable facts, return an empty JSON array: []

Respond with ONLY a valid JSON array of short fact strings (e.g., ["User's name is Ali.", "User prefers Python."]).
"""

_SENSITIVE_PATTERN = re.compile(
    r"(gsk_[A-Za-z0-9]+|sk-[A-Za-z0-9]+|api[\s_-]*key|password|passphrase|secret[\s_-]*key|access[\s_-]*token|bearer\s+\S+)",
    re.IGNORECASE,
)


def _get_user_id(config: RunnableConfig) -> str:
    configurable = config.get("configurable", {})
    return str(configurable.get("user_id", "user_001"))


def _extract_json_list(raw_text: str) -> list[str]:
    text = raw_text.strip()
    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?\s*", "", text)
        text = re.sub(r"\s*```$", "", text)

    start = text.find("[")
    end = text.rfind("]")
    if start == -1 or end == -1 or end < start:
        return []

    parsed: Any = json.loads(text[start : end + 1])
    if not isinstance(parsed, list):
        return []

    facts: list[str] = []
    for item in parsed:
        if isinstance(item, str):
            fact = " ".join(item.strip().split())
            if fact and not _SENSITIVE_PATTERN.search(fact):
                facts.append(fact)
    return facts


def make_nodes(
    chat_llm: BaseChatModel,
    memory_llm: BaseChatModel,
    settings: Settings | None = None,
):
    def _resolve_chat_llm() -> BaseChatModel:
        custom_key = get_request_gemini_api_key()
        if custom_key and settings is not None:
            return create_gemini_llm(settings, temperature=0.7, api_key=custom_key)
        return chat_llm

    def _resolve_memory_llm() -> BaseChatModel:
        custom_key = get_request_gemini_api_key()
        if custom_key and settings is not None:
            return create_gemini_llm(settings, temperature=0.0, api_key=custom_key)
        return memory_llm

    def load_memory(state: ChatState, config: RunnableConfig, *, store: BaseStore) -> dict[str, Any]:
        user_id = _get_user_id(config)
        namespace = memory_namespace(user_id)
        try:
            items = store.search(namespace, limit=100)
            memories = []
            for item in items:
                if isinstance(item.value, dict):
                    fact = str(item.value.get("fact", "")).strip()
                    if fact:
                        memories.append(fact)
        except Exception as exc:
            logger.warning("Failed to load permanent memory for %s: %s", user_id, exc)
            memories = []
        return {"memories": memories}

    def generate_response(state: ChatState, config: RunnableConfig) -> dict[str, Any]:
        memories = state.get("memories") or []
        base_prompt = (state.get("system_prompt") or "").strip() or BASE_SYSTEM_PROMPT
        if memories:
            memory_lines = "\n".join(f"- {fact}" for fact in memories)
            system_content = (
                f"{base_prompt}\n\n"
                "Known facts about the user from previous conversations:\n"
                f"{memory_lines}\n\n"
                "Use these facts naturally when relevant without explicitly reciting them unnecessarily."
            )
        else:
            system_content = base_prompt

        messages = [SystemMessage(content=system_content), *state.get("messages", [])]
        active_chat_llm = _resolve_chat_llm()
        response = active_chat_llm.invoke(messages, config=config)
        return {"messages": [response]}

    def save_memory(state: ChatState, config: RunnableConfig, *, store: BaseStore) -> dict[str, Any]:
        try:
            messages = state.get("messages", [])
            last_user_message = next(
                (msg for msg in reversed(messages) if isinstance(msg, HumanMessage)),
                None,
            )
            if not last_user_message or not str(last_user_message.content).strip():
                return {}

            user_text = str(last_user_message.content).strip()
            if _SENSITIVE_PATTERN.search(user_text):
                # Still let LLM extract safe facts only after warning? Safer to skip raw secrets entirely.
                logger.info("Skipping memory extraction for message containing sensitive pattern.")
                return {}

            existing_memories = state.get("memories") or []
            existing_block = (
                "\n".join(f"- {m}" for m in existing_memories)
                if existing_memories
                else "(none)"
            )

            extraction_messages = [
                SystemMessage(content=MEMORY_EXTRACTION_PROMPT),
                HumanMessage(
                    content=(
                        f"Already stored facts:\n{existing_block}\n\n"
                        f"Latest user message:\n{user_text}"
                    )
                ),
            ]

            active_memory_llm = _resolve_memory_llm()
            result = active_memory_llm.invoke(extraction_messages)
            content = result.content
            if isinstance(content, str):
                raw_content = content
            elif isinstance(content, list):
                parts = []
                for block in content:
                    if isinstance(block, str):
                        parts.append(block)
                    elif isinstance(block, dict) and isinstance(block.get("text"), str):
                        parts.append(block["text"])
                raw_content = "\n".join(parts)
            else:
                raw_content = str(content)
            new_facts = _extract_json_list(raw_content)

            if not new_facts:
                return {}

            user_id = _get_user_id(config)
            namespace = memory_namespace(user_id)
            existing_lower = {m.lower() for m in existing_memories}

            for fact in new_facts:
                if fact.lower() in existing_lower:
                    continue
                store.put(namespace, str(uuid4()), {"fact": fact})
                existing_lower.add(fact.lower())
        except Exception as exc:
            # A failure in save_memory must never fail the reply.
            logger.warning("Failed to save permanent memory: %s", exc)

        return {}

    return load_memory, generate_response, save_memory
