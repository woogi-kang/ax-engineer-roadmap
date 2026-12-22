// 슬라이드와 해설에 나오는 터미널 출력을 실제로 실행해서 tools/out/에 남겨요.
//   node tools/demo.mjs 작업폴더          빈 폴더에 단계마다 파일을 놓고 서버를 켜서 curl을 쳐요
//   node tools/demo.mjs 작업폴더 --check  실행한 결과가 tools/out/과 같은지만 봐요
// 시각, 만료 초, 서명, 소금은 돌릴 때마다 달라서 --check는 그 자리를 가리고 견줘요.
// 비밀 키는 돌릴 때마다 새로 만들고 출력에 남기지 않아요. 서버는 4100번 포트에서 켜고 끝나면 이 스크립트가 끄고 가요.
import { execFileSync, spawn } from "node:child_process";
import { cpSync, existsSync, mkdirSync, readFileSync, readdirSync, writeFileSync } from "node:fs";
import path from "node:path";
import { setTimeout as sleep } from "node:timers/promises";

const HERE = import.meta.dirname;
const DIR = path.resolve(process.argv[2]);
const CHECK = process.argv.includes("--check");
const URL_ = "http://localhost:4100";
mkdirSync(DIR, { recursive: true });
if (readdirSync(DIR).length) throw new Error(`작업 폴더가 비어 있지 않아요: ${DIR}`);
const env = { PATH: `${path.dirname(process.execPath)}:/usr/bin:/bin`, HOME: DIR, LANG: "ko_KR.UTF-8" };
writeFileSync(path.join(DIR, ".curlrc"), "silent\n"); // 파이프로 받으면 curl이 진행 표시를 섞어요. 화면에서 칠 때는 안 나오는 글이라 꺼요
const bad = [];
let server = null;

const stage = (n) => cpSync(n === 1 ? path.join(HERE, "../start") : path.join(HERE, "stages", String(n)), DIR, { recursive: true });
const edit = (file, a, b) => {
  const t = readFileSync(path.join(DIR, file), "utf8");
  if (!t.includes(a)) throw new Error(`${file}에 ${a}가 없어요`);
  writeFileSync(path.join(DIR, file), t.replace(a, b));
};

async function up() {
  if (server) {
    server.kill();
    await new Promise((r) => server.once("exit", r));
  }
  server = spawn(process.execPath, [...(existsSync(path.join(DIR, ".env")) ? ["--env-file=.env"] : []), "server.mjs"], { cwd: DIR, env, stdio: ["ignore", "pipe", "inherit"] });
  await new Promise((r) => server.stdout.once("data", r));
}

const mask = (t) => t
  .replace(/^Date: .*$/gm, "Date: -").replace(/\d{10}\.[\w-]{43}/g, "만료.서명")
  .replace(/(salt|hash): '[0-9a-f]+'/g, "$1: '-'")
  .replace(/^    at .*\n/gm, "").replace(/^Node\.js v.*$/gm, "Node.js");

function run(cmd) {
  try {
    return execFileSync("bash", ["--norc", "-c", `${cmd} 2>&1`], { cwd: DIR, env, encoding: "utf8" });
  } catch (err) {
    return err.stdout;
  }
}

function save(name, ...cmds) {
  let text = "";
  for (const c of cmds) {
    let o = run(c).replaceAll("\r\n", "\n").replaceAll(DIR, "/Users/haneul/practice/login-lab");
    if (o && !o.endsWith("\n")) o += "\n";
    text += `$ ${c}\n${o}`;
  }
  const f = path.join(HERE, "out", `${name}.txt`);
  if (!CHECK) writeFileSync(f, text);
  else if (!existsSync(f) || mask(readFileSync(f, "utf8")) !== mask(text)) bad.push(name), console.log(`--- ${name}\n${text}`);
  return text;
}

const login = (u) => `curl -c ${u}.txt -d "user=${u}&password=pw-${u}" ${URL_}/login`;

