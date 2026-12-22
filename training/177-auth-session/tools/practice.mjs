// 이 챕터의 실습 칸이에요. 사이트의 자바스크립트 실행기(site/engines/js-core.mjs)로 돌려서 practice.json을 다시 써요.
//   node tools/practice.mjs
// 칸마다 처음 코드, 맞는 답(fix), 흔한 틀린 답(wrong)을 실제로 실행해요. 처음 코드나 틀린 답의 출력이 맞는 답과 같으면 멈춰요.
// 브라우저에는 node:crypto가 없어서 같은 계산을 웹 표준인 crypto.subtle로 해요. 13쪽의 서명과 글자까지 같은지도 견줘요.
import { readFileSync, writeFileSync } from "node:fs";
import path from "node:path";
import { makeJs } from "../../site/engines/js-core.mjs";

const HERE = import.meta.dirname;

const ORDERS = `const orders = [
  { id: 1, userId: "a", menu: "라떼", price: 5000 },
  { id: 2, userId: "b", menu: "모카", price: 5500 },
  { id: 3, userId: "a", menu: "녹차", price: 4800 },
];`;

const SIGN = `async function sign(key, body) {
  const enc = new TextEncoder();
  const k = await crypto.subtle.importKey("raw", enc.encode(key), { name: "HMAC", hash: "SHA-256" }, false, ["sign"]);
  const bytes = new Uint8Array(await crypto.subtle.sign("HMAC", k, enc.encode(body)));
  return btoa(String.fromCharCode(...bytes)).replaceAll("+", "-").replaceAll("/", "_").replaceAll("=", "");
}`;

const TOKEN = `${SIGN}
const SECRET = crypto.randomUUID();
async function makeToken(id) {
  const body = \`\${id}.\${Math.floor(Date.now() / 1000) + 3600}\`;
  return \`\${body}.\${await sign(SECRET, body)}\`;
}`;

const HASH = `async function hashPassword(password, salt) {
  const enc = new TextEncoder();
  const k = await crypto.subtle.importKey("raw", enc.encode(password), "PBKDF2", false, ["deriveBits"]);
  const bits = await crypto.subtle.deriveBits({ name: "PBKDF2", hash: "SHA-256", salt: enc.encode(salt), iterations: 20000 }, k, 256);
  return [...new Uint8Array(bits)].map((b) => b.toString(16).padStart(2, "0")).join("");
}`;

const P = ["1. 주소에 적힌 이름", "2. 로그인과 쿠키", "3. 서명 붙이기", "4. 권한 확인", "5. 쿠키와 비밀번호 지키기"];
const swap = (a, b) => (code) => {
  if (code.split(a).length !== 2) throw new Error(`한 번만 있어야 해요: ${a}`);
  return code.replace(a, () => b);
};

