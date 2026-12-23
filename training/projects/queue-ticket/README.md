# 가게 대기 번호표

<!-- curriculum:top -->

| 과&#8288;목 | 난&#8288;이&#8288;도 | 예상 시간 | 복습 강의 |
| --- | --- | --- | --- |
| Firebase | 응용 | 4시간 | Firebase 1~4강 |

<!-- /curriculum:top -->

> 손님은 번호표를 뽑고 내 차례를 기다리고, 가게 화면은 다음 번호를 부르는 앱을 만들어요. 에뮬레이터와 보안 규칙, Admin SDK와 트랜잭션, 로그인과 세션 쿠키, `onSnapshot`과 admin 표시까지 Firebase 과목에서 배운 것을 새 프로젝트 하나에서 다시 써요.

## 완성하면

번호표를 쓰는 일은 Next 서버의 Admin SDK가 트랜잭션으로만 하고, 손님 화면(`/ticket`)과 가게 화면(`/store`)은 브라우저의 웹 SDK가 `onSnapshot`으로 지켜보기만 해요. 그 사이에서 `firestore.rules`가 누가 무엇을 읽을 수 있는지 정하고, 브라우저의 쓰기는 모두 막아요.

![완성 화면: 왼쪽 가게 화면에서 다음 번호를 부르자 오른쪽 손님 화면이 새로 고치지 않고 "내 차례예요"로 바뀐 두 창](./img/queue-ticket-two-windows.png)

**기대 결과**
- 로그인하지 않고 `curl -sI localhost:3000/ticket`을 치면 `HTTP/1.1 307 Temporary Redirect`와 `location: /login`이 나와요.
- a로 2명을 골라 뽑으면 "1번 번호표를 뽑았어요"와 `내 번호 1번 · 앞에 0팀`이 보여요. 이어서 b로 뽑으면 "2번 번호표를 뽑았어요"예요.
- a로 `/store`를 열면 403 "가게 계정만 볼 수 있어요"예요. admin 표시를 붙인 `owner@example.com`은 다시 로그인한 뒤에 열려요.
- 가게 화면에서 "다음 번호 부르기"를 누르면 큰 번호가 오르고, 그 번호표가 `기다리는 손님 N팀` 목록에서 빠져요. 내 번호가 불린 손님 화면은 새로 고치지 않아도 `2번, 내 차례예요. 카운터로 와 주세요`처럼 바뀌어요.
- 남은 손님이 없을 때 "다음 번호 부르기"를 누르면 버튼 아래에 "기다리는 손님이 없어요"가 나와요. 그때 목록 제목은 `기다리는 손님 0팀`이에요.
- 시작 파일 `check-rules.mjs`의 출력이 아래 블록과 같아요.

**결과물**
| 파일 | 자리 | 내용 |
| --- | --- | --- |
| `firebase.json`, `firestore.rules` | 프로젝트 맨 위 | 에뮬레이터 포트, `tickets`와 `queue` 규칙 |
| `.env.local` | 프로젝트 맨 위 | 시작 파일 `env.example`의 값과 `make-demo-key.mjs`가 더한 네 줄 |
| `proxy.ts` | 프로젝트 맨 위 | `/ticket`은 로그인, `/store`는 admin 표시가 있어야 열려요 |
| `hello-queue.mjs`, `make-demo-key.mjs`, `make-admin.mjs`, `check-rules.mjs` | `scripts/` | 첫 문서 쓰기, 연습용 키 만들기, admin 표시 붙이기, 규칙 확인 |
| `client.ts`, `admin.ts` | `lib/firebase/` | 웹 SDK(브라우저)와 Admin SDK(서버) |
| `auth.ts` | `lib/` | `getUser()`, `requireAdmin()` |
| `tickets.ts` | `data/` | 트랜잭션으로 번호를 매기는 `issueTicket`, 다음 번호를 부르는 `callNext` |
| `actions.ts` | `app/` | Server Action `takeTicket`, `callNextTicket` |
| `page.tsx` | `app/ticket/`, `app/store/`, `app/login/` | 손님 화면, 가게 화면, 로그인 화면 |
| `route.ts` | `app/api/session/` | 로그인한 뒤 `__session` 쿠키를 만들어요 |
| `MyTicket.tsx`, `StoreBoard.tsx`, `LoginForm.tsx`, `AuthNav.tsx` | `components/` | 손님 화면, 가게 화면, 로그인 폼, 위쪽 메뉴 |

시작 파일 [check-rules.mjs](./starter/check-rules.mjs)를 돌렸을 때 이렇게 나오면 규칙까지 다 된 거예요. 손님 a와 b가 번호표를 한 장씩 뽑았고, 가게가 2번까지 부른 뒤예요.

