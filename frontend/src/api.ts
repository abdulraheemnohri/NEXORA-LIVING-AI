export type Health = { status: string; service: string };
export type Message = { role: "user" | "assistant"; content: string };
export type Conversation = { conversation_id: string; updated_at: string; message_count: number };
export type ChatResult = { conversation_id: string; response: string; model: string; mode: string };

const DEFAULT_API = "http://127.0.0.1:8000";
export function getApiBase(): string {
  const saved = localStorage.getItem("nexora.apiBase");
  return (saved || DEFAULT_API).trim().replace(/\/+$/, "");
}
export function setApiBase(value: string): void {
  localStorage.setItem("nexora.apiBase", value.trim().replace(/\/+$/, ""));
}
async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${getApiBase()}${path}`, {
    ...init,
    headers: { "Content-Type": "application/json", ...init?.headers },
  });
  const payload = await response.json().catch(() => ({}));
  if (!response.ok) {
    const detail = typeof payload.detail === "string" ? payload.detail : `Request failed (${response.status})`;
    throw new Error(detail);
  }
  return payload as T;
}
export const api = {
  health: () => request<Health>("/api/health"),
  conversations: () => request<{ items: Conversation[] }>("/api/conversations"),
  conversation: (id: string) => request<{ conversation_id: string; messages: Message[] }>(`/api/conversations/${encodeURIComponent(id)}`),
  chat: (message: string, conversationId: string) =>
    request<ChatResult>("/api/chat", { method: "POST", body: JSON.stringify({ message, conversation_id: conversationId }) }),
};
