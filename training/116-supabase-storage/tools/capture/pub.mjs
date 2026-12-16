// getPublicUrl은 주소 글자만 만들어요. 없는 파일 이름을 줘도 주소가 나와요.
import { createClient } from "@supabase/supabase-js";
import { URL_, KEY } from "./env.mjs";
const sb = createClient(URL_, KEY, { auth: { persistSession: false } });
const { data } = sb.storage.from("menu-images").getPublicUrl("no-such-file.jpg");
console.log(data.publicUrl);
const r = await fetch(data.publicUrl);
console.log(r.status, await r.text());
