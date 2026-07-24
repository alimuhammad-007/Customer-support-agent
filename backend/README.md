# AI Customer Support Agent — Backend

RAG-powered support agent. Single FastAPI core serves both a **web chat widget**
and **WhatsApp** — same retrieval + LLM logic, different channel adapters.

## Architecture

```
app/
├── main.py                  # FastAPI app, wires routers together
├── config.py                 # typed settings (reads .env)
├── core/
│   ├── embeddings.py          # FastEmbed (local, free) — text -> vector
│   └── llm.py                 # Groq chat completion
├── db/
│   ├── supabase_client.py     # Supabase client singleton
│   └── schema.sql              # run once in Supabase SQL editor
├── services/
│   ├── ingestion.py            # chunk -> embed -> store pipeline
│   ├── retrieval.py            # vector similarity search
│   ├── chat_service.py         # shared RAG core (both channels call this)
│   └── whatsapp_service.py     # Meta Graph API I/O
├── schemas/                   # Pydantic request/response models
└── api/routes/
    ├── documents.py            # POST /documents/ingest-text, /ingest-pdf
    ├── chat.py                 # POST /chat  (web widget)
    └── whatsapp.py             # GET/POST /whatsapp/webhook
```

## Setup

1. **Supabase**
   - Create a project at supabase.com
   - Open SQL Editor → paste and run `app/db/schema.sql`
   - Copy your Project URL and `service_role` key (Settings → API)

2. **Groq**
   - Get an API key from console.groq.com

3. **WhatsApp Business API** (Meta)
   - Create a Meta App → add WhatsApp product
   - Get a temporary access token + phone number ID from the WhatsApp
     Getting Started page
   - Set `WHATSAPP_VERIFY_TOKEN` to any random string you choose — you'll
     enter this same value when registering the webhook URL in the Meta
     App Dashboard

4. **Environment**
   ```bash
   cp .env.example .env
   # fill in all values
   ```

5. **Install & run**
   ```bash
   python -m venv venv
   source venv/bin/activate        # Windows: venv\Scripts\activate
   pip install -r requirements.txt
   uvicorn app.main:app --reload --port 8000
   ```

6. **Verify**
   - http://localhost:8000/health → `{"status": "ok"}`
   - http://localhost:8000/docs → interactive API docs (Swagger)

## Testing the pipeline

**1. Ingest a document:**
```bash
curl -X POST http://localhost:8000/documents/ingest-text \
  -H "Content-Type: application/json" \
  -d '{"source": "faq.txt", "content": "Our return policy allows returns within 30 days of purchase with a valid receipt."}'
```

**2. Ask a question (web channel):**
```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"session_id": "test-session-1", "message": "What is your return policy?"}'
```

**3. WhatsApp webhook** (after deploying — Meta requires a public HTTPS URL):
   - In Meta App Dashboard → WhatsApp → Configuration → Webhook
   - Callback URL: `https://your-deployed-url.com/whatsapp/webhook`
   - Verify Token: same value as `WHATSAPP_VERIFY_TOKEN` in your `.env`
   - Subscribe to the `messages` field
   - Message any WhatsApp number connected to your test app — the bot replies automatically

## Deployment

Recommended: **Railway** or **Render** (both have free tiers, support FastAPI
out of the box, give you a public HTTPS URL needed for the WhatsApp webhook).

```bash
# Railway example
railway init
railway up
```

Set all `.env` values as environment variables in your hosting dashboard —
never commit `.env` to git.

## Next steps (not yet built)

- `frontend/` — Next.js chat widget (calls `POST /chat`)
- Rate limiting on `/chat` and `/documents/*`
- Streaming responses (Server-Sent Events) instead of waiting for full answer
- Admin endpoint to list/delete ingested documents
