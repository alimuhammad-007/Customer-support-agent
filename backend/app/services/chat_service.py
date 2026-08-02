"""
Channel-agnostic chat core.
Both the web widget and WhatsApp webhook call `handle_message()` —
this is the single place RAG + conversation-history logic lives,
so behavior stays consistent across channels (DRY, single source of truth).
"""
from app.core.llm import generate_answer
from app.db.supabase_client import get_supabase
from app.services.retrieval import build_context_string, retrieve_relevant_chunks

MAX_HISTORY_MESSAGES = 10  # last N messages kept as context, oldest trimmed first


def _get_or_create_conversation(channel: str, external_id: str) -> str:
    supabase = get_supabase()
    existing = (
        supabase.table("conversations")
        .select("id")
        .eq("channel", channel)
        .eq("external_id", external_id)
        .execute()
    )
    if existing.data:
        return existing.data[0]["id"]

    created = (
        supabase.table("conversations")
        .insert({"channel": channel, "external_id": external_id})
        .execute()
    )
    return created.data[0]["id"]


def _load_history(conversation_id: str) -> list[dict]:
    supabase = get_supabase()
    result = (
        supabase.table("messages")
        .select("role, content")
        .eq("conversation_id", conversation_id)
        .order("created_at", desc=True)
        .limit(MAX_HISTORY_MESSAGES)
        .execute()
    )
    return list(reversed(result.data or []))


def _save_message(conversation_id: str, role: str, content: str) -> None:
    get_supabase().table("messages").insert(
        {"conversation_id": conversation_id, "role": role, "content": content}
    ).execute()


def handle_message(channel: str, external_id: str, message: str) -> dict:
    """
    Full RAG turn: retrieve context, generate answer, persist history.
    Returns {"answer": str, "sources": list[dict]}.
    """
    conversation_id = _get_or_create_conversation(channel, external_id)
    history = _load_history(conversation_id)

    chunks = retrieve_relevant_chunks(message)
    context = build_context_string(chunks)

    answer = generate_answer(question=message, context=context, history=history)

    _save_message(conversation_id, "user", message)
    _save_message(conversation_id, "assistant", answer)

    sources = _dedupe_sources(chunks)
    return {"answer": answer, "sources": sources}


def _dedupe_sources(chunks: list[dict]) -> list[dict]:
    """
    Collapse multiple retrieved chunks from the same document into one
    source entry — the UI shows one chip per source, not one per chunk.
    Chunks arrive ordered by similarity (best first), so the first time
    a source is seen is its highest-similarity chunk.
    """
    seen: dict[str, dict] = {}
    for c in chunks:
        if c["source"] not in seen:
            seen[c["source"]] = {"source": c["source"], "similarity": c["similarity"]}
    return list(seen.values())