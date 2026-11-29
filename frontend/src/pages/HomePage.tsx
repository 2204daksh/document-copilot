/** Protected home. */
import { useNavigate } from "react-router-dom"

import { Button } from "@/components/ui/button"
import { supabase } from "@/lib/supabase"
import { useAuth } from "@/lib/auth-context"

export function HomePage() {
  const navigate = useNavigate()
  const { session } = useAuth()

  async function handleSignOut() {
    await supabase.auth.signOut()
    navigate("/login", { replace: true })
  }

  return (
    <main className="mx-auto flex min-h-screen max-w-5xl flex-col gap-6 p-8">
      <header className="flex items-center justify-between">
        <h1 className="text-2xl font-semibold">Document Copilot</h1>
        <Button variant="outline" onClick={handleSignOut}>
          Sign out
        </Button>
      </header>

      <p className="text-muted-foreground">
        You are signed in as{" "}
        <span className="font-medium text-foreground">
          {session?.user.email ?? "…"}
        </span>
        .
      </p>
    </main>
  )
}
