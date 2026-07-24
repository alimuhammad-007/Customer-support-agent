"""Retrieval: embed the query, fetch top-k similar chunks from Supabase."""
from app.config import get_settings
from app.core.embeddings import embed_query
from app.db.supabase_client import get_supabase


def retrieve_relevant_chunks(query: str, top_k: int | None = None) -> list[dict]:
    settings = get_settings()
    k = top_k or settings.retrieval_top_k

    query_vector = embed_query(query)
    supabase = get_supabase()

    result = supabase.rpc(
        "match_document_chunks",
        {"query_embedding": query_vector, "match_count": k},
    ).execute()

    return result.data or []


def build_context_string(chunks: list[dict]) -> str:
    """Format retrieved chunks into a single context block for the LLM prompt."""
    if not chunks:
        return "No relevant information found."
    return "\n\n---\n\n".join(
        f"[Source: {c['source']}]\n{c['content']}" for c in chunks
    )
