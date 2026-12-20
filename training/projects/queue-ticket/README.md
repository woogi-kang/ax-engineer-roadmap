# 가게 대기 번호표

<!-- curriculum:top -->

| 과&#8288;목 | 난&#8288;이&#8288;도 | 예상 시간 | 복습 강의 |
| --- | --- | --- | --- |
| Firebase | 응용 | 4시간 | Firebase 1~4강 |

<!-- /curriculum:top -->

> 손님은 번호표를 뽑고 내 차례를 기다리고, 가게 화면은 다음 번호를 부르는 앱을 만들어요. 에뮬레이터와 보안 규칙, Admin SDK와 트랜잭션, 로그인과 세션 쿠키, `onSnapshot`과 admin 표시까지 Firebase 과목에서 배운 것을 새 프로젝트 하나에서 다시 써요.

## 완성하면

- 손님은 `/ticket`에서 인원을 고르고 번호표를 뽑아요. "1번 번호표를 뽑았어요"와 함께 `내 번호 1번 · 앞에 0팀`이 보이고, 가게가 1번을 부르면 새로 고치지 않아도 `1번, 내 차례예요. 카운터로 와 주세요`로 바뀌어요.
- 가게는 admin 표시가 붙은 `owner@example.com`으로만 `/store`를 열어요. 다음 번호 부르기를 누르면 큰 번호가 바뀌고, 그 번호가 기다리는 손님 목록에서 빠져요. 아무도 안 남았으면 "기다리는 손님이 없어요"가 나와요.
- 번호표 번호는 서버만 매겨요. 브라우저에서 직접 쓰면 규칙에 막혀요.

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

- `npx create-next-app@latest queue-ticket`으로 새 프로젝트를 만들어요. 질문에는 [Next.js 2강](../../95-nextjs-setup)과 같게 답해요.
- JDK 25 이상이 있어야 에뮬레이터가 켜져요. `java -version`으로 먼저 봐요.
- 모든 실습은 에뮬레이터로 해요. 프로젝트 ID는 `demo-queue-ticket`이에요. 콘솔 프로젝트도, 카드 등록도 필요 없어요. 무료 Spark 요금제 안에서 끝나게 Storage는 쓰지 않아요.
- 이 문서에서 1강~4강은 Firebase 과목의 강의예요.
- 시작 파일을 받아 둬요. 로그인 파일들은 3강에서 쓴 것과 같고, 로그인한 뒤 `/ticket`으로 가게만 바꿨어요.
  - [env.example](./starter/env.example) → `.env.local` (3단계에서 넣어요. 서비스 계정 키 두 칸은 next-cafe의 `.env.local`에서 옮겨요)
  - [LoginForm.tsx](./starter/LoginForm.tsx) → `components/LoginForm.tsx` (4단계)
  - [AuthNav.tsx](./starter/AuthNav.tsx) → `components/AuthNav.tsx` (4단계)
  - [session-route.ts](./starter/session-route.ts) → `app/api/session/route.ts` (4단계)
  - [login-page.tsx](./starter/login-page.tsx) → `app/login/page.tsx` (4단계)
  - [check-rules.mjs](./starter/check-rules.mjs) → `scripts/check-rules.mjs` (4단계와 6단계에서 규칙을 확인해요)
- 테스트 계정은 손님 `a@example.com`, `b@example.com`과 가게 `owner@example.com`이에요. 셋 다 `/login`에서 같은 비밀번호로 가입해요.

## 단계

### 1. 에뮬레이터를 켜고 첫 번호표를 써요

- `npm install firebase`와 `npm install -D firebase-tools`로 설치해요.
- 1강과 같은 `firebase.json`을 만들고 `npx firebase emulators:start --project demo-queue-ticket`으로 켜요. 이 터미널은 켜 둔 채로 둬요.
- `scripts/hello-queue.mjs`를 만들어요. 웹 SDK로 `tickets` 컬렉션에 `{ partySize }` 문서를 `addDoc`으로 하나 쓰고, `getDocs`로 모두 읽어 `문서 ID 2명`처럼 찍어요. 인원은 `process.argv[2]`로 받아요.
- `node scripts/hello-queue.mjs 2`, `node scripts/hello-queue.mjs 4`를 차례로 쳐서 문서가 두 개 쌓이는지 봐요.
- `.gitignore`에 `firebase-debug.log`, `firestore-debug.log`, `ui-debug.log`를 더해요.

<details><summary>힌트</summary>

스크립트의 `initializeApp`에 넣는 `projectId`는 켤 때 준 `--project` 값과 같아야 해요. 데모 프로젝트라 `apiKey`는 아무 글자나 돼요. 스크립트가 끝나지 않고 `ECONNREFUSED`만 찍으면 에뮬레이터가 꺼진 거예요.

</details>