```text
$ TEST_PW=… node scripts/check-rules.mjs
# 로그인하지 않은 사람
  모든 번호표 읽기: 막힘 (permission-denied)
  지금 부르는 번호 읽기: 성공 (2번)
  번호표 직접 쓰기: 막힘 (permission-denied)
# a@example.com (admin: false)
  내 번호표 읽기: 성공 (1장)
  모든 번호표 읽기: 막힘 (permission-denied)
  지금 부르는 번호 읽기: 성공 (2번)
  번호표 직접 쓰기: 막힘 (permission-denied)
# b@example.com (admin: false)
  내 번호표 읽기: 성공 (1장)
  모든 번호표 읽기: 막힘 (permission-denied)
  지금 부르는 번호 읽기: 성공 (2번)
  번호표 직접 쓰기: 막힘 (permission-denied)
# owner@example.com (admin: true)
  내 번호표 읽기: 성공 (0장)
  모든 번호표 읽기: 성공 (2장)
  지금 부르는 번호 읽기: 성공 (2번)
  번호표 직접 쓰기: 막힘 (permission-denied)
```

## 준비

- `node -v`가 `v26`으로 시작하는지 봐요(예: `v26.14.0`).
- `java -version`의 첫 줄 버전이 25 이상이어야 에뮬레이터가 켜져요. 낮으면 [Firebase 소개와 요금제](../../117-firebase-intro)(Firebase 1강)의 문제 해결 표를 봐요.
- 홈 폴더에서 `npx create-next-app@latest queue-ticket`으로 새 프로젝트를 만들고 "Yes, use recommended defaults"를 골라요. [설치와 프로젝트 구조](../../95-nextjs-setup)(Next.js 2강)와 같은 답이에요.
- 모든 실습은 에뮬레이터로 해요. 프로젝트 ID는 `demo-queue-ticket`이에요. 콘솔 프로젝트도, 카드 등록도 필요 없어요. 무료 Spark 요금제 안에서 끝나게 Storage는 쓰지 않아요.
- 이 문서의 1강~4강은 Firebase 과목의 강의예요. 1강 [Firebase 소개와 요금제](../../117-firebase-intro), 2강 [Firestore 데이터베이스](../../118-firebase-firestore), 3강 [로그인 (Auth)](../../119-firebase-auth), 4강 [실시간 주문 현황 만들기](../../120-firebase-realtime)예요.
- 강의를 따라 만든 `~/next-cafe`가 없어도 돼요. 강의 파일에 기대는 곳은 단계마다 강의와 실습 번호를 적었어요.
- [시작 파일](./starter/) 일곱 개를 받아 둬요. 로그인 파일들은 3강에서 쓴 것과 같고, 로그인한 뒤 `/ticket`으로 가게만 바꿨어요.
  - [env.example](./starter/env.example) → `.env.local` (3단계)
  - [make-demo-key.mjs](./starter/make-demo-key.mjs) → `scripts/make-demo-key.mjs` (3단계. 2강에서 쓴 것과 같고 프로젝트 ID만 `demo-queue-ticket`이에요)
  - [LoginForm.tsx](./starter/LoginForm.tsx) → `components/LoginForm.tsx` (4단계)
  - [AuthNav.tsx](./starter/AuthNav.tsx) → `components/AuthNav.tsx` (4단계)
  - [session-route.ts](./starter/session-route.ts) → `app/api/session/route.ts` (4단계)
  - [login-page.tsx](./starter/login-page.tsx) → `app/login/page.tsx` (4단계)
  - [check-rules.mjs](./starter/check-rules.mjs) → `scripts/check-rules.mjs` (4단계와 6단계에서 규칙을 확인해요)
- 테스트 계정은 손님 `a@example.com`, `b@example.com`과 가게 `owner@example.com`이에요. 4단계에서 셋 다 `/login`에서 같은 비밀번호로 가입해요.

## 단계

### 1. 에뮬레이터를 켜고 첫 번호표를 써요

**목표**: Firestore·Auth 에뮬레이터가 켜지고, 웹 SDK 스크립트로 `tickets` 컬렉션에 문서 두 개가 쌓여요.

**할 일**
1. `npm install firebase`와 `npm install -D firebase-tools`로 설치해요.
2. 프로젝트 맨 위에 `firebase.json`을 [Firebase 1강](../../117-firebase-intro) 실습 3번의 파일과 똑같이 만들어요(Auth 9099, Firestore 8080, UI 4000, `singleProjectMode`).
3. `firestore.rules`를 같은 폴더에 만들어요. 지금은 `tickets`를 누구나 읽고 만들게 열어 두고, 인원 조건은 2단계에서 넣어요. 내 컴퓨터의 에뮬레이터에서만 쓰니 잠깐 열어 둬도 괜찮아요.

   ```
   rules_version = '2';
   service cloud.firestore {
     match /databases/{database}/documents {
       // 번호표: 지금은 열어 둬요
       match /tickets/{id} {
         allow read: if true;
         allow create: if true;
       }
     }
   }
   ```
