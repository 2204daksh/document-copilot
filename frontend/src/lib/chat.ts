/** Chat domain — threads and messages via the backend API. */
import type { UIMessage } from "ai"

import { api } from "./api"

export interface ChatThread {
  id: string
  title: string
  created_at: string
  updated_at: string
}

export interface ChatMessage {
  id: string
  thread_id: string
  role: "user" | "assistant" | "system"
  content: string | null
  message_parts: Array<{ type: string; text: string }> | null
  sequence: number
  created_at: string
  updated_at: string
}

export async function listThreads(): Promise<ChatThread[]> {
  return api.get<ChatThread[]>("/chat/threads")
}

export async function createThread(title: string): Promise<ChatThread> {
  return api.post<ChatThread>("/chat/threads", { title })
}

export async function getThread(threadId: string): Promise<ChatThread> {
  return api.get<ChatThread>(`/chat/threads/${threadId}`)
}

export async function listMessages(threadId: string): Promise<ChatMessage[]> {
  return api.get<ChatMessage[]>(`/chat/threads/${threadId}/messages`)
}

/** Map a backend ChatMessage into an AI SDK UIMessage for rendering. */
export function toUiMessage(message: ChatMessage): UIMessage {
  return {
    id: message.id,
    role: message.role as UIMessage["role"],
    parts: [{ type: "text", text: message.content ?? "" }],
  }
}