const CELLS = [
  {
    id: "query", page: 6, part: P[0], title: "주소에 적힌 이름을 꺼내요",
    code: `${ORDERS}

function getUser(req) {
  const query = new URLSearchParams(req.url.split("?")[1]);
  return query.get("user");
}

const req = { url: "/my-orders?user=b" };
console.log(getUser(req));
console.log(orders.filter((o) => o.userId === getUser(req)));`,
  },
  {
    id: "cookie", page: 10, part: P[1], title: "쿠키가 여러 개일 때 session만 꺼내기",
    code: `function readSession(req) {
  const cookies = (req.headers.cookie ?? "").split("; ");
  const session = cookies[0];
  return session?.slice("session=".length);
}

console.log(readSession({ headers: { cookie: "session=a" } }));
console.log(readSession({ headers: { cookie: "theme=dark; session=a" } }));
console.log(readSession({ headers: {} }));`,
    hint: "둘째 줄에 a 대신 엉뚱한 글자가 나와요. 첫 칸을 집는 줄을 고쳐서 a, a, undefined가 차례로 나오게 해요.",
    fix: swap("cookies[0]", 'cookies.find((c) => c.startsWith("session="))'),
    wrong: [swap("cookies[0]", "cookies[1]"), swap("cookies[0]", 'cookies.find((c) => c === "session=")')],
  },
  {
    id: "sign", page: 13, part: P[2], title: "글이나 키를 바꾸면 서명이 어떻게 될까요?", prep: SIGN,
    code: `console.log(await sign("cafe-key", "a"));
console.log(await sign("cafe-key", "a"));
console.log(await sign("cafe-key", "b"));
console.log(await sign("other-key", "a"));`,
  },
  {
    id: "verify", page: 15, part: P[2], title: "고친 쿠키를 돌려보내기", prep: TOKEN,
    code: `async function readToken(token) {
  const [id, expires, signature = ""] = token.split(".");
  const expected = await sign(SECRET, \`\${id}.\${expires}\`);

  return id;
}

const token = await makeToken("a");
console.log(await readToken(token));
console.log(await readToken(token.replace("a.", "b.")));
console.log(await readToken("b"));`,
    hint: "서명을 다시 계산해 놓고 견주지 않아서 고친 쿠키도 통과해요. 빈 줄에 한 줄을 적어 a, null, null이 나오게 해요. 서버에서는 === 대신 timingSafeEqual로 견줘요.",
    fix: swap("\n\n  return id;", "\n  if (signature !== expected) return null;\n  return id;"),
    wrong: [swap("\n\n  return id;", "\n  if (signature === expected) return null;\n  return id;"), swap("\n\n  return id;", "\n  if (!signature) return null;\n  return id;")],
  },
  {
    id: "expire", page: 19, part: P[2], title: "방금 만든 쿠키가 왜 기한이 지났다고 할까요?",
    code: `const now = 1800000000000;
const expires = Math.floor(now / 1000) + 60 * 60;

function isAlive(expires) {
  return expires > now;
}

console.log("방금 만든 쿠키:", isAlive(expires));
console.log("두 시간 전에 만든 쿠키:", isAlive(expires - 2 * 60 * 60));`,
    hint: "now는 Date.now()가 주는 밀리초이고 기한은 초예요. isAlive 안을 고쳐서 차례로 true, false가 나오게 해요.",
    fix: swap("expires > now", "expires > now / 1000"),
    wrong: [swap("expires > now", "expires < now"), swap("expires > now", "expires * 100 > now")],
  },
  {
    id: "owner", page: 23, part: P[3], title: "남의 주문 막기", prep: ORDERS,
    code: `function openOrder(user, id) {
  if (!user) return "401 로그인해 주세요";
  const order = orders.find((o) => o.id === id);
  if (!order) return "404 없는 주문이에요";
  return \`200 \${order.menu}\`;
}

console.log(openOrder("a", 1));
console.log(openOrder("a", 2));
console.log(openOrder("a", 99));
console.log(openOrder(undefined, 1));`,
    hint: "a가 b의 2번 주문을 봤어요. 한 줄을 고쳐서 2번도 99번과 똑같이 404가 나오게 해요.",
    fix: swap("if (!order)", "if (!order || order.userId !== user)"),
    wrong: [swap("if (!order)", "if (!order && order.userId !== user)"), swap("if (!order)", "if (order.userId !== user)")],
  },
  {
    id: "order", page: 26, part: P[3], title: "로그인 안 한 사람에게 403을 보내고 있어요", prep: ORDERS,
    code: `const ADMIN_USER_ID = "boss";

function listOrders(user) {
  if (user !== ADMIN_USER_ID) return "403 사장님만 할 수 있어요";
  if (!user) return "401 로그인해 주세요";
  return \`200 주문 \${orders.length}개\`;
}

console.log(listOrders("boss"));
console.log(listOrders("a"));
console.log(listOrders(undefined));`,
    hint: "마지막 줄은 로그인만 하면 될 수도 있는 사람인데 403을 받았어요. 묻는 순서를 고쳐서 401이 나오게 해요.",
    fix: (c) => {
      const [a, b] = c.split("\n").filter((l) => l.startsWith("  if"));
      return c.replace(`${a}\n${b}`, () => `${b}\n${a}`);
    },
    wrong: [swap("if (user !== ADMIN_USER_ID)", "if (user && user === ADMIN_USER_ID)")],
  },
  {
    id: "patch", page: 26, part: P[3], title: "404를 보냈는데 주문이 바뀌었어요", prep: ORDERS,
    code: `function changeMenu(user, id, menu) {
  const order = orders.find((o) => o.id === id);
  if (!order) return 404;
  order.menu = menu;
  if (order.userId !== user) return 404;
  return 200;
}

console.log(changeMenu("a", 2, "라떼"), orders[1].menu);
console.log(changeMenu("b", 2, "녹차"), orders[1].menu);`,
    hint: "a는 404를 받았는데 b의 모카가 라떼로 바뀌었어요. 줄의 순서를 고쳐서 첫 줄이 404 모카가 되게 해요.",
    fix: (c) => c.replace("  order.menu = menu;\n  if (order.userId !== user) return 404;", "  if (order.userId !== user) return 404;\n  order.menu = menu;"),
    wrong: [swap("return 200;", "return 404;")],
  },
  {
    id: "salt", page: 31, part: P[4], title: "비밀번호가 같으면 해시도 같아요", prep: HASH,
    code: `const users = [];

async function addUser(id, password) {
  const salt = "";
  users.push({ id, salt, hash: await hashPassword(password, salt) });
}

await addUser("a", "pw-a");
await addUser("c", "pw-a");
console.log("a와 c의 해시가 같나요?", users[0].hash === users[1].hash);
console.log("c가 로그인되나요?", (await hashPassword("pw-a", users[1].salt)) === users[1].hash);`,
    hint: "소금 자리가 비어 있어요. 부를 때마다 무작위 글자를 주는 crypto.randomUUID()를 써서 false, true가 나오게 해요. 브라우저에는 scrypt가 없어서 이 칸은 PBKDF2라는 다른 느린 해시로 계산해요.",
    fix: swap('const salt = "";', "const salt = crypto.randomUUID();"),
    wrong: [swap('const salt = "";', 'const salt = "소금";'), swap('const salt = "";', "const salt = password;")],
  },
];

