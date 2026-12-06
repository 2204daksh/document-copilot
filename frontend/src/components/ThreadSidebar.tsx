import { useEffect, useState } from "react"
import { Link, useNavigate } from "react-router-dom"

import { Button } from "@/components/ui/button"
import { useAuth } from "@/lib/auth-context"
import { createThread, listThreads, type ChatThread } from "@/lib/chat"

export function ThreadSidebar() {
  const [threads, setThreads] = useState<ChatThread[]>([])
  const [loading, setLoading] = useState(true)
  const navigate = useNavigate()
  const { session } = useAuth()

  useEffect(() => {
    let cancelled = false
    if (!session) return
    listThreads()
      .then((t) => {
        if (!cancelled) setThreads(t)
      })
      .finally(() => {
        if (!cancelled) setLoading(false)
      })
    return () => {
      cancelled = true
    }
  }, [session])

  async function handleNewChat() {
    const thread = await createThread("New chat")
    navigate(`/chat/${thread.id}`)
  }

  return (
    <aside className="border-r border-border bg-muted/40 h-full flex flex-col gap-3 p-4">
      <Button onClick={handleNewChat} className="w-full">
        New chat
      </Button>
      {loading ? (
        <p className="text-xs text-muted-foreground">Loading…</p>
      ) : threads.length === 0 ? (
        <p className="text-xs text-muted-foreground">No conversations yet.</p>
      ) : (
        <div className="space-y-1">
          {threads.map((thread) => (
            <Link
              key={thread.id}
              to={`/chat/${thread.id}`}
              className="block px-3 py-2 text-sm rounded-md hover:bg-accent text-foreground"
            >
              {thread.title}
            </Link>
          ))}
        </div>
      )}
    </aside>
  )
}
