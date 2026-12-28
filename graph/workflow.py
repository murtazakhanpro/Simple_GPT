from langchain_core.language_models.chat_models import BaseChatModel
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.graph import END, START, StateGraph
from langgraph.store.sqlite import SqliteStore

from config.settings import Settings
from graph.nodes import make_nodes
from graph.state import ChatState


def build_chat_workflow(
    chat_llm: BaseChatModel,
    memory_llm: BaseChatModel,
    checkpointer: SqliteSaver,
    store: SqliteStore,
    settings: Settings | None = None,
):
    load_memory, generate_response, save_memory = make_nodes(
        chat_llm,
        memory_llm,
        settings=settings,
    )

    builder = StateGraph(ChatState)
    builder.add_node("load_memory", load_memory)
    builder.add_node("generate_response", generate_response)
    builder.add_node("save_memory", save_memory)

    builder.add_edge(START, "load_memory")
    builder.add_edge("load_memory", "generate_response")
    builder.add_edge("generate_response", "save_memory")
    builder.add_edge("save_memory", END)

    return builder.compile(checkpointer=checkpointer, store=store)