try {
  // 1. 주소의 이름을 믿는 서버. 수강생이 받는 start/ 그대로예요
  stage(1);
  await up();
  save("query", `curl "${URL_}/my-orders?user=a"`, `curl "${URL_}/my-orders?user=b"`);

  // 2. 이름을 그대로 넣은 쿠키
  stage(2);
  await up();
  save("nocookie", `curl -i ${URL_}/my-orders`);
  save("login", `curl -i -d "user=a&password=pw-a" ${URL_}/login`);
  save("wrong", `curl -d "user=a&password=1234" ${URL_}/login`, `curl -d "user=zz&password=1234" ${URL_}/login`);
  save("jar", login("a"), `curl -b a.txt ${URL_}/my-orders`);
  save("forge", `curl -b "session=a" ${URL_}/my-orders`, `curl -b "session=b" ${URL_}/my-orders`);

  // 3. 서명
  stage(3);
  save("sign", "node try-sign.mjs");
  save("nosecret", "node server.mjs");
  run(`node -p "'SESSION_SECRET=' + require('node:crypto').randomBytes(32).toString('hex')" > .env`);
  run("echo ADMIN_USER_ID=boss >> .env");
  save("envfile", `sed "s/=[0-9a-f]\\{64\\}$/=(64글자)/" .env`);
  await up();
  save("signed", `curl -i -c a.txt -d "user=a&password=pw-a" ${URL_}/login`);
  const token = readFileSync(path.join(DIR, "a.txt"), "utf8").match(/session\t(\S+)/)[1];
  const [, exp, sig] = token.split(".");
  save("forged", `curl -b "session=${token}" ${URL_}/my-orders`, `curl -b "session=b.${exp}.${sig}" ${URL_}/my-orders`, `curl -b "session=a.${Number(exp) + 86400}.${sig}" ${URL_}/my-orders`, `curl -b "session=b" ${URL_}/my-orders`);
  edit("auth.mjs", "const LIFE = 60 * 60;", "const LIFE = 5;");
  await up();
  save("expired", login("a"), `curl -b a.txt ${URL_}/my-orders`, "sleep 6", `curl -b a.txt ${URL_}/my-orders`);
  edit("auth.mjs", "const LIFE = 5;", "const LIFE = 60 * 60;");

  // 4. 남의 주문이 보이는 서버
  stage(4);
  await up();
  save("open", login("a"), `curl -b a.txt ${URL_}/orders/1`, `curl -b a.txt ${URL_}/orders/2`);

  // 남의 주문에 403을 보내면 번호가 있다는 것이 드러나요
  edit("server.mjs", 'if (!order) return send(res, 404, { error: "없는 주문이에요" });', 'if (!order) return send(res, 404, { error: "없는 주문이에요" });\n    if (order.userId !== user) return send(res, 403, { error: "내 주문이 아니에요" });');
  await up();
  save("leak", `curl -w "%{http_code}\\n" -b a.txt ${URL_}/orders/2`, `curl -w "%{http_code}\\n" -b a.txt ${URL_}/orders/99`);

  // 5. 주인 확인
  stage(5);
  await up();
  save("owner", `curl -w "%{http_code}\\n" -b a.txt ${URL_}/orders/1`, `curl -w "%{http_code}\\n" -b a.txt ${URL_}/orders/2`, `curl -w "%{http_code}\\n" -b a.txt ${URL_}/orders/99`);
  run(login("boss"));
  save("boss", `curl -w "%{http_code}\\n" ${URL_}/orders`, `curl -w "%{http_code}\\n" -b a.txt ${URL_}/orders`, login("boss"), `curl -w "%{http_code}\\n" -b boss.txt ${URL_}/orders`);

  // 6. 쿠키 속성과 로그아웃
  stage(6);
  await up();
  save("attrs", `curl -i -c a.txt -d "user=a&password=pw-a" ${URL_}/login`);
  save("logout", "cp a.txt copy.txt", `curl -b a.txt -c a.txt -X POST ${URL_}/logout`, `curl -b a.txt ${URL_}/my-orders`, `curl -b copy.txt ${URL_}/my-orders`);

  // 7. 비밀번호
  stage(7);
  await up();
  save("adduser", "node add-user.mjs a pw-a", "node add-user.mjs b pw-b", "node add-user.mjs boss pw-boss");
  save("same", "node add-user.mjs c pw-a", "node -p \"JSON.parse(fs.readFileSync('users.json')).filter((u) => 'ac'.includes(u.id))\"");
  save("scrypt", login("a"), `curl -b a.txt ${URL_}/my-orders`, `curl -d "user=a&password=1234" ${URL_}/login`);
  cpSync(path.join(HERE, "stages", "try-jwt.mjs"), path.join(DIR, "try-jwt.mjs"));
  save("jwt", "node try-jwt.mjs");

  // 여기까지 고친 파일이 src/와 같아야 해요
  for (const f of readdirSync(path.join(HERE, "../src"))) {
    if (!existsSync(path.join(DIR, f)) || readFileSync(path.join(DIR, f), "utf8") !== readFileSync(path.join(HERE, "../src", f), "utf8")) bad.push(`src/${f}`);
  }
} finally {
  server?.kill();
}
console.log(bad.length ? `다른 것: ${bad.join(", ")}` : "모두 같아요");
process.exitCode = bad.length ? 1 : 0;
