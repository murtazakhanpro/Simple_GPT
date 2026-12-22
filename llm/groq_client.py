from langchain_groq import ChatGroq

from config.settings import Settings


def create_groq_llm(settings: Settings, temperature: float = 0.7) -> ChatGroq:
    return ChatGroq(
        api_key=settings.groq_api_key,
        model=settings.groq_model,
        temperature=temperature,
    )
