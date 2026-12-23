# 177 로그인과 권한 범위

177 `auth-session`(로그인과 권한, Next.js 20강)은 "로그인을 붙였으니 남의 주문은 안 보이겠지"가 틀리는 자리를 다뤄요. 새 폴더 `~/practice/login-lab`에서 Node에 들어 있는 `node:http`와 `node:crypto`만으로 작은 서버를 켜고, 손님 a로 로그인한 채 손님 b의 주문을 열어 본 다음 서버에서 막아요. 19강의 `~/next-cafe`는 건드리지 않아요.

## 끝나면 할 수 있는 일

- 로그인(누구인가)과 권한(이 일을 해도 되는가)을 나눠 말하고, 401, 403, 404를 골라 보내요.
- DevTools와 `curl`로 로그인 쿠키를 눈으로 보고, 고친 쿠키가 왜 막히는지 서명으로 설명해요.
- 남의 주문 번호를 넣었을 때 서버에서 주인을 확인해 막아요.
- `Set-Cookie`의 `HttpOnly`, `SameSite`, `Secure`, `Max-Age`가 저마다 무엇을 막는지 말해요.
- 비밀번호를 `scrypt`로 저장하고, 비밀 키를 `.env`로 넘겨요.
- 실제 앱에서는 Supabase Auth(Supabase 3강)나 Firebase Auth(Firebase 3강)에서 무엇이 이 일을 맡는지 짝지어요.

## 앞에서 배운 것

- HTTP 메서드, 상태 코드, `curl -i`(Next.js 14강), 주문 앱과 `/api/orders`(Next.js 19강), 폼의 `method="post"`(HTML 5강), 배열의 `find`와 `filter`(자바스크립트 6강), JSON과 파일 읽기(자바스크립트 7강), `import`와 `export`.
- 여기서 처음 나와서 한 줄로 뜻을 적는 것: `node:http` 서버, 쿠키, 해시와 HMAC, `.env`를 `node --env-file`로 읽기, `curl`의 `-b`와 `-c`.

## 다루는 것

- 막히는 순서대로: 주소의 `?user=a` 믿기, 쿠키에 이름을 그대로 넣기, HMAC 서명과 만료, 로그인했는데 남의 주문이 보이는 장면, 서버에서 주인 확인.
- 남의 주문에 403을 보낼 때와 404를 보낼 때의 차이. 사장님만 쓰는 주소에는 403.
- 쿠키 속성: 스크립트가 못 읽게(`HttpOnly`), 다른 사이트의 폼에는 안 실리게(`SameSite`), https에서만(`Secure`), 언제까지(`Max-Age`). 만료는 서버도 확인해요.
- 비밀번호를 소금과 `scrypt`로 저장하기, 로그아웃해도 복사해 둔 쿠키가 만료까지 통하는 한계.
- JWT는 "서명된 토큰의 한 모양"으로 한 장만.

## 다루지 않는 것

- 이 서버를 운영에 쓰는 방법. 로그인 시도 제한, 비밀번호 재설정, 이메일 확인, 2단계 인증, 서버 세션 저장, CSRF 토큰은 없다고 밝히고 검증된 도구로 넘겨요.
- OAuth, 구글 로그인, 패스키, 리프레시 토큰, 비대칭 키 서명.
- `~/next-cafe`에 로그인 붙이기(Supabase 3강과 Firebase 3강이 맡아요), Row Level Security.
- 역할이 여럿인 권한 표(RBAC). 사장님 한 명은 `ADMIN_USER_ID`로만 확인해요.

## 뒤 강의와 맞춘 말

- Supabase 3강: `getClaims`는 토큰의 서명을 확인한 뒤 사용자 번호를 돌려줘요. 주문은 `where user_id = $1`, 사장님 확인은 `ADMIN_USER_ID`, 로그인하지 않으면 401 "로그인해 주세요", 사장님이 아니면 403 "사장님만 할 수 있어요". 이 강의의 `getUser`, 주인 확인, 글이 같은 모양이에요.
- Firebase 3강: `getUser()`가 `verifySessionCookie(값, true)`로 확인하고 없거나 가짜면 `null`이에요. `true`가 하는 일은 이 강의의 "로그아웃했는데 복사한 쿠키는 통한다"를 메워요.

## 다음 강의로 넘기는 모양

수강생은 `start/`의 시작 파일을 받아 `server.mjs`와 `auth.mjs` 두 개만 고쳐요. 폼(`index.html`), `password.mjs`, `add-user.mjs`, `try-sign.mjs`는 받은 그대로 써요. 끝 모양은 `src/`에 있어요. 다음 강의(Supabase 1강)는 이 폴더를 쓰지 않고 19강의 `~/next-cafe`에서 이어 가요.

## 근거

- 터미널 출력은 2026-12-23 macOS, Node 26.14.0에서 `tools/demo.mjs`로 실제로 실행했어요. Node 24.11.1에서도 돌렸고 오류 화면의 `at ...` 줄만 달랐어요. 쿠키 속성 장면은 `tools/browser.mjs`로 Chromium 160에서 기록했어요.
- 비밀번호 저장, 세션, 접근 확인은 OWASP Cheat Sheet(Password Storage, Session Management, Authorization, Insecure Direct Object Reference Prevention, CSRF Prevention)를, 상태 코드는 RFC 9110 15.5절과 MDN을, 쿠키는 MDN Set-Cookie를, `scrypt`, `timingSafeEqual`, `--env-file`은 Node 26 문서를 2026-12-23에 확인했어요.
- Windows는 2026-12-23에 영어 Windows Server 2025의 Git Bash에서 `curl`로 확인할 수 있는 데까지 돌렸어요. 한국어 Windows, Windows의 브라우저, Safari에서는 돌려 보지 못했어요.
