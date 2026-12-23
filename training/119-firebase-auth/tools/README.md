# Firebase 3강 강사용

[강의로 돌아가기](../README.md)

## 출처

아래 문서를 2026-12-14~16에 읽고 슬라이드와 README에 옮겼어요. 콘솔 메뉴 이름과 쿠키 예제는 2026-12-22에 다시 봤어요.

| 내용 | 문서 | 읽은 날 |
| --- | --- | --- |
| 세션 쿠키 기간 5분~2주, `checkRevoked`는 요청이 한 번 더 들어가요, 예제의 `httpOnly`·`secure` | [Manage Session Cookies](https://firebase.google.com/docs/auth/admin/manage-cookies) | 2026-12-16 |
| 규칙은 거름망이 아니에요. 쿼리가 읽을 수 없는 문서를 돌려줄 수 있으면 실패해요 | [Securely query data](https://firebase.google.com/docs/firestore/security/rules-query) | 2026-12-16 |
| Auth 에뮬레이터는 서명 없는 토큰을 만들어요, `FIREBASE_AUTH_EMULATOR_HOST`를 배포에 두지 않아요, 팝업은 에뮬레이터의 화면으로 떠요 | [Connect your app to the Authentication Emulator](https://firebase.google.com/docs/emulator-suite/connect_auth) | 2026-12-16 |
| 구글 로그인 켜기, 승인된 도메인 | [Authenticate Using Google with JavaScript](https://firebase.google.com/docs/auth/web/google-signin) | 2026-12-16, 켜는 순서는 2026-12-23 |
| 승인된 도메인을 더하는 자리(Security > Authentication > Settings), 2025-04-28 뒤에 만든 프로젝트에는 `localhost`가 처음에 없어요 | [Authenticate with Firebase Using Email Link](https://firebase.google.com/docs/auth/web/email-link-auth) | 2026-12-23 |
| 가입하면 바로 로그인돼요, 비밀번호는 기본 6자 이상 | [Authenticate with Firebase using Password-Based Accounts](https://firebase.google.com/docs/auth/web/password-auth) | 2026-12-14 |
| 이메일/비밀번호 로그인 켜기(Security > Authentication, Sign-in method 탭, Save) | 같은 문서 | 2026-12-23 |
| 2023-09-15 이후 만든 프로젝트는 이메일 열거 보호가 기본으로 켜져서 `INVALID_LOGIN_CREDENTIALS`를 돌려줘요 | [Enable or disable email enumeration protection](https://cloud.google.com/identity-platform/docs/admin/email-enumeration-protection) | 2026-12-14 |

웹 SDK가 `INVALID_LOGIN_CREDENTIALS`를 `auth/invalid-credential`로 바꾸는 것은 설치된 `firebase` 패키지의 코드에서 확인했어요. 클라우드 프로젝트에서 직접 받아 본 오류는 아니에요.

## 파일 구조와 다시 만드는 법

```
start/             이 강의를 시작할 때의 next-cafe 파일 (2강 끝 모양). 끝 모양은 120-firebase-realtime/start/예요
slides/
  deck.json        슬라이드 순서와 파트 구분
  *.html           한 장에 한 파일 (1920×1080, 발표자 노트는 <aside>)
tools/
  capture.sh       f118과 f119 next-cafe, 에뮬레이터에서 수업 순서대로 명령을 실행하고 화면을 찍어요
  shots.js         capture.sh가 부르는 Playwright 화면 캡처 (가입, 로그인, 주문, 오류, 쿠키 지우기)
  revoke.cjs       a의 토큰을 revokeRefreshTokens로 끊는 실험 (29쪽). 수강생은 scripts/revoke.cjs로 저장해 돌려요
  variants/        오류 장면용으로 f119 위에 덮어쓰는 파일 (e_no_where, e_form_uid, e_raw_message)
  collect.py       capture.sh의 출력을 tools/out/res.json으로 모으고, 쓰는 화면을 tools/out/shots/로 복사해요. 키, 토큰, 포트를 바꿔 적어요
  base.py          편집기, 터미널, 브라우저 그림
  gen.py           장 생성 (도우미를 정의하고 slides.py를 실행)
  slides.py        33장의 내용
  out/             res.json, shots/*.png
firebase-auth-slides.html   배포용 HTML
firebase-auth-slides.pdf    슬라이드 PDF (커밋하지 않아요)
```

- 코드는 바꾸지 않아요. 시작은 next-cafe 태그 `f118`, 끝은 `f119`예요. 오류 장면은 `tools/variants/`의 파일을 `f119` 위에 잠깐 덮어써서 재현하고, 끝나면 `f119`로 되돌려요.
  - `e_no_where`: `MyOrders.tsx`가 `getDocs(collection(db, "orders"))`로 `where` 없이 읽고, 오류 코드와 메시지를 콘솔에 찍어요. 23쪽
  - `e_form_uid`: `OrderForm.tsx`에 숨은 칸 `userId`, `actions.ts`가 `formData.get("userId")`를 그대로 써요. a로 로그인한 채 DevTools에서 값을 b의 uid로 바꿔 주문했어요. 24쪽
  - `e_raw_message`: `MESSAGES` 표를 빼서 Firebase의 원래 메시지를 봐요. 덱에는 쓰지 않았어요
- 출력은 Node.js v26.14.0, Next.js 16.5.1, React 19.3.1, `firebase` ^13.5.1, `firebase-admin` ^14.7.0, `firebase-tools` 16.0.0, Java 25(에뮬레이터)에서 받았어요.
- 다른 작업과 겹치지 않게 포트를 옮겨서 찍었어요. dev 3119, Firestore 8280, websocket 9170, Auth 9299, UI 4200, hub 4420, logging 4520이에요. `capture.sh`의 `use`가 작업 폴더의 `firebase.json`과 `client.ts`만 이 포트로 바꾸고(커밋하지 않아요), `collect.py`가 출력 글자의 포트를 수업 기준인 3000, 8080, 9150, 9099, 4000, 4400, 4500으로 바꿔 적었어요. 상태 코드와 경로는 같아요.
- 에뮬레이터 프로젝트는 `demo-next-cafe`예요. 서비스 계정 키는 2강의 연습용 키예요. 슬라이드와 README에는 `-----BEGIN PRIVATE KEY-----\nMIIE…`까지만 남기고 가렸어요. 쿠키와 ID 토큰 값(`eyJ…`)은 싣지 않고 claims만 풀어서 보여 줘요. 예시 계정의 비밀번호는 `shots.js` 안에만 있고, 에뮬레이터 계정 목록에서는 `localId`와 `email`만 남겼어요.
- 에뮬레이터는 `git checkout`으로 바뀐 규칙 파일을 놓칠 때가 있었어요. 그래서 `capture.sh`는 태그를 바꿀 때마다 에뮬레이터를 다시 켜고, 계정과 문서를 비운 뒤 메뉴를 다시 넣어요.
- 같은 기계에서 1강 작업이 `emulators:export`를 했을 때 그 요청이 이 에뮬레이터에도 닿았어요(`Received export request. Exporting data to …/r117/emulator-data`). 같은 프로젝트 ID `demo-next-cafe`라서 생긴 일로 보여요. 수업 화면에는 영향이 없었어요.
- 화면 캡처에서는 Next 개발 표시기를 숨겼어요. 이 환경은 Google Fonts에 닿지 않아 dev 로그에 글꼴 요청 실패가 찍혀요. 화면에는 영향이 없어요.
- 23쪽 메시지(`Property userId is undefined on object. for 'list' @ L18`)는 에뮬레이터의 것이에요. 클라우드의 메시지는 확인하지 않았고, 코드 `permission-denied`만 같다고 봤어요.
- 27쪽의 `auth/wrong-password`, `auth/user-not-found`는 에뮬레이터가 준 실제 화면이에요. 클라우드 쪽 `auth/invalid-credential`은 문서와 패키지 코드로 적었어요.
- 28쪽 구글 로그인 팝업은 이 환경에서 Google 서버에 닿지 않아 실행하지 못했어요. 코드와 콘솔 준비 순서만 보여 줘요.
- 29쪽에서 `verifySessionCookie`에 `true`를 빼면 끊긴 세션도 통과한다는 것은 문서로 적었어요. 에뮬레이터에서는 `true`를 빼도 401이에요. `firebase-admin` 14.7.0의 `verifySessionCookie`가 `checkRevoked || isEmulator`일 때 끊긴 세션인지 확인해요(2026-12-23 실행).
- 에뮬레이터 토큰은 서명이 없어서(`alg: none`), 가짜 쿠키를 만들어 통과시키는 실험은 하지 않았어요. 25쪽의 `__session=abc`는 JWT 모양도 아닌 값이에요.
- `f119`에서 알아 둘 점(수업 범위 밖이라 코드는 그대로 뒀어요)
  - `MESSAGES`에 에뮬레이터의 `auth/wrong-password`, `auth/user-not-found`가 없어서 영어 메시지가 그대로 나와요(27쪽).
  - `proxy.ts`는 쿠키가 있는지만 봐요. 진짜인지는 페이지와 액션의 `getUser()`가 확인해요.
  - 웹 SDK 로그인과 5일짜리 세션 쿠키가 어긋날 수 있어요(30쪽).
  - `GET /api/orders`, 주문 상태를 바꾸는 `PATCH`, 지우는 `DELETE`, `/admin`, `/admin/orders`는 로그인 확인 없이 열려 있어요. 이메일과 uid는 `OrderSummary`에서 빼요. 관리자 확인은 4강에서 넣어요.
- 6쪽(로그인 방법 켜기)과 28쪽(구글 팝업)은 화면 대신 누르는 순서를 글로 적었어요. 나중에 화면을 찍는 분은 순서와 이름이 두 쪽과 같은지 먼저 확인하고, 계정 이메일은 가려요.
- 콘솔의 한국어 글자는 직접 보지 못했어요. 괄호 안의 한국어 이름은 한국어 문서에서 옮겼고, 그 문서에는 AI가 번역했다는 안내가 붙어 있어요. Security 메뉴는 한국어 로그인 문서가 아직 옛 메뉴(인증 섹션)로 적고 있어서 영문만 적었어요.

다시 만들기(강의 폴더에서):

```bash
export PATH=/usr/lib/jvm/java-25-openjdk-amd64/bin:/tmp/n26/node_modules/node/bin:$PATH JAVA_HOME=/usr/lib/jvm/java-25-openjdk-amd64
export NODE_PATH=/home/claude/ax-engineer-roadmap/training/site/node_modules PLAYWRIGHT_BROWSERS_PATH=/home/claude/pw-browsers
PROJ=/home/claude/w/r119 CAP=/home/claude/w/r119/captures bash tools/capture.sh
python3 tools/collect.py /home/claude/w/r119/captures /home/claude/w/r119
python3 tools/gen.py slides
node ../tools/build_player.js slides firebase-auth-slides.html
node ../tools/export.js slides firebase-auth-slides.pdf
node ../tools/check.js slides /home/claude/review/119/raw
node ../tools/boxcheck.js slides
node ../tools/playshots.js firebase-auth-slides.html /home/claude/review/119/played
```

`gen.py`는 `slides/*.html`과 `deck.json`을 만들어요. `capture.sh`를 돌리기 전에 Next.js 19강의 공지 서버(127.0.0.1:8000)가 켜져 있어야 해요. `capture.sh`는 끝나면 dev 서버와 에뮬레이터를 꺼요. 원본 출력은 `/home/claude/w/r119/captures/`에 있어요.
