import { createClient } from "@supabase/supabase-js";

// A sessão (login) fica guardada no navegador e é renovada sozinha.
export const supabase = createClient(
  import.meta.env.VITE_SUPABASE_URL,
  import.meta.env.VITE_SUPABASE_KEY,
);
