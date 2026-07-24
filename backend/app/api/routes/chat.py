from fastapi import APIRouter

from app.schemas.chat import ChatRequest, ChatResponse, SourceRef
from app.services.chat_service import handle_message

router = APIRouter(prefix="/chat", tags=["chat"])


@router.post("", response_model=ChatResponse)
def chat_endpoint(payload: ChatRequest) -> ChatResponse:
    result = handle_message(
        channel="web",
        external_id=payload.session_id,
        message=payload.message,
    )
    return ChatResponse(
        answer=result["answer"],
        sources=[SourceRef(**s) for s in result["sources"]],
    )
