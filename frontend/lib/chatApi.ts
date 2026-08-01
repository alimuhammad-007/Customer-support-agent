const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export interface SourceRef {
  source: string;
  similarity: number;
}

export interface ChatResponse {
  answer: string;
  sources: SourceRef[];
}

export class ChatApiError extends Error {}

export async function sendChatMessage(
  sessionId: string,
  message: string
): Promise<ChatResponse> {
  const response = await fetch(`${API_URL}/chat`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ session_id: sessionId, message }),
  });

  if (!response.ok) {
    throw new ChatApiError(`Chat request failed with status ${response.status}`);
  }

  return response.json();
}

/** Stable per-browser-tab session id, persisted for the tab's lifetime. */
export function getOrCreateSessionId(): string {
  const KEY = "apex_support_session_id";
  const existing = sessionStorage.getItem(KEY);
  if (existing) return existing;

  const id = crypto.randomUUID();
  sessionStorage.setItem(KEY, id);
  return id;
}