4. `npx firebase emulators:start --project demo-queue-ticket`으로 켜요. 이 터미널은 켜 둔 채로 두고, 다른 명령은 새 터미널에서 쳐요.
5. `scripts/hello-queue.mjs`를 만들어요. 웹 SDK로 `tickets` 컬렉션에 `{ partySize }` 문서를 `addDoc`으로 하나 쓰고, `getDocs`로 모두 읽어 `문서 ID 2명`처럼 찍어요. 인원은 `process.argv[2]`로 받아요.
6. `node scripts/hello-queue.mjs 2`, `node scripts/hello-queue.mjs 4`를 차례로 쳐요.
7. `.gitignore`에 `firebase-debug.log`, `firestore-debug.log`, `ui-debug.log`를 더해요.

**꼭 지킬 것**
- 프로젝트 ID는 켤 때도, 스크립트의 `initializeApp`에서도 `demo-queue-ticket`이에요.
- 에뮬레이터는 `firestore.rules`를 만든 뒤에 켜요. 파일 없이 켜면 모든 읽기와 쓰기를 허락하고, 나중에 만든 파일은 다시 켤 때까지 읽지 않아요.

**완료 기준**
- 에뮬레이터를 켤 때 `Cloud Firestore rules file … does not exist.` 경고가 나오지 않아요.
- 첫 실행은 `새 번호표 ID: `와 20글자 ID 한 줄, `<그 ID> 2명` 한 줄을 찍어요.
- 두 번째 실행은 새 ID 한 줄 뒤에 `2명`, `4명` 두 줄을 찍어요. 문서 ID는 실행할 때마다 달라요. `getDocs`는 문서 ID 순서로 돌려주니 `4명`이 먼저 나와도 괜찮아요.

<details><summary>힌트</summary>

스크립트의 `initializeApp`에 넣는 `projectId`는 켤 때 준 `--project` 값과 같아야 해요. 데모 프로젝트라 `apiKey`는 아무 글자나 돼요. 스크립트가 끝나지 않고 `ECONNREFUSED`만 찍으면 에뮬레이터가 꺼진 거예요.

</details>

다시 볼 강의: [Firebase 소개와 요금제](../../117-firebase-intro)

### 2. 규칙으로 인원을 1~6명만 받아요

**목표**: `firestore.rules`가 인원이 1~6명인 정수일 때만 번호표 만들기를 허락해요.

**할 일**
1. `firestore.rules`의 `allow create`에 조건을 넣어요. 읽기는 누구나 그대로 두고, 만들기는 `partySize`가 정수이고 1 이상 6 이하일 때만 허락해요.
2. 파일을 저장하고 에뮬레이터 터미널을 봐요.
3. `node scripts/hello-queue.mjs 9`, `0`, `2.5`를 차례로 쳐요.
4. `node scripts/hello-queue.mjs 2`를 쳐요.
5. 오류에 나온 `@ L` 뒤의 숫자가 규칙 파일의 어느 줄인지 찾아봐요.

**완료 기준**
- 저장하면 에뮬레이터 터미널에 `Rules updated.`가 떠요.
- 3번의 셋은 모두 `PERMISSION_DENIED`와 `false for 'create' @ L7`처럼 줄 번호가 붙은 오류로 막혀요. 예시 답안의 규칙은 7번째 줄이에요.
- 4번의 2명은 지금도 써지고, 찍히는 목록이 한 줄 늘어요.
- 오류의 `@ L` 뒤 숫자가 가리키는 줄이 `allow create`로 시작해요.

<details><summary>힌트</summary>

1강의 `text is string`처럼 정수인지는 `is int`로 물어요. 크기 비교는 `>=`, `<=`이고 조건은 `&&`로 이어요. `2.5`는 정수가 아니라서 `is int`에서 걸려요. 저장해도 `Rules updated.`가 안 뜨고 9명이 그대로 써지면 `firestore.rules` 없이 켠 거예요. 에뮬레이터를 `Ctrl+C`로 끄고 다시 켜요. 앞에서 쓴 문서는 사라져요.

</details>

다시 볼 강의: [Firebase 소개와 요금제](../../117-firebase-intro)

### 3. 번호는 서버에서만 매겨요

**목표**: 번호표 번호를 서버의 Admin SDK가 트랜잭션으로 1번부터 매기고, 브라우저의 쓰기는 규칙으로 모두 막아요.

