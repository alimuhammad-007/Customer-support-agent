"""Groq chat-completion wrapper."""
from functools import lru_cache

from groq import Groq
from tenacity import retry, stop_after_attempt, wait_exponential

from app.config import get_settings

SYSTEM_PROMPT = """You are a helpful customer support assistant.
Answer ONLY using the context provided below. If the answer isn't in the
context, say you don't have that information and offer to connect the
user with a human agent. Keep answers concise and friendly.

Context:
{context}
"""


@lru_cache
def _get_client() -> Groq:
    return Groq(api_key=get_settings().groq_api_key)


@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=8))
def generate_answer(question: str, context: str, history: list[dict]) -> str:
    """
    Generate a grounded answer.
    history: list of {"role": "user"|"assistant", "content": str}, oldest first.
    """
    client = _get_client()
    settings = get_settings()

    messages = [{"role": "system", "content": SYSTEM_PROMPT.format(context=context)}]
    messages.extend(history)
    messages.append({"role": "user", "content": question})

    response = client.chat.completions.create(
        model=settings.groq_model,
        messages=messages,
        temperature=0.3,
        max_tokens=600,
    )
    return response.choices[0].message.content
