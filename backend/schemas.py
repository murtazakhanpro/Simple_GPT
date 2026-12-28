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


class SignupRequest(BaseModel):
    username: str = Field(..., min_length=2, max_length=40)
    email: str = Field(..., min_length=5, max_length=120)
    password: str = Field(..., min_length=6, max_length=128)

    @field_validator("username")
    @classmethod
    def clean_username(cls, value: str) -> str:
        cleaned = value.strip()
        if len(cleaned) < 2:
            raise ValueError("Username must be at least 2 characters.")
        return cleaned

    @field_validator("email")
    @classmethod
    def clean_email(cls, value: str) -> str:
        cleaned = value.strip().lower()
        if "@" not in cleaned or "." not in cleaned.split("@")[-1]:
            raise ValueError("Please enter a valid email address.")
        return cleaned


class SignupResponse(BaseModel):
    status: str
    message: str
    username: str
    email: str
    verification_code: str


class VerifyRequest(BaseModel):
    email: str = Field(..., min_length=5, max_length=120)
    verification_code: str = Field(..., min_length=6, max_length=6)


class VerifyResponse(BaseModel):
    status: str
    message: str
    email: str


class LoginRequest(BaseModel):
    email: str = Field(..., min_length=2, max_length=120, description="Email or username")
    password: str = Field(..., min_length=1, max_length=128)


class LoginResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user_id: str
    username: str


class GuestMessageItem(BaseModel):
    role: str
    content: str


class GuestChatRequest(BaseModel):
    messages: list[GuestMessageItem] = Field(..., min_length=1)


class GuestChatResponse(BaseModel):
    assistant_message: str
