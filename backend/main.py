import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.api.routes import router
from backend.services import AuthService, ChatService
from config.settings import get_settings
from database.connection import create_connection, init_database
from database.repository import ChatRepository, UserRepository
from graph.workflow import build_chat_workflow
from llm.gemini_client import create_gemini_llm
from memory.checkpointer import create_checkpointer
from memory.store import create_memory_store

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = get_settings(require_gemini_key=True)

    db_conn = create_connection(settings.database_path)
    init_database(db_conn)
    repository = ChatRepository(db_conn)
    user_repository = UserRepository(db_conn)

    checkpointer, checkpointer_conn = create_checkpointer(settings.database_path)
    store, store_conn = create_memory_store(settings.database_path)

    chat_llm = create_gemini_llm(settings, temperature=0.7)
    memory_llm = create_gemini_llm(settings, temperature=0.0)
    workflow = build_chat_workflow(
        chat_llm=chat_llm,
        memory_llm=memory_llm,
        checkpointer=checkpointer,
        store=store,
        settings=settings,
    )

    app.state.settings = settings
    app.state.auth_service = AuthService(
        settings=settings,
        user_repository=user_repository,
    )
    app.state.chat_service = ChatService(
        settings=settings,
        repository=repository,
        workflow=workflow,
        store=store,
    )

    try:
        yield
    finally:
        store_conn.close()
        checkpointer_conn.close()
        db_conn.close()


app = FastAPI(
    title="DoomsDay GPT Chat API",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router)


@app.get("/health")
def health_check():
    return {"status": "ok"}
