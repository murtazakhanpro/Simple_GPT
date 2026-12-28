from pydantic import BaseModel, Field, field_validator


class CreateChatResponse(BaseModel):
    chat_id: str
    thread_id: str
    user_id: str
    title: str
    created_at: str
    updated_at: str


class ChatSummary(BaseModel):
    chat_id: str
    thread_id: str
    user_id: str
    title: str
    created_at: str
    updated_at: str


class MessageItem(BaseModel):
    id: str
    chat_id: str
    role: str
    content: str
    created_at: str


class SendMessageRequest(BaseModel):
    content: str = Field(..., min_length=1, description="Non-empty user message text")

    @field_validator("content")
    @classmethod
    def validate_not_blank(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Message content cannot be empty.")
        return cleaned


class SendMessageResponse(BaseModel):
    chat_id: str
    title: str
    user_message: MessageItem
    assistant_message: MessageItem


class DeleteChatResponse(BaseModel):
    status: str
    chat_id: str


class MemoryItem(BaseModel):
    key: str
    fact: str
    created_at: str | None = None
    updated_at: str | None = None


class MemoryResponse(BaseModel):
    user_id: str
    memories: list[MemoryItem]
