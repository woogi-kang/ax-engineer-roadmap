const { createClient } = await import(process.env.SUPA_JS ?? "@supabase/supabase-js");
import fs from "node:fs";
const URL = process.env.API, KEY = process.env.KEY, IMG = process.env.IMG;
const e = (x) => x && { message: x.message, status: x.status, statusCode: x.statusCode };
const out = {};
const sb = createClient(URL, KEY, { auth: { persistSession: false } });
await sb.auth.signInWithPassword({ email: "a@example.com", password: "password123" });
const step = process.argv[3];
if (step === "big") {
  const r = await sb.storage.from("menu-images").upload("big.png", fs.readFileSync(`${IMG}/big.bin`), { contentType: "image/png" });
  out.big60mb = { data: r.data, error: e(r.error) };
} else {
  let r = await sb.storage.from("menu-images").upload("two-mb.png", fs.readFileSync(`${IMG}/two-mb.png`), { contentType: "image/png" });
  out.bucketLimit1mb = { data: r.data, error: e(r.error) };
  r = await sb.storage.from("menu-images").upload("note.txt", "hello", { contentType: "text/plain" });
  out.mimeNotAllowed = { data: r.data, error: e(r.error) };
}
fs.writeFileSync(process.argv[2], JSON.stringify(out, null, 2));
console.log(JSON.stringify(out, null, 2));
