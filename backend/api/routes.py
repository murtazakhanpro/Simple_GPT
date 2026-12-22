from fastapi import APIRouter, Depends, HTTPException, Request, status

from backend.schemas import (
    ChatSummary,
    CreateChatResponse,
    MemoryResponse,
    MessageItem,
    SendMessageRequest,
    SendMessageResponse,
)
from backend.services import ChatNotFoundError, ChatService, LLMServiceError

router = APIRouter()


def get_chat_service(request: Request) -> ChatService:
    return request.app.state.chat_service


@router.post("/chats", response_model=CreateChatResponse, status_code=status.HTTP_201_CREATED)
def create_chat(service: ChatService = Depends(get_chat_service)):
    return service.create_chat()


@router.get("/chats", response_model=list[ChatSummary])
def list_chats(service: ChatService = Depends(get_chat_service)):
    return service.list_chats()


@router.get("/chats/{chat_id}/messages", response_model=list[MessageItem])
def get_chat_messages(chat_id: str, service: ChatService = Depends(get_chat_service)):
    try:
        return service.get_chat_messages(chat_id)
    except ChatNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc


@router.post("/chats/{chat_id}/messages", response_model=SendMessageResponse)
def send_message(
    chat_id: str,
    payload: SendMessageRequest,
    service: ChatService = Depends(get_chat_service),
):
    try:
        return service.send_message(chat_id=chat_id, content=payload.content)
    except ChatNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    except LLMServiceError as exc:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=str(exc)) from exc


@router.get("/memory", response_model=MemoryResponse)
def get_memory(service: ChatService = Depends(get_chat_service)):
    return service.get_memory()
