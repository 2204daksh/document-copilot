import { useMemo } from "react"
import { DefaultChatTransport } from "ai"

import { getAccessToken } from "@/lib/api"
import { apiBaseUrl } from "@/lib/env"

/**
 * Convert a plain-text response stream into the AI SDK data-stream format
 * (data: { ... }\n\n) so DefaultChatTransport can parse text-delta chunks.
 */
function toDataStream(stream: ReadableStream<Uint8Array>): ReadableStream<Uint8Array> {
  const encoder = new TextEncoder()
  const decoder = new TextDecoder()
  let buffer = ""

  async function* transform() {
    const reader = stream.getReader()
    try {
      while (true) {
        const { done, value } = await reader.read()
        if (done) break
        buffer += decoder.decode(value, { stream: true })
        const chunk = buffer
        buffer = ""
        if (chunk) {
          const data = JSON.stringify({ type: "text-delta", text: chunk })
          yield encoder.encode(`data: ${data}\n\n`)
        }
      }
    } finally {
      reader.releaseLock()
    }
  }

  return new ReadableStream<Uint8Array>({
    async start(controller) {
      for await (const chunk of transform()) {
        controller.enqueue(chunk)
      }
      controller.close()
    },
  })
}

export function useChatTransport(threadId: string) {
  return useMemo(
    () =>
      new DefaultChatTransport({
        api: `${apiBaseUrl}/chat/stream`,
        headers: async (): Promise<Record<string, string>> => {
          const token = await getAccessToken()
          return token ? { Authorization: `Bearer ${token}` } : {}
        },
        prepareSendMessagesRequest: ({ messages }) => ({
          body: { thread_id: threadId, messages },
        }),
        fetch: async (input, init) => {
          const response = await fetch(input, init)
          if (!response.ok || !response.body) {
            return response
          }
          return new Response(toDataStream(response.body), {
            status: response.status,
            statusText: response.statusText,
            headers: { "content-type": "text/event-stream" },
          })
        },
      }),
    [threadId],
  )
}
