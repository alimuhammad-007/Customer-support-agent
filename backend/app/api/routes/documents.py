from fastapi import APIRouter, HTTPException, UploadFile

from app.schemas.document import IngestResponse, IngestTextRequest
from app.services.ingestion import extract_pdf_text, ingest_text

router = APIRouter(prefix="/documents", tags=["documents"])


@router.post("/ingest-text", response_model=IngestResponse)
def ingest_text_endpoint(payload: IngestTextRequest) -> IngestResponse:
    count = ingest_text(payload.source, payload.content)
    if count == 0:
        raise HTTPException(status_code=400, detail="No content to ingest.")
    return IngestResponse(source=payload.source, chunks_created=count)


@router.post("/ingest-pdf", response_model=IngestResponse)
async def ingest_pdf_endpoint(file: UploadFile) -> IngestResponse:
    if file.content_type != "application/pdf":
        raise HTTPException(status_code=400, detail="File must be a PDF.")

    file_bytes = await file.read()
    text = extract_pdf_text(file_bytes)
    count = ingest_text(source=file.filename, content=text)

    if count == 0:
        raise HTTPException(status_code=400, detail="Could not extract text from PDF.")
    return IngestResponse(source=file.filename, chunks_created=count)
