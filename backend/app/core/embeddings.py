"""
Embedding generation using FastEmbed (local ONNX model — no API cost).
Model: BAAI/bge-small-en-v1.5 → 384-dimensional vectors.
Loaded once as a module-level singleton since model init is expensive.
"""
from functools import lru_cache

from fastembed import TextEmbedding

_MODEL_NAME = "BAAI/bge-small-en-v1.5"


@lru_cache
def _get_model() -> TextEmbedding:
    return TextEmbedding(model_name=_MODEL_NAME)


def embed_texts(texts: list[str]) -> list[list[float]]:
    """Embed a batch of texts. Returns one 384-dim vector per input text."""
    model = _get_model()
    return [vec.tolist() for vec in model.embed(texts)]


def embed_query(text: str) -> list[float]:
    """Embed a single query string (used at retrieval time)."""
    return embed_texts([text])[0]