다시 볼 강의: [Firebase 소개와 요금제](../../117-firebase-intro)

### 2. 규칙으로 인원을 1~6명만 받아요

- `firestore.rules`에 `tickets`를 적어요. 읽기는 누구나, 만들기는 `partySize`가 정수이고 1 이상 6 이하일 때만 허락해요.
- 저장하면 에뮬레이터 터미널에 `Rules updated.`가 떠요.
- `node scripts/hello-queue.mjs 9`, `0`, `2.5`를 쳐서 셋 다 `PERMISSION_DENIED`로 막히는지 봐요. `@ L7`이 규칙 파일의 몇째 줄인지 찾아봐요.

<details><summary>힌트</summary>

1강의 `text is string`처럼 정수인지는 `is int`로 물어요. 크기 비교는 `>=`, `<=`이고 조건은 `&&`로 이어요. `2.5`는 정수가 아니라서 `is int`에서 걸려요.

</details>

다시 볼 강의: [Firebase 소개와 요금제](../../117-firebase-intro)

### 3. 번호는 서버에서만 매겨요

`addDoc`은 20글자 자동 ID를 만들어서 "몇 번"이 없어요. 번호를 브라우저가 정하게 두면 아무나 1번을 적을 수 있어요. 그래서 번호는 서버의 Admin SDK가 매기고, 브라우저의 쓰기는 모두 막아요.

- `npm install firebase-admin server-only zod`로 설치해요.
- `lib/firebase/client.ts`는 1강, `lib/firebase/admin.ts`는 2강의 파일과 같게 만들어요.
- `data/tickets.ts`에 `issueTicket(partySize)`를 만들어요. `runTransaction` 안에서 번호가 가장 큰 번호표를 읽고, 그다음 번호로 `tx.create`해요. 문서 ID는 `String(번호)`, 칸은 `number`, `partySize`, `status: "대기"`, `createdAt`이에요.
- `app/actions.ts`에 Server Action `takeTicket`을 만들어요. zod로 인원이 1~6명인지 다시 검사하고 `issueTicket`을 불러요. 성공하면 `1번 번호표를 뽑았어요`, 9명이면 `6명까지 받아요`를 돌려줘요.
- `components/MyTicket.tsx`에 인원 select와 번호표 뽑기 버튼을 두고 `useActionState`로 메시지를 보여 줘요. `app/ticket/page.tsx`는 제목과 `<MyTicket />`만 그려요.
- 규칙의 `tickets` 쓰기를 `allow write: if false;`로 바꿔요. 이제 `hello-queue.mjs`는 인원이 맞아도 막혀요.

<details><summary>힌트</summary>

트랜잭션 안에서는 읽기(`tx.get`)를 먼저, 쓰기(`tx.create`)를 나중에 해요. 두 손님이 같은 순간에 뽑아도 늦은 쪽이 다시 읽고 다음 번호를 받아요. 번호표가 하나도 없을 때는 `last.docs[0]`이 없으니 `?? 0`으로 0번에서 시작해요.

</details>

다시 볼 강의: [Firestore 데이터베이스](../../118-firebase-firestore)

### 4. 로그인한 손님만 뽑고 내 번호표만 읽어요

- 로그인 시작 파일 네 개를 넣고, `app/layout.tsx`의 위쪽 메뉴에 `<AuthNav />`를 더해요.
- `client.ts`에 `getAuth`와 `connectAuthEmulator`, `admin.ts`에 `adminAuth`를 더해요. `lib/auth.ts`의 `getUser()`는 3강과 같아요.
- `takeTicket`은 맨 앞에서 `getUser()`를 불러요. 로그인하지 않았으면 `로그인하고 번호표를 뽑아 주세요`를 돌려주고, 번호표의 `userId`에는 세션에서 꺼낸 uid를 넣어요.
- `proxy.ts`로 `__session` 쿠키가 없을 때 `/ticket`을 `/login`으로 보내요.
- 규칙을 바꿔요. `tickets`는 로그인한 사람이 자기 `userId`와 같은 문서만 읽어요.
- `MyTicket`에서 `where("userId", "==", user.uid)`로 내 번호표를 읽어 `내 번호 1번`처럼 보여 줘요. 이번 단계는 `getDocs`로 한 번만 읽어도 돼요.
- a와 b로 번호표를 한 장씩 뽑고 `TEST_PW=비밀번호 node scripts/check-rules.mjs`를 쳐요. a와 b 모두 내 번호표는 성공, 모든 번호표는 막혀야 해요.

<details><summary>힌트</summary>

규칙은 거르개가 아니에요. 쿼리에서 `where`를 빼면 남의 번호표가 섞일 수 있어서 쿼리 전체가 `permission-denied`로 막혀요. 아직 `queue` 규칙이 없으니 check-rules의 "지금 부르는 번호 읽기"는 이 단계에서 막혀요.

