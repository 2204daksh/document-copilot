/** Browser Supabase client. Uses only public anon key + user JWT session. */
import { createClient } from "@supabase/supabase-js"

import { supabaseAnonKey, supabaseUrl } from "./env"

export const supabase = createClient(supabaseUrl, supabaseAnonKey)