**할 일**
1. `npm install firebase-admin server-only zod`로 설치해요.
2. 시작 파일 `env.example`을 `.env.local`로 복사해요.
3. 시작 파일 `make-demo-key.mjs`를 `scripts` 폴더에 넣고 `node scripts/make-demo-key.mjs`를 쳐요. Admin SDK가 켜질 때 읽는 연습용 서비스 계정 키를 만들어 `.env.local` 끝에 네 줄을 더해요.
4. `lib/firebase/client.ts`는 [Firebase 1강](../../117-firebase-intro) 실습 6번, `lib/firebase/admin.ts`는 [Firebase 2강](../../118-firebase-firestore) 핵심 개념의 파일과 같게 만들어요.
5. `data/tickets.ts`에 `issueTicket(partySize)`를 만들어요. `runTransaction` 안에서 번호가 가장 큰 번호표를 읽고, 그다음 번호로 `tx.create`해요.
6. `app/actions.ts`에 Server Action `takeTicket`을 만들어요. zod로 인원이 1~6명인지 다시 검사하고 `issueTicket`을 불러요. 성공하면 `1번 번호표를 뽑았어요`, 9명이면 `6명까지 받아요`를 돌려줘요.
7. `components/MyTicket.tsx`에 인원 select(1명~6명)와 "번호표 뽑기" 버튼을 두고 `useActionState`로 메시지를 보여 줘요. `app/ticket/page.tsx`는 제목과 `<MyTicket />`만 그려요.
8. 규칙의 `tickets` 쓰기를 `allow write: if false;`로 바꿔요.
9. `npm run dev`를 켜고 `/ticket`에서 2명을 골라 두 번 뽑아요.
10. `node scripts/hello-queue.mjs 2`를 쳐요.

**꼭 지킬 것**
- 번호는 브라우저가 정하지 않아요. `addDoc`의 20글자 자동 ID에는 "몇 번"이 없고, 브라우저가 번호를 적게 두면 아무나 1번을 적을 수 있어요.
- 문서 ID는 `String(번호)`, 칸은 `number`, `partySize`, `status: "대기"`, `createdAt`이에요. 5단계의 `callNext`가 이 이름으로 읽어요.
- `make-demo-key.mjs`가 더한 네 줄은 고치지 않아요. `admin.ts`가 `cert()`로 이 키를 읽어요. 서버에서만 쓰는 값이라 이름에 `NEXT_PUBLIC_`도 붙이지 않아요.

**완료 기준**
- 9번에서 첫 번째는 "1번 번호표를 뽑았어요", 두 번째는 "2번 번호표를 뽑았어요"가 나와요.
- 10번은 인원이 맞아도 `PERMISSION_DENIED`로 막혀요.

![구조도: 브라우저의 웹 SDK는 규칙을 지나 읽기만 하고, Next 서버의 Admin SDK만 트랜잭션으로 tickets와 queue/now에 써요](./img/queue-ticket-architecture.png)

<details><summary>힌트</summary>

트랜잭션 안에서는 읽기(`tx.get`)를 먼저, 쓰기(`tx.create`)를 나중에 해요. 두 손님이 같은 순간에 뽑아도 늦은 쪽이 다시 읽고 다음 번호를 받아요. 번호표가 하나도 없을 때는 `last.docs[0]`이 없으니 `?? 0`으로 0번에서 시작해요.

`Service account object must contain a string "project_id" property.`로 멈추면 `.env.local`에 연습용 키가 없는 거예요. 3번을 하고 `npm run dev`를 다시 켜요. 이 키는 에뮬레이터에서만 통하고, 진짜 Firebase 프로젝트에는 들어가지 못해요.

![흐름도: 손님 a와 b가 같은 순간에 뽑아도 b의 트랜잭션이 다시 읽어 1번과 2번이 겹치지 않는 순서](./img/queue-ticket-transaction.png)

</details>

다시 볼 강의: [Firestore 데이터베이스](../../118-firebase-firestore)

### 4. 로그인한 손님만 뽑고 내 번호표만 읽어요

**목표**: 로그인한 손님만 번호표를 뽑고, 규칙은 각자 자기 번호표만 읽게 해요.

**할 일**
1. 에뮬레이터 터미널에서 `Ctrl+C`로 끄고 같은 명령으로 다시 켜요. 에뮬레이터는 끄면 데이터가 사라져서 1~3단계에서 쓴 문서가 지워져요.
2. 로그인 시작 파일 네 개를 넣고, `app/layout.tsx`의 `body` 안에서 `{children}` 위에 메뉴 줄을 만들어 `<AuthNav />`를 넣어요.

   ```tsx
   <nav className="px-10 py-4">
     <AuthNav />
   </nav>
   {children}
   ```
3. `client.ts`에 `getAuth`와 `connectAuthEmulator`, `admin.ts`에 `adminAuth`를 더해요. [Firebase 3강](../../119-firebase-auth) 실습 3번의 코드예요.
4. `lib/auth.ts`에 `getUser()`를 만들어요. 3강 실습 5번의 코드와 같고, 예시 답안 [auth.ts](./solution/auth.ts)의 `getUser()`에서 `admin` 줄만 뺀 모양이에요.
5. `takeTicket`은 맨 앞에서 `getUser()`를 불러요. 로그인하지 않았으면 `로그인하고 번호표를 뽑아 주세요`를 돌려주고, 번호표의 `userId`에는 세션에서 꺼낸 uid를 넣어요.
6. `proxy.ts`로 `__session` 쿠키가 없을 때 `/ticket`을 `/login`으로 보내요.
7. 규칙을 바꿔요. `tickets`는 로그인한 사람이 자기 `userId`와 같은 문서만 읽어요.
8. `MyTicket`에서 `where("userId", "==", user.uid)`로 내 번호표를 읽어 `내 번호 1번`처럼 보여 줘요. 이번 단계는 `getDocs`로 한 번만 읽어도 돼요.
9. `/login`에서 `a@example.com`, `b@example.com`, `owner@example.com`을 같은 비밀번호로 가입해요.
10. a로 2명, b로 4명을 골라 번호표를 한 장씩 뽑아요.
11. 로그인하지 않은 터미널에서 `curl -sI localhost:3000/ticket`을 쳐요.
12. `TEST_PW=비밀번호 node scripts/check-rules.mjs`를 쳐요.

