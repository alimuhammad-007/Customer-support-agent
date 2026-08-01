"""
Ingestion pipeline: raw text -> chunks -> embeddings -> Supabase.

Chunking is structure-aware rather than a blind fixed-size window, since
PDF text extraction rarely preserves blank lines between sections/headings
or between FAQ entries — a naive fixed-size split mixes unrelated content
into the same chunk and badly hurts retrieval precision.

Approach:
1. Detect heading-like lines (ALL CAPS or short Title Case, e.g. "OUR
   SERVICES", "WhatsApp Business Automation") and "Q:" lines, and force a
   paragraph break before each — this recovers document structure that
   PDF extraction flattened.
2. Split into paragraphs on blank lines.
3. Each "Q: ... A: ..." paragraph becomes its own atomic chunk — never
   merged with neighbors, so a specific question always maps to one
   focused, unambiguous chunk instead of being diluted inside a chunk
   full of unrelated FAQs.
4. All other paragraphs are greedily packed up to CHUNK_SIZE, keeping
   related short sections (e.g. a heading + its description) together
   without exceeding the size cap. A paragraph that alone exceeds
   CHUNK_SIZE is hard-split as a last resort.
"""
import io
import re

from pypdf import PdfReader

from app.core.embeddings import embed_texts
from app.db.supabase_client import get_supabase

CHUNK_SIZE = 800        # characters — soft cap for packed (non-FAQ) chunks
CHUNK_OVERLAP = 120     # characters — only used by the hard-split fallback

_CONNECTOR_WORDS = {"and", "or", "for", "with", "the", "a", "an", "of", "in", "on", "to"}


def _looks_like_heading(line: str) -> bool:
    """Heuristic: short ALL CAPS or Title Case line with no sentence punctuation."""
    line = line.strip()
    if not (3 <= len(line) <= 65) or line.endswith((".", ",", ";", ":")):
        return False

    words = line.split()
    if not words or len(words) > 9:
        return False

    if line.upper() == line and any(c.isalpha() for c in line):
        return True  # ALL CAPS section title, e.g. "OUR SERVICES"

    def word_ok(word: str) -> bool:
        if not any(c.isalpha() for c in word):
            return True  # punctuation-only token, e.g. "/", "&", "(RAG-powered)"
        return word[0].isupper() or word.lower() in _CONNECTOR_WORDS

    return all(word_ok(w) for w in words)


def _insert_structural_breaks(text: str) -> str:
    """Force a paragraph break before heading lines and 'Q:' lines."""
    lines = text.split("\n")
    out: list[str] = []
    for line in lines:
        if _looks_like_heading(line) or line.strip().startswith("Q:"):
            out.append("")
        out.append(line)
    return "\n".join(out)


def _hard_split(text: str) -> list[str]:
    """Last-resort fixed-size split for a single block that's too long alone."""
    chunks = []
    start = 0
    while start < len(text):
        end = start + CHUNK_SIZE
        chunks.append(text[start:end].strip())
        start = end - CHUNK_OVERLAP
    return [c for c in chunks if c]


def chunk_text(text: str) -> list[str]:
    text = text.strip()
    if not text:
        return []

    structured = _insert_structural_breaks(text)
    paragraphs = [p.strip() for p in re.split(r"\n\s*\n", structured) if p.strip()]

    chunks: list[str] = []
    buffer = ""

    for para in paragraphs:
        is_faq = para.startswith("Q:")

        if is_faq:
            if buffer:
                chunks.append(buffer.strip())
                buffer = ""
            chunks.extend([para] if len(para) <= CHUNK_SIZE else _hard_split(para))
            continue

        if len(para) > CHUNK_SIZE:
            if buffer:
                chunks.append(buffer.strip())
                buffer = ""
            chunks.extend(_hard_split(para))
            continue

        candidate = f"{buffer}\n\n{para}" if buffer else para
        if len(candidate) > CHUNK_SIZE:
            chunks.append(buffer.strip())
            buffer = para
        else:
            buffer = candidate

    if buffer:
        chunks.append(buffer.strip())

    return chunks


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


def delete_source(source: str) -> int:
    """Delete all chunks for a given source — use before re-ingesting a fixed document."""
    supabase = get_supabase()
    result = supabase.table("document_chunks").delete().eq("source", source).execute()
    return len(result.data or [])