const js = makeJs();
const run = async (cell, code) => {
  const r = await js.run({ prelude: cell.prep ? [cell.prep] : [], code }, () => {});
  return r.lines ?? r.out ?? r;
};

const cells = [];
for (const c of CELLS) {
  const first = await run(c, c.code);
  const base = { id: c.id, chain: c.id, page: c.page };
  if (c.prep) cells.push({ id: `${c.id}0`, chain: c.id, page: c.page, title: "준비", part: c.part, code: c.prep, hidden: true });
  if (!c.fix) {
    cells.push({ ...base, title: c.title, part: c.part, code: c.code, expect: first });
    console.log(`${c.id}: 그대로 실행`, first);
    continue;
  }
  const good = await run(c, c.fix(c.code));
  const same = (x) => JSON.stringify(x) === JSON.stringify(good);
  if (same(first)) throw new Error(`${c.id}: 처음 코드가 이미 맞아요`);
  for (const [i, w] of c.wrong.entries()) {
    const out = await run(c, w(c.code));
    if (same(out)) throw new Error(`${c.id}: 틀린 답 ${i + 1}의 출력이 맞는 답과 같아요`);
    console.log(`${c.id}: 틀린 답 ${i + 1}`, out);
  }
  console.log(`${c.id}: 처음`, first, "맞는 답", good);
  cells.push({ ...base, title: c.title, part: c.part, code: c.code, expect: good, diff: `고쳐 보는 칸이에요. ${c.hint}` });
}

const slide = readFileSync(path.join(HERE, "out/sign.txt"), "utf8").trim().split("\n").slice(1).map((l) => l.split(" ")[2]);
if (JSON.stringify(slide) !== JSON.stringify(cells.find((c) => c.id === "sign").expect)) throw new Error("칸에서 계산한 서명이 13쪽과 달라요");
writeFileSync(path.join(HERE, "../practice.json"), JSON.stringify({ v: 1, kind: "js", source: "login-lab의 함수(브라우저 자바스크립트 실행)", cells }, null, 1) + "\n");
console.log(`칸 ${CELLS.length}개를 practice.json에 썼어요`);