**꼭 지킬 것**
- 번호표의 `userId`는 폼이 아니라 서버가 확인한 세션에서 가져와요.
- 세 계정은 같은 비밀번호로 가입해요. `check-rules.mjs`가 `TEST_PW` 하나로 세 계정에 로그인해요.

**완료 기준**
- 10번에서 a는 "1번 번호표를 뽑았어요", b는 "2번 번호표를 뽑았어요"가 나와요. a의 `/ticket`을 새로 고치면 `내 번호 1번`이 보여요. `getDocs`는 화면을 열 때 한 번만 읽어서, 뽑은 바로 뒤에는 안 보이는 게 맞아요. 6단계에서 바로 보이게 바꿔요.
- 11번 출력이 `HTTP/1.1 307 Temporary Redirect`와 `location: /login`이에요.
- 12번에서 a와 b는 `내 번호표 읽기: 성공 (1장)`, `모든 번호표 읽기: 막힘 (permission-denied)`이에요. `queue` 규칙이 아직 없어서 모두의 `지금 부르는 번호 읽기`가 `막힘 (permission-denied)`이에요.
- owner 줄은 5단계 전이라 `# owner@example.com (admin: false)`로 나오고, `모든 번호표 읽기`도 막혀요.

<details><summary>힌트</summary>

규칙은 거르개가 아니에요. 쿼리에서 `where`를 빼면 남의 번호표가 섞일 수 있어서 쿼리 전체가 `permission-denied`로 막혀요. 아직 `queue` 규칙이 없으니 check-rules의 "지금 부르는 번호 읽기"는 이 단계에서 막혀요.

</details>

다시 볼 강의: [로그인 (Auth)](../../119-firebase-auth)

### 5. 가게 화면에서 다음 번호를 불러요

**목표**: admin 표시가 있는 owner만 `/store`를 열고, "다음 번호 부르기"로 번호를 하나씩 불러요.

**할 일**
1. `scripts/make-admin.mjs`를 만들어요. [Firebase 4강](../../120-firebase-realtime) 슬라이드 14쪽의 파일이에요. 위쪽은 [Firebase 2강](../../118-firebase-firestore) 실습 4번의 `seed-menus.mjs`처럼 Admin SDK를 켜는 줄이에요.

   ```js
   // 실행: node --env-file=.env.local scripts/make-admin.mjs owner@example.com
   import { cert, initializeApp } from "firebase-admin/app";
   import { getAuth } from "firebase-admin/auth";

   initializeApp({
     credential: cert({
       projectId: process.env.FIREBASE_PROJECT_ID,
       clientEmail: process.env.FIREBASE_CLIENT_EMAIL,
       privateKey: process.env.FIREBASE_PRIVATE_KEY.replace(/\\n/g, "\n"),
     }),
   });

   const email = process.argv[2];
   const user = await getAuth().getUserByEmail(email);
   await getAuth().setCustomUserClaims(user.uid, { admin: true });
   console.log(`${email} 계정을 관리자로 표시했어요 (uid: ${user.uid})`);
   console.log("다시 로그인해야 새 표시가 토큰에 들어가요");
   ```
2. `data/tickets.ts`에 `callNext()`를 더해요. 트랜잭션 안에서 `queue/now` 문서의 `calling`(없으면 0)을 읽고, 그다음 번호의 번호표를 읽어요. 번호표가 없으면 `null`이에요. 있으면 `queue/now`에 새 번호를 쓰고 그 번호표의 `status`를 `"호출"`로 바꿔요.
3. `lib/auth.ts`에 `admin`과 `requireAdmin()`을 더해요. 다 더하면 예시 답안 [auth.ts](./solution/auth.ts)와 같아요.
4. Server Action `callNextTicket`을 만들어요. 첫 줄에서 `requireAdmin()`을 부르고, 부른 번호가 있으면 `N번 손님을 불렀어요`, `null`이면 `기다리는 손님이 없어요`를 돌려줘요.
5. `proxy.ts`가 세션 쿠키를 `verifySessionCookie`로 확인하게 바꾸고, matcher에 `/store`를 더해요. admin 표시가 없으면 403 "가게 계정만 볼 수 있어요"를 돌려줘요.
6. 규칙에 두 가지를 더해요. `tickets` 읽기에 `|| request.auth.token.admin == true`를 붙이고, `queue`는 누구나 읽되 쓰기는 막아요.
7. `components/StoreBoard.tsx`는 `onSnapshot`으로 `queue/now`와 모든 번호표(`orderBy("number")`)를 지켜봐요. 큰 번호, "다음 번호 부르기" 버튼, `기다리는 손님 N팀` 제목과 `2번 · 4명` 모양의 목록을 그려요. `app/store/page.tsx`는 제목과 `<StoreBoard />`만 그려요.
8. a로 로그인해 `/store`를 열어요.
9. 로그아웃하고 owner로 로그인해 `/store`를 열어요.
10. 다른 터미널에서 `node --env-file=.env.local scripts/make-admin.mjs owner@example.com`을 쳐요.
11. owner의 `/store`를 새로 고쳐요.
12. 로그아웃하고 owner로 다시 로그인해 `/store`를 열어요.
13. "다음 번호 부르기"를 한 번 눌러요.

