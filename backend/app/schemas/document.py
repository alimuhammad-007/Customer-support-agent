from pydantic import BaseModel


class IngestTextRequest(BaseModel):
    source: str
    content: str


class IngestResponse(BaseModel):
    source: str
    chunks_created: int
