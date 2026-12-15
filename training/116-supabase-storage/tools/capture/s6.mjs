const { createClient } = await import(process.env.SUPA_JS ?? "@supabase/supabase-js");
import fs from "node:fs";
const URL = process.env.API, KEY = process.env.KEY;
const sb = createClient(URL, KEY, { auth: { persistSession: false } });
await sb.auth.signInWithPassword({ email: "a@example.com", password: "password123" });
const r = await sb.from("menus").update({ image_path: "1-test.png" }).eq("id", 1).select();
const out = { updateNoPolicy: { data: r.data, error: r.error, status: r.status, count: r.count } };
fs.writeFileSync(process.argv[2], JSON.stringify(out, null, 2)); console.log(JSON.stringify(out, null, 2));
