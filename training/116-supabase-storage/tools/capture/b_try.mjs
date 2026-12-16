// b로 로그인해서 a의 영수증 경로를 열어 봐요. 앱 코드가 아니라 확인용 스크립트예요.
import fs from "node:fs";
import { createClient } from "@supabase/supabase-js";
import { URL_, KEY, PW } from "./env.mjs";
const aPath = process.argv[2];               // a의 영수증 경로: <a 아이디>/<올린 시각>.png
const aId = aPath.split("/")[0];
const sb = createClient(URL_, KEY, { auth: { persistSession: false } });
await sb.auth.signInWithPassword({ email: "b@example.com", password: PW });

const signed = await sb.storage.from("receipts").createSignedUrl(aPath, 60);
console.log("createSignedUrl:", signed.error ? `error ${signed.error.message}` : signed.data.signedUrl.slice(0, 60));

const listed = await sb.storage.from("receipts").list(aId);
console.log("list:", JSON.stringify(listed.data), listed.error?.message ?? "");

const up = await sb.storage.from("receipts").upload(`${aId}/from-b.png`, fs.readFileSync(new URL("../captures/files/receipt.png", import.meta.url)), { contentType: "image/png" });
console.log("upload:", up.error ? `error ${up.error.message}` : up.data.path);

const pub = sb.storage.from("receipts").getPublicUrl(aPath).data.publicUrl;
const r = await fetch(pub);
console.log("getPublicUrl 주소를 열면:", r.status, await r.text());