</details>

다시 볼 강의: [로그인 (Auth)](../../119-firebase-auth)

### 5. 가게 화면에서 다음 번호를 불러요

- next-cafe의 `scripts/make-admin.mjs`를 그대로 옮겨 와요. owner로 가입한 뒤 `node --env-file=.env.local scripts/make-admin.mjs owner@example.com`을 쳐요.
- `data/tickets.ts`에 `callNext()`를 더해요. 트랜잭션 안에서 `queue/now` 문서의 `calling`(없으면 0)을 읽고, 그다음 번호의 번호표를 읽어요. 번호표가 없으면 `null`이에요. 있으면 `queue/now`에 새 번호를 쓰고 그 번호표의 `status`를 `"호출"`로 바꿔요.
- `lib/auth.ts`에 `admin`과 `requireAdmin()`을 더하고, Server Action `callNextTicket`은 첫 줄에서 `requireAdmin()`을 불러요.
- `proxy.ts`가 세션 쿠키를 `verifySessionCookie`로 확인하게 바꾸고, matcher에 `/store`를 더해요. admin 표시가 없으면 403 "가게 계정만 볼 수 있어요"를 돌려줘요.
- 규칙에 두 가지를 더해요. `tickets` 읽기에 `|| request.auth.token.admin == true`를 붙이고, `queue`는 누구나 읽되 쓰기는 막아요.
- `components/StoreBoard.tsx`는 `onSnapshot`으로 `queue/now`와 모든 번호표(`orderBy("number")`)를 지켜봐요. 큰 번호, 다음 번호 부르기 버튼, 기다리는 손님 목록을 그려요. `app/store/page.tsx`는 제목과 `<StoreBoard />`만 그려요.
- a로 `/store`를 열면 403이에요. owner는 make-admin 직후 새로 고쳐도 403이고, 로그아웃하고 다시 로그인하면 열려요.

<details><summary>힌트</summary>

admin 표시는 다음에 새로 받는 ID 토큰부터 실려요. `__session` 쿠키는 로그인할 때의 표시를 그대로 갖고 있어서 다시 로그인해야 바뀌어요. `queue/now`처럼 이름을 정한 문서 하나는 `doc(db, "queue", "now")`로 지켜봐요.

</details>

다시 볼 강의: [실시간 주문 현황 만들기](../../120-firebase-realtime)

### 6. 손님 화면도 새로 고치지 않고 바뀌게 해요

- `MyTicket`의 `getDocs`를 `onSnapshot`으로 바꾸고, `queue/now`도 지켜봐요. 지켜보기가 셋(로그인, 내 번호표, 지금 번호)이니 `useEffect` 정리 함수에서 셋 다 끊어요.
- 앞에 남은 팀은 `내 번호 - 지금 번호 - 1`이에요. 0 이상이면 `앞에 N팀`, -1이면 내 차례예요. 기다리는 번호표가 없을 때만 뽑기 폼을 보여 줘요.
- 창 두 개를 나란히 열어요. 왼쪽은 owner의 `/store`, 오른쪽은 a의 `/ticket`이에요. 왼쪽에서 다음 번호를 부르면 오른쪽이 새로 고치지 않고 바뀌는지 봐요.
- 마지막으로 check-rules를 다시 돌려 완성 화면과 같은지 봐요.

<details><summary>힌트</summary>

번호표와 `queue/now`는 문서가 달라서 알림도 따로 와요. 지금 번호가 먼저 바뀌고 번호표의 `status`는 조금 뒤에 바뀌는 순간이 있어요. 그래서 손님 화면은 `status`보다 두 번호를 비교하는 편이 안전해요.

</details>

다시 볼 강의: [실시간 주문 현황 만들기](../../120-firebase-realtime)

## 마무리 체크리스트

- [ ] 웹 SDK로 번호표를 쓰면 막히고, 번호는 서버의 트랜잭션에서만 매겨져요
- [ ] check-rules 출력이 완성 화면과 같아요
- [ ] 로그인하지 않고 `/ticket`을 열면 `/login`으로 가고, admin 표시가 없는 계정으로 `/store`를 열면 403이 나와요
- [ ] 가게 화면에서 다음 번호를 부르면 손님 화면이 새로 고치지 않고 바뀌어요
- [ ] `useEffect`의 정리 함수가 지켜보기를 모두 끊어요
- [ ] 서비스 계정 키 이름에 `NEXT_PUBLIC_`이 없고, Storage는 쓰지 않았어요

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

4단계 끝에서 돌린 check-rules예요. a와 b는 자기 번호표만 읽고, 아직 admin 줄과 `queue` 규칙이 없어서 owner도 모든 번호표를 못 읽어요.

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
# owner@example.com (admin: true)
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
