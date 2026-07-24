"""WhatsApp Business API (Meta Graph API) adapter — thin I/O layer only."""
import httpx

from app.config import get_settings

GRAPH_API_VERSION = "v21.0"


async def send_whatsapp_message(to: str, text: str) -> None:
    settings = get_settings()
    url = (
        f"https://graph.facebook.com/{GRAPH_API_VERSION}/"
        f"{settings.whatsapp_phone_number_id}/messages"
    )
    headers = {"Authorization": f"Bearer {settings.whatsapp_access_token}"}
    payload = {
        "messaging_product": "whatsapp",
        "to": to,
        "type": "text",
        "text": {"body": text},
    }

    async with httpx.AsyncClient(timeout=10.0) as client:
        response = await client.post(url, headers=headers, json=payload)
        response.raise_for_status()


def extract_incoming_message(webhook_payload: dict) -> tuple[str, str] | None:
    """
    Parse a Meta webhook POST body.
    Returns (sender_phone_number, message_text) or None if the payload
    isn't a plain text user message (e.g. delivery receipts, media, etc.).
    """
    try:
        entry = webhook_payload["entry"][0]
        change = entry["changes"][0]["value"]
        messages = change.get("messages")
        if not messages:
            return None  # status update / receipt, not a user message

        message = messages[0]
        if message.get("type") != "text":
            return None  # skip non-text for now (media, buttons, etc.)

        sender = message["from"]
        text = message["text"]["body"]
        return sender, text
    except (KeyError, IndexError):
        return None