**꼭 지킬 것**
- `callNextTicket`은 `proxy.ts`와 따로 첫 줄에서 `requireAdmin()`을 불러요. 두 번 막는 거예요.
- admin 표시는 화면 버튼이 아니라 서버 키를 가진 사람이 돌리는 `make-admin.mjs`로만 붙여요.

**완료 기준**
- 8번, 9번, 11번은 모두 403 "가게 계정만 볼 수 있어요"예요. 12번에서 처음 열려요.
- 10번 출력이 `owner@example.com 계정을 관리자로 표시했어요 (uid: …)`와 `다시 로그인해야 새 표시가 토큰에 들어가요` 두 줄이에요.
- 12번에서 열린 `/store`에 큰 번호 `0번`, `기다리는 손님 2팀`, 목록 `1번 · 2명`, `2번 · 4명`이 보여요.
- 13번 뒤 큰 번호가 `1번`, 버튼 아래가 "1번 손님을 불렀어요", 제목이 `기다리는 손님 1팀`이 되고 목록에 `2번 · 4명`만 남아요.

<details><summary>힌트</summary>

admin 표시는 다음에 새로 받는 ID 토큰부터 실려요. `__session` 쿠키는 로그인할 때의 표시를 그대로 갖고 있어서 다시 로그인해야 바뀌어요. `queue/now`처럼 이름을 정한 문서 하나는 `doc(db, "queue", "now")`로 지켜봐요.

</details>

다시 볼 강의: [실시간 주문 현황 만들기](../../120-firebase-realtime)

### 6. 손님 화면도 새로 고치지 않고 바뀌게 해요

**목표**: 손님 화면이 `onSnapshot`으로 지금 번호와 내 번호표를 지켜봐서, 가게가 부르면 새로 고치지 않고 바뀌어요.

**할 일**
1. `MyTicket`의 `getDocs`를 `onSnapshot`으로 바꾸고, `queue/now`도 지켜봐요.
2. 지켜보기가 셋(로그인, 내 번호표, 지금 번호)이니 `useEffect` 정리 함수에서 셋 다 끊어요.
3. 화면 위에 `지금 부르는 번호: 1번`처럼 지금 번호를 적어요.
4. 앞에 남은 팀은 `내 번호 - 지금 번호 - 1`이에요. 0 이상이면 `내 번호 2번 · 앞에 0팀`처럼, -1이면 `2번, 내 차례예요. 카운터로 와 주세요`처럼 보여 줘요.
5. 기다리는 번호표가 없을 때만 뽑기 폼을 보여 줘요.
6. 창 두 개를 나란히 열어요. 왼쪽은 owner의 `/store`, 오른쪽은 시크릿 창(또는 다른 브라우저)에서 b로 로그인한 `/ticket`이에요.
7. 왼쪽에서 "다음 번호 부르기"를 한 번 누르고, 한 번 더 눌러요.
8. `TEST_PW=비밀번호 node scripts/check-rules.mjs`를 다시 쳐요.

**꼭 지킬 것**
- 오른쪽 창은 시크릿 창이나 다른 브라우저로 열어요. 같은 브라우저의 보통 창은 쿠키를 같이 써서 한 계정만 로그인돼요.
- 손님 화면은 번호표의 `status` 대신 두 번호를 비교해서 내 차례를 정해요.

**완료 기준**
- 7번 전 오른쪽에 `지금 부르는 번호: 1번`과 `내 번호 2번 · 앞에 0팀`이 보여요.
- 첫 번째로 누르면 오른쪽이 새로 고치지 않고 `지금 부르는 번호: 2번`, `2번, 내 차례예요. 카운터로 와 주세요`로 바뀌어요. 왼쪽은 `2번`, `기다리는 손님 0팀`이에요.
- 두 번째로 누르면 왼쪽 버튼 아래에 "기다리는 손님이 없어요"가 나오고 큰 번호는 `2번` 그대로예요.
- 8번 출력이 완성하면의 check-rules 블록과 같아요.

![왼쪽 가게 화면에서 다음 번호를 부르자 오른쪽 손님 화면이 새로 고치지 않고 바뀐 두 창](./img/queue-ticket-two-windows.png)

