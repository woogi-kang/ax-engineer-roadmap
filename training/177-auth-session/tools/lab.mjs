// 눌러 보기 장의 표를 만들어요. 3단계 auth.mjs를 그대로 불러 쿠키 다섯 개를 넣고 돌아온 값을 tools/out/lab.json에 남겨요.
//   node tools/lab.mjs
import { readFileSync, writeFileSync } from "node:fs";
import path from "node:path";

process.env.SESSION_SECRET = "cafe-key";
const SRC = readFileSync(path.join(import.meta.dirname, "stages/3/auth.mjs"), "utf8");
const drop = (src, ...lines) => lines.reduce((t, l) => {
  if (!t.includes(l)) throw new Error(`auth.mjs에 이 줄이 없어요: ${l}`);
  return t.replace(l, "");
}, src);
const SIGN = ["  if (received.length !== expected.length) return null;\n", "  if (!timingSafeEqual(received, expected)) return null;\n"];
const LIFE = "  if (Number(expires) <= Date.now() / 1000) return null;\n";
const load = (src) => import("data:text/javascript;base64," + Buffer.from(src).toString("base64"));
const check = { none: await load(drop(SRC, ...SIGN, LIFE)), sign: await load(drop(SRC, LIFE)), both: await load(SRC) };

const value = (cookie) => cookie.match(/session=([^;]+)/)[1];
const now = Date.now;
const real = value(check.both.sessionCookie("a"));
Date.now = () => now() - 2 * 60 * 60 * 1000;
const old = value(check.both.sessionCookie("a"));
Date.now = now;
const [id, exp, sig] = real.split(".");
const cookies = { same: real, name: `b.${exp}.${sig}`, late: `${id}.${Number(exp) + 86400}.${sig}`, cut: `${id}.${exp}`, old };

const out = {};
for (const [k, m] of Object.entries(check)) out[k] = Object.fromEntries(Object.entries(cookies).map(([c, v]) => [c, m.getUser({ headers: { cookie: `session=${v}` } })]));
writeFileSync(path.join(import.meta.dirname, "out/lab.json"), JSON.stringify(out, null, 2) + "\n");
console.log(out);
