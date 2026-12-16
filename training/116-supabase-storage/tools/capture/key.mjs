// 경로 이름 실험: 로그인한 a로 menu-images에 같은 파일을 여러 이름으로 올려 봐요.
import fs from "node:fs";
import { createClient } from "@supabase/supabase-js";
import { URL_, KEY, PW } from "./env.mjs";
const sb = createClient(URL_, KEY, { auth: { persistSession: false } });
await sb.auth.signInWithPassword({ email: "a@example.com", password: PW });
const file = fs.readFileSync(new URL("../captures/files/vanilla.jpg", import.meta.url));
for (const path of ["my photo.jpg", "라떼.jpg", `test-${Date.now()}.jpg`]) {
  const { data, error } = await sb.storage.from("menu-images").upload(path, file, { contentType: "image/jpeg" });
  console.log(JSON.stringify(path), "->", error ? `error: ${error.message}` : `ok: ${data.path}`);
}