<details><summary>힌트</summary>

번호표와 `queue/now`는 문서가 달라서 알림도 따로 와요. 지금 번호가 먼저 바뀌고 번호표의 `status`는 조금 뒤에 바뀌는 순간이 있어요. 그래서 손님 화면은 `status`보다 두 번호를 비교하는 편이 안전해요.

</details>

다시 볼 강의: [실시간 주문 현황 만들기](../../120-firebase-realtime)

## 마무리 체크리스트

- [ ] 웹 SDK로 번호표를 쓰면 `PERMISSION_DENIED`로 막히고, 번호는 서버의 트랜잭션에서만 1번, 2번 차례로 매겨져요
- [ ] 로그인하지 않고 `/ticket`을 열면 `/login`으로 가고, admin 표시가 없는 계정으로 `/store`를 열면 403 "가게 계정만 볼 수 있어요"가 나와요
- [ ] 가게 화면에서 다음 번호를 부르면 손님 화면이 새로 고치지 않고 `내 차례예요`로 바뀌어요
- [ ] 남은 손님이 없을 때 부르면 "기다리는 손님이 없어요"가 나와요
- [ ] `useEffect`의 정리 함수가 지켜보기 셋을 모두 끊어요
- [ ] check-rules 출력이 완성하면의 블록과 같고, 서비스 계정 키 이름에 `NEXT_PUBLIC_`이 없어요. Storage는 쓰지 않았어요

## 더 해 보기

- 기다리는 번호표가 있는 손님이 또 뽑지 못하게 `issueTicket`의 트랜잭션에서 막아 보세요.
- 가게 앞 화면용 `/board`를 만들어 로그인 없이 지금 부르는 번호만 크게 띄워 보세요. `queue` 규칙이 누구나 읽기라서 돼요.
- 손님이 줄에서 빠지는 취소 버튼을 더하고, `callNext`가 취소한 번호를 건너뛰게 해 보세요.

## 예시 답안

다 해 본 뒤에 비교해 보세요. 화면 모양과 문구는 달라도 규칙과 흐름이 같으면 괜찮아요. 파일은 [solution](./solution) 폴더에 있고, 프로젝트에서는 이 경로에 둬요.

- `firestore.rules` → `firestore.rules`
- `hello-queue.mjs` → `scripts/hello-queue.mjs` (1·2단계 모양이에요. 3단계부터는 막혀요)
- `tickets.ts` → `data/tickets.ts`
- `actions.ts` → `app/actions.ts`
- `MyTicket.tsx` → `components/MyTicket.tsx`
- `StoreBoard.tsx` → `components/StoreBoard.tsx`
- `proxy.ts` → `proxy.ts`
- `auth.ts` → `lib/auth.ts` (4강 끝 모양과 같아요)

`firestore.rules` (6단계 끝)

```
rules_version = '2';
service cloud.firestore {
  match /databases/{database}/documents {
    // 번호표: 손님은 자기 번호표만, 가게(admin 표시)는 모두 읽어요. 쓰기는 서버만 해요
    match /tickets/{id} {
      allow read: if request.auth != null
                  && (request.auth.uid == resource.data.userId
                      || request.auth.token.admin == true);
      allow write: if false;
    }
    // 지금 부르는 번호: 가게 앞 화면에도 띄우니 누구나 읽어요. 쓰기는 서버만 해요
    match /queue/{id} {
      allow read: if true;
      allow write: if false;
    }
  }
}
```

2단계 규칙은 `tickets`에 이 두 줄만 있었어요.

```
allow read: if true;
allow create: if request.resource.data.partySize is int
              && request.resource.data.partySize >= 1
              && request.resource.data.partySize <= 6;
```

`data/tickets.ts`

```ts
import "server-only";
import { adminDb } from "@/lib/firebase/admin";

export type Ticket = {
  number: number;
  partySize: number;
  userId: string;
  status: "대기" | "호출";
  createdAt: string;
};

// 문서 ID는 번호표 번호를 글자로 바꾼 값이에요 ("1", "2", ...)
const ticketsRef = adminDb.collection("tickets");
// 지금 부르는 번호를 담는 문서 하나예요
const nowRef = adminDb.collection("queue").doc("now");

export async function issueTicket(
  user: { uid: string },
  partySize: number,
): Promise<Ticket> {
  // 마지막 번호를 읽고 다음 번호로 쓰는 일을 한 번에 해요
  return adminDb.runTransaction(async (tx) => {
    const last = await tx.get(ticketsRef.orderBy("number", "desc").limit(1));
    const ticket: Ticket = {
      number: (last.docs[0]?.get("number") ?? 0) + 1,
      partySize,
      // 누구 번호표인지는 폼이 아니라 서버가 확인한 세션에서 가져와요
      userId: user.uid,
      status: "대기",
      createdAt: new Date().toISOString(),
    };
    tx.create(ticketsRef.doc(String(ticket.number)), ticket);
    return ticket;
  });
}

// 다음 번호를 불러요. 기다리는 번호표가 없으면 null이에요
export async function callNext(): Promise<number | null> {
  return adminDb.runTransaction(async (tx) => {
    // 트랜잭션 안에서는 읽기를 먼저, 쓰기를 나중에 해요
    const now = await tx.get(nowRef);
    const next = (now.get("calling") ?? 0) + 1;
    const nextRef = ticketsRef.doc(String(next));
    const ticket = await tx.get(nextRef);
    if (!ticket.exists) {
      return null;
    }
    tx.set(nowRef, { calling: next });
    tx.update(nextRef, { status: "호출" });
    return next;
  });
}
```

