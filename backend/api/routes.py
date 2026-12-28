from fastapi import APIRouter, Depends, Header, HTTPException, Request, status

from backend.auth import verify_access_token
from backend.schemas import (
    ChatSummary,
    CreateChatResponse,
    DeleteChatResponse,
    GuestChatRequest,
    GuestChatResponse,
    LoginRequest,
    LoginResponse,
    MemoryResponse,
    MessageItem,
    SendMessageRequest,
    SendMessageResponse,
    SignupRequest,
    SignupResponse,
    VerifyRequest,
    VerifyResponse,
)
from backend.services import (
    AuthError,
    AuthService,
    ChatNotFoundError,
    ChatService,
    ConflictError,
    ForbiddenAccessError,
    InvalidAPIKeyError,
    LLMServiceError,
    UnverifiedAccountError,
)

router = APIRouter()


def get_auth_service(request: Request) -> AuthService:
    return request.app.state.auth_service


def get_chat_service(request: Request) -> ChatService:
    return request.app.state.chat_service


def get_current_user(
    request: Request,
    authorization: str | None = Header(default=None, alias="Authorization"),
) -> dict[str, str]:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required. Please log in.",
        )

    token = authorization[len("Bearer ") :].strip()
    settings = request.app.state.settings
    payload = verify_access_token(token, settings.secret_key)
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired session token. Please log in again.",
        )
    return payload


# --- Authentication ---
@router.post("/auth/signup", response_model=SignupResponse, status_code=status.HTTP_201_CREATED)
def signup(payload: SignupRequest, service: AuthService = Depends(get_auth_service)):
    try:
        return service.signup(
            username=payload.username,
            email=payload.email,
            password=payload.password,
        )
    except ConflictError as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc)) from exc


@router.post("/auth/verify", response_model=VerifyResponse)
def verify(payload: VerifyRequest, service: AuthService = Depends(get_auth_service)):
    try:
        return service.verify(email=payload.email, verification_code=payload.verification_code)
    except AuthError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc


@router.post("/auth/login", response_model=LoginResponse)
def login(payload: LoginRequest, service: AuthService = Depends(get_auth_service)):
    try:
        return service.login(identifier=payload.email, password=payload.password)
    except UnverifiedAccountError as exc:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(exc)) from exc
    except AuthError as exc:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=str(exc)) from exc


# --- Stateless Guest Mode (no SQLite writes) ---
@router.post("/guest/chat", response_model=GuestChatResponse)
def guest_chat(
    payload: GuestChatRequest,
    x_gemini_api_key: str | None = Header(default=None, alias="X-Gemini-Api-Key"),
    service: ChatService = Depends(get_chat_service),
):
    try:
        reply = service.guest_chat(
            messages=[{"role": m.role, "content": m.content} for m in payload.messages],
            custom_gemini_api_key=x_gemini_api_key,
        )
        return {"assistant_message": reply}
    except InvalidAPIKeyError as exc:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=str(exc)) from exc
    except LLMServiceError as exc:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=str(exc)) from exc


# --- Protected Account Endpoints (strictly scoped by verified token user_id) ---
@router.post("/chats", response_model=CreateChatResponse, status_code=status.HTTP_201_CREATED)
def create_chat(
    current_user: dict[str, str] = Depends(get_current_user),
    service: ChatService = Depends(get_chat_service),
):
    return service.create_chat(user_id=current_user["user_id"])


@router.get("/chats", response_model=list[ChatSummary])
def list_chats(
    current_user: dict[str, str] = Depends(get_current_user),
    service: ChatService = Depends(get_chat_service),
):
    return service.list_chats(user_id=current_user["user_id"])


@router.get("/chats/{chat_id}/messages", response_model=list[MessageItem])
def get_chat_messages(
    chat_id: str,
    current_user: dict[str, str] = Depends(get_current_user),
    service: ChatService = Depends(get_chat_service),
):
    try:
        return service.get_chat_messages(chat_id=chat_id, user_id=current_user["user_id"])
    except ChatNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Chat not found") from exc
    except ForbiddenAccessError as exc:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(exc)) from exc


@router.post("/chats/{chat_id}/messages", response_model=SendMessageResponse)
def send_message(
    chat_id: str,
    payload: SendMessageRequest,
    x_gemini_api_key: str | None = Header(default=None, alias="X-Gemini-Api-Key"),
    current_user: dict[str, str] = Depends(get_current_user),
    service: ChatService = Depends(get_chat_service),
):
    try:
        return service.send_message(
            chat_id=chat_id,
            content=payload.content,
            user_id=current_user["user_id"],
            custom_gemini_api_key=x_gemini_api_key,
        )
    except ChatNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Chat not found") from exc
    except ForbiddenAccessError as exc:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(exc)) from exc
    except InvalidAPIKeyError as exc:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=str(exc)) from exc
    except LLMServiceError as exc:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=str(exc)) from exc


@router.delete("/chats/{chat_id}", response_model=DeleteChatResponse)
def delete_chat(
    chat_id: str,
    current_user: dict[str, str] = Depends(get_current_user),
    service: ChatService = Depends(get_chat_service),
):
    try:
        return service.delete_chat(chat_id=chat_id, user_id=current_user["user_id"])
    except ChatNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Chat not found") from exc
    except ForbiddenAccessError as exc:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(exc)) from exc


@router.get("/memory", response_model=MemoryResponse)
def get_memory(
    current_user: dict[str, str] = Depends(get_current_user),
    service: ChatService = Depends(get_chat_service),
):
    return service.get_memory(user_id=current_user["user_id"])
