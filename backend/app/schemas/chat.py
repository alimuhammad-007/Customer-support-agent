from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    session_id: str = Field(..., description="Browser-generated session id, stable per visitor")
    message: str = Field(..., min_length=1, max_length=2000)


class SourceRef(BaseModel):
    source: str
    similarity: float


class ChatResponse(BaseModel):
    answer: str
    sources: list[SourceRef] = []
