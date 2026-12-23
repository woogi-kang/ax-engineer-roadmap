# Next.js 20강 · 로그인과 권한

> 로그인을 붙였는데도 손님 a가 주소의 번호만 바꿔 손님 b의 주문을 열어요. 로그인은 누구인지만 알려 줘요. 이 주문을 봐도 되는지는 서버가 따로 물어야 해요. Node.js에 들어 있는 기능만으로 작은 서버를 켜서 직접 뚫어 보고, 뚫린 자리를 하나씩 막아요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/177-auth-session/auth-session-slides.html) · [PDF 받기](https://axroadmap.com/decks/177-auth-session/auth-session-slides.pdf) | [Next.js 19강 · 미니 프로젝트: 카페 주문 앱](../112-next-cafe-order) | [Supabase 1강 · Supabase 소개](../113-supabase-intro) |

<!-- /curriculum:top -->

## 학습 목표

이 챕터를 마치면 다음을 할 수 있어요.

- 로그인(누구인지)과 권한(해도 되는지)을 나눠 말하고, 401과 403과 404를 골라 보내요.
- 로그인 쿠키를 DevTools와 `curl`로 직접 보고, 고친 쿠키가 막히는 까닭을 서명으로 설명해요.
- 남의 주문 번호로 온 요청을 서버에서 주인을 확인해 막아요.
- `HttpOnly`, `SameSite`, `Secure`, `Max-Age`가 무엇을 막는지 말해요.
- 비밀번호를 `scrypt`로 저장하고, 비밀 키를 `.env`로 넘겨요.
- 이 일을 Supabase와 Firebase에서는 무엇이 맡는지 짝지어요.

## 시작하기 전에

- Next.js: 메서드와 상태 코드, `curl -i`([14강](../107-next-http)), 주문 앱([19강](../112-next-cafe-order))
- 자바스크립트: `find`와 `filter`([6강](../71-js-arrays-2)), `JSON.parse`([7강](../72-js-json)), `??`와 `?.`([11강](../77-js-spread-nullish))
- HTML: 폼의 `method="post"`([5강](../58-html-forms))
- Node.js 20.6 이상([React 1강](../80-nvm-npm)). npm으로 까는 것은 없어요.

19강의 `~/next-cafe`는 다음 강의에서 그대로 쓰니까 건드리지 않아요. 새 폴더에서 해요. Windows는 Git Bash에서 명령을 쳐요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | :---: | --- |
| 들어가기 | 1–3 | 표지, 오늘의 순서, 폴더와 파일 |
| 1. 주소에 적힌 이름 | 4–7 | 로그인과 권한이라는 두 문, `node:http` 서버, `?user=a`를 믿는 서버, 손님이 고칠 수 있는 것 |
| 2. 로그인과 쿠키 | 8–12 | `Set-Cookie`와 `Cookie`, 쿠키 읽기, 401, 쿠키의 이름을 고쳐 남이 되기 |
| 3. 서명 붙이기 | 13–20 | HMAC, 이름·기한·서명, 다시 계산해서 맞춰 보기, 눌러 보기, `.env`, 기한, JWT |
| 4. 권한 확인 | 21–26 | 로그인한 채 남의 주문 열기, 주인 확인, 403과 404, 사장님 주소, 묻는 순서 |
| 5. 쿠키와 비밀번호 지키기 | 27–33 | 쿠키 설정 네 가지, `document.cookie`, 다른 사이트의 폼, 해시와 소금, `scrypt`, 로그아웃의 한계 |
| 6. 실제 앱에서는 | 34–36 | 이 서버에 없는 것, Supabase와 Firebase의 같은 일, 내 앱 확인하기 |
| 정리 | 37–38 | 막힐 때, 한 장 요약 |

## 핵심 개념

### 로그인과 권한은 무엇이 다른가요?

로그인은 "누구예요?"에, 권한은 "이걸 해도 되나요?"에 답해요. 문이 두 개예요. 첫째 문에서 막히면 401, 누구인지 알지만 안 되면 403이나 404예요. 로그인 서비스를 붙이면 첫째 문은 생겨요. 둘째 문은 어느 주문이 누구 것인지 아는 우리 코드에만 만들 수 있어요.

### 쿠키에 이름을 적어 두면 왜 안 되나요?

쿠키는 손님의 브라우저에 있어요. DevTools에서 두 번 눌러 고칠 수 있고, `curl -b`로 아무 글이나 보낼 수 있어요. 그래서 서버만 아는 비밀 키로 계산한 서명을 붙여요. 이름이나 기한을 고치면 다시 계산한 서명과 어긋나요. 서명은 고친 것을 알아챌 뿐 내용을 가리지는 않아서, 쿠키에 비밀번호나 전화번호를 넣으면 안 돼요.

### 남의 주문에는 403과 404 중 무엇을 보내나요?

403을 보내면 그 번호의 주문이 있다는 것을 알려 주게 돼요. 이 강의는 없는 번호와 똑같이 404를 보내요. HTTP 규격(RFC 9110)도 막힌 것이 있다는 사실을 숨기고 싶으면 404로 답해도 된다고 적었어요. 주소가 있다는 것을 숨길 까닭이 없는 사장님 전용 주소에는 403을 보내고 이유를 알려 줘요.

### 비밀번호는 왜 서명처럼 sha256으로 저장하지 않나요?

sha256은 아주 빨라서, 저장한 글이 새면 흔한 비밀번호를 빠르게 넣어 보며 맞힐 수 있어요. `scrypt`는 메모리와 시간을 일부러 많이 써요. 사람마다 다른 소금을 함께 넣어서, 비밀번호가 같아도 저장한 글이 달라요.

### 이 서버를 내 서비스에 써도 되나요?

쓰지 않아요. 로그인 시도 제한, 비밀번호 재설정, 2단계 인증, 서버의 로그인 목록이 없어요. 없는 아이디는 비밀번호를 계산하지 않아 답이 더 빨리 와서, 어떤 아이디가 있는지도 시간으로 알 수 있어요. 실제 앱에서는 [Supabase 3강](../115-supabase-auth)의 Supabase Auth나 [Firebase 3강](../119-firebase-auth)의 Firebase Auth를 써요.

## 실습

[시작 파일](./start/)을 받아서 고쳐 가요. 끝난 모양은 [src/](./src/)에 있으니 막히면 견줘 봐요.

### 1. 주소의 이름을 믿는 서버

새 폴더를 만들고 받은 시작 파일을 풀어요. 점으로 시작하는 `.gitignore`와 `.env.example`은 Finder에 안 보여서, 끌어다 놓지 않고 명령으로 풀어요. Windows에서 `unzip: command not found`가 나오면 마지막 줄 대신 `/c/Windows/System32/tar.exe -xf ~/Downloads/177-auth-session-start.zip`을 쳐요. 그리고 VS Code로 이 폴더를 열어요.

```bash
mkdir -p ~/practice/login-lab
cd ~/practice/login-lab
unzip -o ~/Downloads/177-auth-session-start.zip
```

`server.mjs`가 요청을 받고 `auth.mjs`가 누구인지 알아내요. 파일 이름이 `.mjs`로 끝나면 `package.json` 없이도 `import`를 쓸 수 있어요. 지금 `auth.mjs`의 `getUser`는 주소에 적힌 이름을 그대로 돌려줘요.

```js
export function getUser(req) {
  const query = new URLSearchParams(req.url.split("?")[1]);
  return query.get("user");
}
```

서버를 켜요. `--watch`를 붙이면 파일을 저장할 때마다 다시 켜져요.

```bash
node --watch server.mjs
```

서버는 켜 두고, 터미널을 하나 더 열어 같은 폴더에서 쳐요. 앞으로 `curl`은 모두 이 터미널에서 쳐요.

```bash
curl "http://localhost:4100/my-orders?user=a"
curl "http://localhost:4100/my-orders?user=b"
```

```
[{"id":1,"userId":"a","menu":"라떼","price":5000},{"id":3,"userId":"a","menu":"녹차","price":4800}]
[{"id":2,"userId":"b","menu":"모카","price":5500}]
```

로그인도 하지 않았는데 이름만 바꿔 b의 주문을 봤어요.

### 2. 로그인하고 쿠키 고치기

`server.mjs`의 `POST /login`은 비밀번호가 맞으면 `sessionCookie(id)`가 만든 글을 `Set-Cookie`로 보내요. 이제 `getUser`가 주소 대신 그 쿠키를 읽게 해요. `auth.mjs`의 `getUser`를 지우고 아래 두 함수를 넣어요.

```js
function readSession(req) {
  const cookies = (req.headers.cookie ?? "").split("; ");
  const session = cookies.find((c) => c.startsWith("session="));
  return session?.slice("session=".length);
}

export function getUser(req) {
  return readSession(req);
}
```

`server.mjs`에서는 `const user = getUser(req);` 바로 아래에 한 줄을 더해요. 여기부터는 로그인한 사람만 지나가요.

```js
  if (!user) return send(res, 401, { error: "로그인해 주세요" });
```

브라우저로 `http://localhost:4100`을 열고 아이디 `a`, 비밀번호 `pw-a`로 로그인해요. 라떼와 녹차가 보이면 DevTools(F12)의 Application › Cookies › `http://localhost:4100`에서 `session`의 Value를 두 번 눌러 `b`로 고치고 새로 고침해요. b의 모카가 나와요. 터미널에서도 똑같아요.

```bash
curl http://localhost:4100/my-orders
curl -b "session=b" http://localhost:4100/my-orders
```

```
{"error":"로그인해 주세요"}
[{"id":2,"userId":"b","menu":"모카","price":5500}]
```

### 3. 서명으로 고친 쿠키 막기

시작 파일의 `try-sign.mjs`는 키와 글을 바꿔 가며 서명을 네 번 계산해요. 서명이 언제 달라지는지 봐요.

```bash
node try-sign.mjs
```

```
cafe-key a uv1eYJJci0iwx7hOE5bKRCZghWbthHV2vocfCl3CAM4
cafe-key a uv1eYJJci0iwx7hOE5bKRCZghWbthHV2vocfCl3CAM4
cafe-key b aXE6YShRCfemCE6U4nxzTTl9-vRPl7dIK-yONM6UU4k
other-key a 1P870w9YyjSVhoptqYFELH8hHel46yfeGDC98aYbWQU
```

쿠키를 `이름.기한.서명` 모양으로 바꿔요. 세 곳을 고쳐요. 먼저 `auth.mjs`의 맨 위에 넣어요.

```js
import { createHmac, timingSafeEqual } from "node:crypto";

const SECRET = process.env.SESSION_SECRET;
if (!SECRET) throw new Error("SESSION_SECRET이 없어요. .env를 확인해요");
const LIFE = 60 * 60;
```

`login` 함수 아래에 서명하는 함수와 확인하는 함수를 넣어요.

```js
function sign(body) {
  return createHmac("sha256", SECRET).update(body).digest("base64url");
}

function makeToken(id) {
  const expires = Math.floor(Date.now() / 1000) + LIFE;
  const body = `${id}.${expires}`;
  return `${body}.${sign(body)}`;
}

function readToken(token) {
  const [id, expires, signature = ""] = token.split(".");
  const received = Buffer.from(signature);
  const expected = Buffer.from(sign(`${id}.${expires}`));
  if (received.length !== expected.length) return null;
  if (!timingSafeEqual(received, expected)) return null;
  if (Number(expires) <= Date.now() / 1000) return null;
  return id;
}
```

`sessionCookie`와 `getUser`는 아래처럼 바꿔요. `readSession`은 그대로 둬요.

```js
export function sessionCookie(id) {
  return `session=${makeToken(id)}; Path=/`;
}

export function getUser(req) {
  const token = readSession(req);
  return token ? readToken(token) : null;
}
```

저장하면 서버 터미널에 `Error: SESSION_SECRET이 없어요. .env를 확인해요`가 나오고 멈춰요. 비밀 키를 코드 대신 `.env`에 적어 넘겨요. 서버 터미널에서 Ctrl+C로 끄고 쳐요. 첫 줄이 무작위 키를 만들어 적고, 둘째 줄은 4단계에서 쓸 사장님 아이디예요.

```bash
node -p "'SESSION_SECRET=' + require('node:crypto').randomBytes(32).toString('hex')" > .env
echo ADMIN_USER_ID=boss >> .env
node --watch --env-file=.env server.mjs
```

키를 아는 사람은 누구의 쿠키든 만들 수 있어요. 코드에 적으면 git 기록에 남아서, 시작 파일의 `.gitignore`에 `.env`를 적어 뒀어요. 필요한 이름만 `.env.example`에 남겨요.

브라우저에서 `http://localhost:4100/my-orders`를 새로 고침해요. 앞에서 받은 쿠키에는 서명이 없어서 `로그인해 주세요`가 나와요. 첫 화면에서 a로 다시 로그인하고, DevTools에서 맨 앞의 `a`만 `b`로 고쳐 봐요. 이번에도 `로그인해 주세요`예요.

기한도 봐요. `LIFE`를 `5`로 바꿔 저장하고 차례로 쳐요.

```bash
curl -c a.txt -d "user=a&password=pw-a" http://localhost:4100/login
curl -b a.txt http://localhost:4100/my-orders
sleep 6
curl -b a.txt http://localhost:4100/my-orders
```

```
{"ok":true}
[{"id":1,"userId":"a","menu":"라떼","price":5000},{"id":3,"userId":"a","menu":"녹차","price":4800}]
{"error":"로그인해 주세요"}
```

`-c`는 받은 쿠키를 파일에 적고 `-b`는 그 파일을 읽어 보내요. 확인했으면 `LIFE`를 `60 * 60`으로 되돌려요.

### 4. 남의 주문을 열어 보고 막기

`server.mjs`의 마지막 `send(res, 404, ...)` 줄 위에 주문 하나를 보는 주소를 넣어요.

```js
  if (route.startsWith("GET /orders/")) {
    const id = Number(path.slice("/orders/".length));
    const order = orders.find((o) => o.id === id);
    if (!order) return send(res, 404, { error: "없는 주문이에요" });
    return send(res, 200, order);
  }
```

```bash
curl -c a.txt -d "user=a&password=pw-a" http://localhost:4100/login
curl -b a.txt http://localhost:4100/orders/2
```

```
{"ok":true}
{"id":2,"userId":"b","menu":"모카","price":5500}
```

진짜 a의 쿠키인데 b의 주문이 나왔어요. 서버가 이 주문이 a의 것인지 묻지 않았어요. `if (!order)` 줄을 아래처럼 고쳐요.

```js
    if (!order || order.userId !== user) return send(res, 404, { error: "없는 주문이에요" });
```

바로 아래에 사장님만 보는 주소도 넣어요.

```js
  if (route === "GET /orders") {
    if (user !== process.env.ADMIN_USER_ID) return send(res, 403, { error: "사장님만 할 수 있어요" });
    return send(res, 200, orders);
  }
```

`-w "%{http_code}\n"`은 상태 코드를 한 줄 덧붙여 줘요.

```bash
curl -w "%{http_code}\n" -b a.txt http://localhost:4100/orders/2
curl -w "%{http_code}\n" -b a.txt http://localhost:4100/orders/99
curl -w "%{http_code}\n" -b a.txt http://localhost:4100/orders
curl -w "%{http_code}\n" http://localhost:4100/orders
```

```
{"error":"없는 주문이에요"}
404
{"error":"없는 주문이에요"}
404
{"error":"사장님만 할 수 있어요"}
403
{"error":"로그인해 주세요"}
401
```

남의 2번과 없는 99번의 답이 똑같아요. 아이디 `boss`, 비밀번호 `pw-boss`로 로그인하면 `/orders`에 세 개가 모두 나와요.

### 5. 쿠키와 비밀번호 지키기

브라우저에서 a로 로그인한 채 Console에 `document.cookie`를 치면 쿠키가 보여요. `sessionCookie`의 `return` 줄에 설정을 더하고 다시 로그인해요.

```js
  return `session=${makeToken(id)}; Path=/; Max-Age=${LIFE}; HttpOnly; SameSite=Lax`;
```

이제 `document.cookie`는 `''`이에요. 주문은 전과 똑같이 나와요. 연습은 http라서 `Secure`를 뺐어요. https로 인터넷에 올릴 때는 끝에 `; Secure`도 붙여요.

다음은 비밀번호예요. 시작 파일의 `password.mjs`에 해시를 만드는 `hashPassword`와 견주는 `checkPassword`가 있어요. `auth.mjs`에서 `const users`와 `login`을 지우고 아래 `login`을 넣어요. 그 위의 `import` 두 줄은 맨 위로 올려요.

```js
import { readFileSync } from "node:fs";
import { checkPassword } from "./password.mjs";

export function login(id, password) {
  const users = JSON.parse(readFileSync("users.json", "utf8"));
  const user = users.find((u) => u.id === id);
  return user ? checkPassword(password ?? "", user) : false;
}
```

`add-user.mjs`로 사용자를 만들고 다시 로그인해요. `users.json`을 열면 비밀번호 대신 `salt`와 `hash`가 있어요.

```bash
node add-user.mjs a pw-a
node add-user.mjs b pw-b
node add-user.mjs boss pw-boss
curl -c a.txt -d "user=a&password=pw-a" http://localhost:4100/login
cp a.txt copy.txt
curl -b a.txt -c a.txt -X POST http://localhost:4100/logout
curl -b a.txt http://localhost:4100/my-orders
curl -b copy.txt http://localhost:4100/my-orders
```

마지막 두 줄의 답이 달라요. 로그아웃한 `a.txt`는 `로그인해 주세요`인데, 미리 베껴 둔 `copy.txt`로는 아직 a의 주문이 나와요. 서버가 로그인 목록을 갖고 있지 않아서 기한까지는 막지 못해요. 끝났으면 서버 터미널에서 Ctrl+C로 꺼요.

### 6. 직접 해 보기

사장님은 `/orders`에서 모두 볼 수 있는데 `/orders/2`를 열면 404예요. 사장님도 주문 하나를 볼 수 있게 `server.mjs`를 고쳐요. a로 `/orders/2`를 열면 그대로 404여야 해요.

<details>
<summary>답 보기</summary>

```js
    const mine = order?.userId === user;
    const boss = user === process.env.ADMIN_USER_ID;
    if (!order || !(mine || boss)) return send(res, 404, { error: "없는 주문이에요" });
```

`order.userId !== user` 하나를 지우면 사장님은 볼 수 있지만 a도 다시 볼 수 있어요. 고친 뒤에는 a의 쿠키로도 꼭 열어 봐요.

</details>

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `node --watch --env-file=.env server.mjs` | `.env`를 읽어 서버를 켜고, 저장할 때마다 다시 켜요 |
| `curl -c a.txt -d "user=a&password=pw-a" 주소` | 폼처럼 보내고 받은 쿠키를 `a.txt`에 적어요 |
| `curl -b a.txt 주소` | `a.txt`의 쿠키를 실어 보내요 |
| `curl -b "session=b" 주소` | 쿠키를 직접 적어 보내요 |
| `createHmac("sha256", 키).update(글).digest("base64url")` | 글의 서명을 계산해요 |
| `scryptSync(비밀번호, 소금, 32, 무게)` | 비밀번호를 되돌릴 수 없는 글로 바꿔요 |

## 문제 해결

| 보이는 것 | 원인 | 해결 |
| --- | --- | --- |
| `Error: SESSION_SECRET이 없어요` | `.env`를 읽지 않고 켰어요 | `--env-file=.env`를 붙여 켜요 |
| `node: .env: not found` | `.env`가 없거나 다른 폴더에서 켰어요 | 3단계의 키 만드는 명령부터 쳐요 |
| `EADDRINUSE: address already in use ::1:4100` | 서버가 이미 켜져 있어요 | 먼저 켠 터미널에서 Ctrl+C로 꺼요 |
| `curl: (7) Failed to connect`, `curl: (52) Empty reply` | 서버가 멈췄어요 | 서버 터미널의 오류를 읽어요 |
| `ENOENT ... open 'users.json'` | 사용자를 안 만들었어요 | `node add-user.mjs a pw-a`를 치고 서버를 다시 켜요 |
| 자꾸 `로그인해 주세요`가 나와요 | 쿠키가 옛 모양이거나, 키를 새로 만들었거나, 기한이 지났어요 | 다시 로그인해요. `LIFE`를 `60 * 60`으로 되돌렸는지 봐요 |
| 다른 실습의 쿠키도 같이 보여요 | 쿠키는 포트를 나누지 않아요. `localhost:3000`의 쿠키도 여기로 와요 | 그대로 둬도 돼요. `session=` 칸만 읽어요 |

## 강사용

<details>
<summary>파일 구조와 다시 만드는 법</summary>

`start/`는 수강생이 받는 시작 파일, `tools/stages/`는 단계마다 바뀌는 파일, `src/`는 끝 모양이에요. `tools/demo.mjs`는 `start/`에서 시작해 단계대로 고치며 서버를 켜고 `curl`을 쳐서 `tools/out/`에 남겨요. `--check`를 붙이면 전과 같은지만 보고, 끝난 모양이 `src/`와 같은지도 봐요. `tools/browser.mjs`는 크로미엄으로 28쪽과 29쪽의 결과를, `tools/lab.mjs`는 17쪽 눌러 보기의 표를 만들어요. 4100번과 4101번 포트를 써요. 28쪽과 29쪽의 `기한`과 `서명`은 실제 값을 글자로 바꿔 적은 거예요. 29쪽은 주문을 넣는 주소를 잠깐 더해 기록했어요.

```bash
node tools/demo.mjs /tmp/login-demo --check
python3 tools/gen.py slides && node ../tools/build_player.js slides auth-session-slides.html
node tools/practice.mjs
```

출력은 Node.js 26.14.0에서 만들었고 24.11.1에서도 같았어요(오류 화면의 `at ...` 줄만 달라요). 영어 Windows Server 2025의 Git Bash에서도 Node.js 22.24.0으로 `curl`까지 같은 결과가 나왔어요. 한국어 Windows, Windows의 브라우저, Safari에서는 돌려 보지 못했어요. 401을 보낼 때 규격은 `WWW-Authenticate` 헤더도 함께 보내라고 해요. 쿠키로 로그인하는 이 강의와 Supabase 3강의 코드에는 없어요.

확인한 문서(2026-12-23): OWASP Cheat Sheet의 [비밀번호 저장](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html)(`scrypt` N=2^14, r=8, p=5는 여기 적힌 조합 가운데 하나), [세션 관리](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html), [권한 확인](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html), [IDOR 막기](https://cheatsheetseries.owasp.org/cheatsheets/Insecure_Direct_Object_Reference_Prevention_Cheat_Sheet.html), [CSRF 막기](https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html). [RFC 9110 15.5절](https://www.rfc-editor.org/rfc/rfc9110.html#section-15.5.2), [MDN Set-Cookie](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Set-Cookie), Node.js의 [crypto](https://nodejs.org/api/crypto.html)와 [--env-file](https://nodejs.org/api/cli.html#--env-filefile).

</details>

---

<!-- curriculum:nav -->

[← 이전: Next.js 19강 · 미니 프로젝트: 카페 주문 앱](../112-next-cafe-order) · [커리큘럼](../README.md) · [다음: Supabase 1강 · Supabase 소개 →](../113-supabase-intro)

<!-- /curriculum:nav -->
