import { Outlet } from "react-router-dom"

import { ThreadSidebar } from "./ThreadSidebar"

export function ChatLayout() {
  return (
    <div className="flex h-screen bg-background">
      <ThreadSidebar />
      <main className="flex-1 overflow-hidden flex flex-col">
        <Outlet />
      </main>
    </div>
  )
}
