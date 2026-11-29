/** Single source of truth for Vite env. Never read import.meta.env.X directly. */

function required(name: string, value: string | undefined): string {
  if (!value) {
    throw new Error(`Missing required env var: ${name}`)
  }
  return value
}

export const apiBaseUrl = required("VITE_API_BASE_URL", import.meta.env.VITE_API_BASE_URL)
export const supabaseUrl = required("VITE_SUPABASE_URL", import.meta.env.VITE_SUPABASE_URL)
export const supabaseAnonKey = required(
  "VITE_SUPABASE_ANON_KEY",
  import.meta.env.VITE_SUPABASE_ANON_KEY,
)
