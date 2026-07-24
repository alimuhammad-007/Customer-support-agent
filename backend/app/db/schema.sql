-- ============================================================
-- AI Customer Support Agent — Supabase schema
-- Run this once in the Supabase SQL Editor before starting the app.
-- ============================================================

-- 1. Enable pgvector
create extension if not exists vector;

-- 2. Document chunks (the RAG knowledge base)
create table if not exists document_chunks (
    id           uuid primary key default gen_random_uuid(),
    source       text not null,              -- filename or URL the chunk came from
    content      text not null,              -- the actual chunk text
    embedding    vector(384) not null,       -- fastembed bge-small-en-v1.5 = 384 dims
    metadata     jsonb default '{}'::jsonb,  -- page number, section, etc.
    created_at   timestamptz default now()
);

-- Vector similarity index (IVFFlat — good default for small/medium datasets)
create index if not exists document_chunks_embedding_idx
    on document_chunks using ivfflat (embedding vector_cosine_ops)
    with (lists = 100);

-- 3. Conversations — one row per channel session (web session id or WA phone number)
create table if not exists conversations (
    id           uuid primary key default gen_random_uuid(),
    channel      text not null check (channel in ('web', 'whatsapp')),
    external_id  text not null,              -- browser session id OR WhatsApp phone number
    created_at   timestamptz default now(),
    unique (channel, external_id)
);

-- 4. Messages — full conversation history, used for multi-turn context
create table if not exists messages (
    id               uuid primary key default gen_random_uuid(),
    conversation_id  uuid references conversations(id) on delete cascade,
    role             text not null check (role in ('user', 'assistant')),
    content          text not null,
    created_at       timestamptz default now()
);

create index if not exists messages_conversation_idx on messages (conversation_id, created_at);

-- 5. Similarity search function — called from the retrieval service via RPC
create or replace function match_document_chunks (
    query_embedding vector(384),
    match_count int default 4
)
returns table (
    id uuid,
    source text,
    content text,
    metadata jsonb,
    similarity float
)
language sql stable
as $$
    select
        document_chunks.id,
        document_chunks.source,
        document_chunks.content,
        document_chunks.metadata,
        1 - (document_chunks.embedding <=> query_embedding) as similarity
    from document_chunks
    order by document_chunks.embedding <=> query_embedding
    limit match_count;
$$;
