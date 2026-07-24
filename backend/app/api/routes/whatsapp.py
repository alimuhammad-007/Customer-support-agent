import logging

from fastapi import APIRouter, HTTPException, Request, Response

from app.config import get_settings
from app.services.chat_service import handle_message
from app.services.whatsapp_service import extract_incoming_message, send_whatsapp_message

router = APIRouter(prefix="/whatsapp", tags=["whatsapp"])
logger = logging.getLogger(__name__)


@router.get("/webhook")
def verify_webhook(
    hub_mode: str | None = None,
    hub_verify_token: str | None = None,
    hub_challenge: str | None = None,
) -> Response:
    """
    Meta calls this once when you register the webhook URL in the
    App Dashboard. Must echo back hub.challenge if the token matches.
    """
    settings = get_settings()
    if hub_mode == "subscribe" and hub_verify_token == settings.whatsapp_verify_token:
        return Response(content=hub_challenge, media_type="text/plain")
    raise HTTPException(status_code=403, detail="Verification token mismatch.")


@router.post("/webhook")
async def receive_message(request: Request) -> dict:
    """
    Meta POSTs every incoming message/event here.
    Always return 200 fast — Meta retries aggressively on non-200 responses,
    so errors are logged, not raised, to avoid duplicate-message storms.
    """
    payload = await request.json()

    parsed = extract_incoming_message(payload)
    if parsed is None:
        return {"status": "ignored"}  # e.g. delivery receipt, non-text message

    sender_phone, text = parsed

    try:
        result = handle_message(channel="whatsapp", external_id=sender_phone, message=text)
        await send_whatsapp_message(to=sender_phone, text=result["answer"])
    except Exception:
        logger.exception("Failed to process WhatsApp message from %s", sender_phone)

    return {"status": "received"}
