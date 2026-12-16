// .env.local을 읽어 process.env에 넣어요(캡처 스크립트용).
import fs from "node:fs";
for (const l of fs.readFileSync(new URL("../.env.local", import.meta.url), "utf8").split("\n")) {
  const m = l.match(/^([A-Z_]+)=(.*)$/);
  if (m) process.env[m[1]] ??= m[2];
}
export const URL_ = process.env.NEXT_PUBLIC_SUPABASE_URL;
export const KEY = process.env.NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY;
// 테스트 계정 비밀번호는 저장소에 두지 않아요. 실행할 때 TEST_PW로 넘겨요.
export const PW = process.env.TEST_PW;
