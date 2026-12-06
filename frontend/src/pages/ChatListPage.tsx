/** Chat list home — shown when no thread is selected. */
export function ChatListPage() {
  return (
    <div className="flex h-full flex-col items-center justify-center p-8 text-center">
      <h2 className="text-2xl font-semibold">Document Copilot</h2>
      <p className="text-muted-foreground mt-2 max-w-md">
        Select a conversation from the sidebar, or start a new one.
      </p>
    </div>
  )
}
