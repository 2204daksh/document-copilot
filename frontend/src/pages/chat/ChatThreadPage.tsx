import { useEffect, useState } from "react"
import { useChat } from "@ai-sdk/react"
import { useParams } from "react-router-dom"

import { Button } from "@/components/ui/button"
import { useAuth } from "@/lib/auth-context"
import { useChatTransport } from "@/lib/chat-transport"
import { getThread, listMessages, toUiMessage } from "@/lib/chat"

export function ChatThreadPage() {
  const { threadId } = useParams<{ threadId: string }>()
  const { session, isLoading: authLoading } = useAuth()
  const transport = useChatTransport(threadId ?? "")

  const [threadTitle, setThreadTitle] = useState<string | null>(null)
  const [loadingMessages, setLoadingMessages] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [inputValue, setInputValue] = useState("")

  const {
    messages,
    sendMessage,
    status,
    error: chatError,
    stop,
    setMessages,
  } = useChat({
    id: threadId ?? "",
    transport,
    messages: [],
    onFinish: () => {
      // assistant message completed
    },
  })

  const isBusy = status === "submitted" || status === "streaming"

  useEffect(() => {
    if (!threadId || !session) return
    let cancelled = false
    ;(async () => {
      setLoadingMessages(true)
      try {
        const [threadResult, messageResult] = await Promise.all([
          getThread(threadId),
          listMessages(threadId),
        ])
        if (!cancelled) {
          setThreadTitle(threadResult.title)
          setMessages(messageResult.map(toUiMessage))
        }
      } catch (err) {
        if (!cancelled) setError(err instanceof Error ? err.message : "Failed to load thread")
      } finally {
        if (!cancelled) setLoadingMessages(false)
      }
    })()
    return () => { cancelled = true }
  }, [threadId, session, setMessages])

  const handleSend = (text: string) => {
    if (!text.trim()) return
    setError(null)
    sendMessage({ text })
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
          {isBusy && (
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
        {chatError ? (
          <div className="rounded-lg border border-destructive/50 bg-destructive/10 p-4 text-destructive">
            {chatError.message}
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
          messages.map((m) => (
            <div
              key={m.id}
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
                {m.parts.find((p) => p.type === "text")?.text ?? ""}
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
            disabled={isBusy}
            autoComplete="off"
            spellCheck={false}
            className="flex-1 rounded-md border border-input bg-background px-3 py-2 text-sm focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-0"
          />
          {isBusy ? (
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
