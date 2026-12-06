import { useCallback, useEffect, useRef, useState } from "react"
import { useParams } from "react-router-dom"

import { Button } from "@/components/ui/button"
import { supabase } from "@/lib/supabase"
import { useAuth } from "@/lib/auth-context"
import type { ChatThread } from "@/lib/chat"

export function ChatThreadPage() {
  const { threadId } = useParams<{ threadId: string }>()
  const { session, isLoading: authLoading } = useAuth()

  const [streaming, setStreaming] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [threadTitle, setThreadTitle] = useState<string | null>(null)
  const [messages, setMessages] = useState<Array<{ role: string; content: string }>>([])
  const [loadingMessages, setLoadingMessages] = useState(false)
  const [inputValue, setInputValue] = useState("")

  const abortControllerRef = useRef<AbortController | null>(null)

  async function fetchThread(id: string): Promise<ChatThread> {
    const { data: sessionData } = await supabase.auth.getSession()
    const accessToken = sessionData.session?.access_token
    const headers: Record<string, string> = {}
    if (accessToken) headers["Authorization"] = `Bearer ${accessToken}`
    const response = await fetch(
      `${import.meta.env.VITE_API_BASE_URL.replace(/\/+$/, "")}/chat/threads/${id}`,
      { headers },
    )
    if (!response.ok) throw new Error(`Failed to load thread (${response.status})`)
    return response.json()
  }

  async function fetchMessages(id: string): Promise<Array<{ role: string; content: string }>> {
    const { data: sessionData } = await supabase.auth.getSession()
    const accessToken = sessionData.session?.access_token
    const headers: Record<string, string> = {}
    if (accessToken) headers["Authorization"] = `Bearer ${accessToken}`
    const response = await fetch(
      `${import.meta.env.VITE_API_BASE_URL.replace(/\/+$/, "")}/chat/threads/${id}/messages`,
      { headers },
    )
    if (!response.ok) throw new Error(`Failed to load messages (${response.status})`)
    const json = await response.json()
    return json.map((row: { role: string; content: string | null }) => ({
      role: row.role,
      content: row.content ?? "",
    }))
  }

  useEffect(() => {
    if (!threadId || !session) return
    ;(async () => {
      setLoadingMessages(true)
      try {
        const [threadResult, messageResult] = await Promise.all([
          fetchThread(threadId),
          fetchMessages(threadId),
        ])
        setThreadTitle(threadResult.title)
        setMessages(
          messageResult.map((m) => ({
            role: m.role,
            content: m.content ?? "",
          })),
        )
      } catch (err) {
        setError(err instanceof Error ? err.message : "Failed to load thread")
      } finally {
        setLoadingMessages(false)
      }
    })()
  }, [threadId, session])

  const handleSend = useCallback(
    async (content: string) => {
      if (!threadId || !session || !content.trim()) return
      setError(null)
      setMessages((m) => [...m, { role: "user", content }])
      setInputValue("")

      abortControllerRef.current = new AbortController()

      try {
        setStreaming(true)
        const fullText = await streamText(threadId, [
          ...messages,
          { role: "user", content },
        ])
        setMessages((m) => [...m, { role: "assistant", content: fullText }])
      } catch (err) {
        setError(err instanceof Error ? err.message : "Stream failed")
      } finally {
        setStreaming(false)
      }
    },
    [threadId, session, messages],
  )

  function stop() {
    abortControllerRef.current?.abort()
    setStreaming(false)
  }

  if (authLoading) {
    return <div className="flex h-full items-center justify-center">Signing in…</div>
  }

  return (
    <div className="flex h-full flex-col">
      <header className="border-b border-input px-6 py-4 flex items-center justify-between bg-background">
        <div>
          <h1 className="text-lg font-semibold">
            {threadTitle ?? (loadingMessages ? "Loading…" : "Conversation")}
          </h1>
          <p className="text-xs text-muted-foreground">{threadId ?? ""}</p>
        </div>
        <div className="flex items-center gap-2">
          {streaming && (
            <span className="flex items-center gap-1 text-xs text-muted-foreground">
              Streaming…
            </span>
          )}
        </div>
      </header>
      <main className="flex-1 overflow-y-auto p-6 space-y-6 bg-background">
        {error ? (
          <div className="rounded-lg border border-destructive/50 bg-destructive/10 p-4 text-destructive">
            {error}
            <button
              onClick={() => setError(null)}
              className="ml-2 text-xs underline text-primary"
            >
              Dismiss
            </button>
          </div>
        ) : null}
        {messages.length === 0 && !loadingMessages ? (
          <div className="flex flex-col items-center justify-center h-full text-muted-foreground">
            <p>No messages yet. Start a conversation below.</p>
          </div>
        ) : (
          messages.map((m, i) => (
            <div
              key={i}
              className={`flex ${
                m.role === "user" ? "justify-end" : "justify-start"
              } mb-4`}
            >
              <div
                className={`rounded-2xl px-4 py-2 text-sm max-w-[80%] break-words ${
                  m.role === "user"
                    ? "bg-primary text-primary-foreground rounded-tr-none"
                    : "bg-muted text-muted-foreground rounded-tl-none"
                }`}
              >
                {m.content}
              </div>
            </div>
          ))
        )}
      </main>
      <form
        onSubmit={(e) => {
          e.preventDefault()
          handleSend(inputValue)
        }}
        className="border-t border-input p-4 bg-background"
      >
        <div className="flex gap-2">
          <input
            value={inputValue}
            onChange={(e) => setInputValue(e.target.value)}
            placeholder="Type a message…"
            disabled={streaming}
            autoComplete="off"
            spellCheck={false}
            className="flex-1 rounded-md border border-input bg-background px-3 py-2 text-sm focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-0"
          />
          {streaming ? (
            <Button type="button" onClick={() => stop()} variant="outline">
              Stop
            </Button>
          ) : (
            <Button type="submit" disabled={!inputValue.trim()}>
              Send
            </Button>
          )}
        </div>
      </form>
    </div>
  )
}

async function streamText(
  threadId: string,
  messages: Array<{ role: string; content: string }>,
): Promise<string> {
  const { data: sessionData } = await supabase.auth.getSession()
  const accessToken = sessionData.session?.access_token
  const headers: Record<string, string> = { "Content-Type": "application/json" }
  if (accessToken) headers["Authorization"] = `Bearer ${accessToken}`

  const response = await fetch(
    `${import.meta.env.VITE_API_BASE_URL.replace(/\/+$/, "")}/chat/stream`,
    { method: "POST", headers, body: JSON.stringify({ thread_id: threadId, messages }) },
  )

  if (!response.ok) {
    const body = await response.text().catch(() => "")
    throw new Error(`Chat stream failed (${response.status})${body ? ": " + body : ""}`)
  }

  const reader = response.body?.getReader()
  if (!reader) throw new Error("Chat stream had no readable body")

  let fullText = ""
  const decoder = new TextDecoder()
  try {
    while (true) {
      const { done, value } = await reader.read()
      if (done) break
      fullText += decoder.decode(value, { stream: true })
    }
  } finally {
    reader.releaseLock()
  }

  return fullText
}
