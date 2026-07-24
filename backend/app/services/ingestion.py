"""
Ingestion pipeline: raw text -> chunks -> embeddings -> Supabase.
Kept deliberately simple (fixed-size overlapping chunks) — swap
`chunk_text` for a smarter splitter later without touching callers.
"""
from pypdf import PdfReader
import io

from app.core.embeddings import embed_texts
from app.db.supabase_client import get_supabase

CHUNK_SIZE = 800       # characters
CHUNK_OVERLAP = 120    # characters, preserves context across chunk boundaries


def chunk_text(text: str) -> list[str]:
    text = text.strip()
    if not text:
        return []

    chunks = []
    start = 0
    while start < len(text):
        end = start + CHUNK_SIZE
        chunks.append(text[start:end].strip())
        start = end - CHUNK_OVERLAP
    return [c for c in chunks if c]


def extract_pdf_text(file_bytes: bytes) -> str:
    reader = PdfReader(io.BytesIO(file_bytes))
    return "\n".join(page.extract_text() or "" for page in reader.pages)


def ingest_text(source: str, content: str) -> int:
    """Chunk, embed, and store text under `source`. Returns chunk count."""
    chunks = chunk_text(content)
    if not chunks:
        return 0

    vectors = embed_texts(chunks)

    rows = [
        {"source": source, "content": chunk, "embedding": vector}
        for chunk, vector in zip(chunks, vectors)
    ]

    supabase = get_supabase()
    supabase.table("document_chunks").insert(rows).execute()
    return len(rows)
