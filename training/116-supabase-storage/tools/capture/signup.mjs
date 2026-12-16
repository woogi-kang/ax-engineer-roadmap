import { createClient } from "@supabase/supabase-js";
import { URL_, KEY, PW } from "./env.mjs";
for (const email of ["a@example.com", "b@example.com"]) {
  const sb = createClient(URL_, KEY, { auth: { persistSession: false } });
  const { data, error } = await sb.auth.signUp({ email, password: PW });
  console.log(email, data.user?.id, error?.message ?? "ok");
}
