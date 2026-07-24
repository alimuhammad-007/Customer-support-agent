from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import chat, documents, whatsapp
from app.config import get_settings

settings = get_settings()

app = FastAPI(
    title="AI Customer Support Agent",
    description="RAG-powered support agent — web widget + WhatsApp, shared core.",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(documents.router)
app.include_router(chat.router)
app.include_router(whatsapp.router)


@app.get("/health")
def health_check() -> dict:
    return {"status": "ok"}