`components/MyTicket.tsx` (`useEffect` 부분)

```tsx
useEffect(() => {
  // 지금 부르는 번호는 문서 하나라서 doc으로 지켜봐요
  const stopNow = onSnapshot(
    doc(db, "queue", "now"),
    (snap) => setCalling(snap.get("calling") ?? 0),
    (e) => setError(e.message),
  );

  let stopTickets = () => {};
  const stopAuth = onAuthStateChanged(auth, (user) => {
    stopTickets();
    if (!user) {
      setTickets([]);
      return;
    }
    // 규칙이 "내 번호표"만 허락하니까 쿼리에도 같은 조건을 넣어요
    const q = query(collection(db, "tickets"), where("userId", "==", user.uid));
    stopTickets = onSnapshot(
      q,
      (snap) => {
        const list = snap.docs.map((d) => d.data() as MyTicketData);
        setTickets(list.sort((a, b) => b.number - a.number));
      },
      (e) => setError(e.message),
    );
  });

  // 화면을 떠나면 세 구독을 모두 끊어요
  return () => {
    stopNow();
    stopTickets();
    stopAuth();
  };
}, []);
```

아래는 실제로 실행한 출력이에요. 문서 ID와 uid는 실행할 때마다 달라요.

1단계에서 번호표 두 장을 썼어요.

```text
$ node scripts/hello-queue.mjs 2
새 번호표 ID: BYQS7IKYCgfVXx7LE96q
BYQS7IKYCgfVXx7LE96q 2명
$ node scripts/hello-queue.mjs 4
새 번호표 ID: TWzzzSP4OBeXTLJmWZRW
BYQS7IKYCgfVXx7LE96q 2명
TWzzzSP4OBeXTLJmWZRW 4명
```

2단계에서 9명을 보내면 7번째 줄 `allow create`가 거짓이 돼요. 3단계에서 `allow write: if false;`로 바꾼 뒤에는 2명도 같은 오류로 막혀요. 오류 부분만 옮겼어요.

```text
$ node scripts/hello-queue.mjs 9
[FirebaseError: 7 PERMISSION_DENIED: 
false for 'create' @ L7] {
  code: 'permission-denied',
```

4단계 끝에서 돌린 check-rules예요. a와 b는 자기 번호표만 읽고, 아직 admin 표시와 `queue` 규칙이 없어서 owner도 모든 번호표를 못 읽어요.

```text
$ TEST_PW=… node scripts/check-rules.mjs
# 로그인하지 않은 사람
  모든 번호표 읽기: 막힘 (permission-denied)
  지금 부르는 번호 읽기: 막힘 (permission-denied)
  번호표 직접 쓰기: 막힘 (permission-denied)
# a@example.com (admin: false)
  내 번호표 읽기: 성공 (1장)
  모든 번호표 읽기: 막힘 (permission-denied)
  지금 부르는 번호 읽기: 막힘 (permission-denied)
  번호표 직접 쓰기: 막힘 (permission-denied)
# b@example.com (admin: false)
  내 번호표 읽기: 성공 (1장)
  모든 번호표 읽기: 막힘 (permission-denied)
  지금 부르는 번호 읽기: 막힘 (permission-denied)
  번호표 직접 쓰기: 막힘 (permission-denied)
# owner@example.com (admin: false)
  내 번호표 읽기: 성공 (0장)
  모든 번호표 읽기: 막힘 (permission-denied)
  지금 부르는 번호 읽기: 막힘 (permission-denied)
  번호표 직접 쓰기: 막힘 (permission-denied)
```

4단계부터는 쿠키 없이 `/ticket`을 부르면 로그인 화면으로 보내요. 5단계에서는 owner에게 admin 표시를 붙였어요.

```text
$ curl -sI localhost:3000/ticket
HTTP/1.1 307 Temporary Redirect
location: /login
$ node --env-file=.env.local scripts/make-admin.mjs owner@example.com
owner@example.com 계정을 관리자로 표시했어요 (uid: 7pYsN5rv3Lh0wNTcs36hRsLEjnZi)
다시 로그인해야 새 표시가 토큰에 들어가요
```

---

<!-- curriculum:nav -->

[미니 프로젝트 목록](../README.md) · [커리큘럼](../../README.md)

<!-- /curriculum:nav -->
