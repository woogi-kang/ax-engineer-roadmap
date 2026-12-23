# Firebase 4강 강사용

[강의로 돌아가기](../README.md)

## 출처

아래 문서를 2026-12-17에 읽고 슬라이드와 README에 옮겼어요. 콘솔 메뉴 이름은 2026-12-23에 다시 봤어요.

| 내용 | 문서 | 읽은 날 |
| --- | --- | --- |
| `onSnapshot`의 첫 호출은 지금 내용으로 바로 오고, 내용이 바뀔 때마다 다시 불려요. 돌려받은 함수로 끊어요 | [Get realtime updates with Cloud Firestore](https://firebase.google.com/docs/firestore/query-data/listen) | 2026-12-17 |
| 리스너는 결과에 문서가 추가되거나 바뀔 때마다 읽기 1번, 오프라인 저장을 켠 리스너가 30분 넘게 끊기면 새 쿼리로 세요, 결과가 없어도 쿼리마다 읽기 1번 | [Understand Cloud Firestore billing](https://firebase.google.com/docs/firestore/pricing) (2026-12-14 갱신본) | 2026-12-17 |
| 커스텀 클레임은 1000바이트까지, 다음 새 ID 토큰에 실려요, `getIdToken(true)`로 새로 받아요, 접근 권한에만 써요 | [Control access with custom claims and security rules](https://firebase.google.com/docs/auth/admin/custom-claims) (2026-12-14 갱신본) | 2026-12-17 |
| 세션 쿠키는 ID 토큰과 같은 클레임을 가져요, 유효 기간은 5분~2주 | [Manage session cookies](https://firebase.google.com/docs/auth/admin/manage-cookies) | 2026-12-17 |
| 보안 규칙은 거르개가 아니에요. 쿼리는 전부 되거나 전부 막혀요 | [Securely query data](https://firebase.google.com/docs/firestore/security/rules-query) | 2026-12-17 |
| Spark의 하루 무료 한도: 읽기 50,000, 쓰기 20,000 | [Firebase pricing](https://firebase.google.com/pricing) | 2026-12-17 |
| 콘솔에서 Storage를 여는 자리(Databases & Storage > Storage) | [Get started with Cloud Storage on Web](https://firebase.google.com/docs/storage/web/start) | 2026-12-23 |
| Firestore 사용량은 콘솔의 Usage 화면에서 봐요. 어림값이고 청구되는 횟수가 더 많을 수 있어요 | [Monitor usage](https://firebase.google.com/docs/firestore/monitor-usage) | 2026-12-23 |
| Usage 탭의 자리(Databases & Storage > Firestore > Usage), 한국어 이름 "데이터베이스 및 스토리지"와 "사용량" | [Understand Cloud Firestore billing](https://firebase.google.com/docs/firestore/pricing), [한국어판](https://firebase.google.com/docs/firestore/pricing?hl=ko) (2026-12-08 갱신본) | 2026-12-23 |
| Blaze로 올리려면 Cloud Billing 계정을 연결해야 해요 | [FAQs about changes to Cloud Storage for Firebase announced in September 2024](https://firebase.google.com/docs/storage/faqs-storage-changes-announced-sept-2024) | 2026-12-23 |
| Cloud Storage for Firebase는 기본 버킷도 Blaze 요금제가 필요해요 | [FAQs about changes to Cloud Storage for Firebase announced in September 2024](https://firebase.google.com/docs/storage/faqs-storage-changes-announced-sept-2024) | 2026-12-17 |

24쪽의 하루 216,000번과 90번은 잰 값이 아니라 요금 문서의 규칙으로 한 계산이에요(관리자 화면 하나를 10시간, 주문 30개). Manage session cookies와 Securely query data 문서에는 갱신 날짜가 보이지 않았어요.

## 파일 구조와 다시 만드는 법

```
start/               이 강의를 시작할 때의 next-cafe 파일 (3강 끝 모양)
slides/
  deck.json          장 순서와 파트 구분
  *.html             한 장에 한 파일 (1920x1080, 발표자 노트는 <aside>)
tools/
  pages/f119/        3강 끝 모양의 파일 (git show f119:<파일>)
  pages/f120/        4강 끝 모양의 파일 (git show f120:<파일>)
  pages/poll|count|leak|nofilter/   variants를 덮어쓴 파일 (슬라이드에 보여 주는 용도)
  variants/          실험용으로 태그 위에 덮어쓰는 파일
    poll/            3강 OrderAdmin에 refetchInterval: 5000
    count/           4강 MyOrders 알림 함수에 console.log("주문 알림", …)
    leak/            count에서 정리 함수를 뺀 것
    nofilter/        4강 MyOrders 쿼리에서 where를 뺀 것
  practice/          listen-menu.mjs, change-price.mjs (2파트 실습 파일)
  capture/
    use.sh           클론을 태그로 맞추고 포트를 4강용으로 바꾼 뒤 variants를 덮어써요
    srv.sh           next dev(3120)와 에뮬레이터를 켜고 꺼요
    cap.mjs          Playwright로 두 브라우저를 열어 화면, 시간, 상태 코드를 받아요
    curl.sh          GET /api/orders의 curl 명령과 출력을 그대로 적어요
    claim-token.mjs  직원 계정 토큰의 admin 값과 permission-denied를 웹 SDK로 확인해요
    mini.mjs         listen-menu와 change-price를 시간과 함께 실행해요
    touch-order.mjs  Admin SDK로 주문 하나의 상태를 바꿔요 (구독 수 세기 실험)
    run.sh           위 순서를 처음부터 끝까지 돌려요
  collect.py         캡처 폴더를 out/res.json, out/shots/로 모으고 pages/를 만들어요
  out/res.json       슬라이드에 넣은 실제 출력
  out/shots/         슬라이드에 넣은 실제 화면
  base.py, gen.py    편집기, 브라우저, 터미널, 규칙 카드 그림
  slides.py          장 내용
firebase-realtime-slides.html   배포용 HTML
firebase-realtime-slides.pdf    슬라이드 PDF (Git에 올리지 않아요)
```

- 코드는 next-cafe 저장소의 태그 `f119`에서 시작해 `f120`에서 끝나요. `git diff f119 f120`이 이 챕터의 코드 전부예요. 새로 생긴 파일은 `scripts/make-admin.mjs`이고, 고친 파일은 `components/MyOrders.tsx`, `components/OrderAdmin.tsx`, `app/admin/orders/page.tsx`, `app/api/orders/route.ts`, `app/api/orders/[id]/route.ts`, `lib/order-api.ts`, `lib/auth.ts`, `proxy.ts`, `firestore.rules`, `data/menus.ts`, `app/admin/actions.ts`, `components/MenuForm.tsx`예요. `listen-menu.mjs`와 `change-price.mjs`는 태그에 없는 실습 파일이라 `tools/practice/`에 따로 뒀어요.
- 출력은 firebase 13.5.1(웹 SDK), firebase-admin 14.7.0, firebase-tools 16.0.0의 Emulator Suite, Next.js 16.5.1, Node.js v26.14.0에서 받았어요. 실제 Firebase 프로젝트와 Google 계정은 쓰지 않았어요(프로젝트 아이디 `demo-next-cafe`).
- 다른 챕터와 같은 컴퓨터에서 찍느라 포트를 바꿔서 띄웠어요. next dev 3120, Firestore 8380, websocket 9180, Auth 9399, Emulator UI 4300이에요. `collect.py`가 출력에 남은 포트를 수업 기본값 3000, 8080, 9099, 4000으로 바꿔 적었어요. 슬라이드의 주소 표시줄도 기본값으로 그렸어요.
- 20쪽(Storage 요금제 안내)과 30쪽(Firestore 사용량)은 화면 대신 누르는 순서를 글로 적었어요. 콘솔의 한국어 글자는 직접 보지 못했으니, 나중에 화면을 찍는 분은 순서와 이름이 두 쪽과 같은지 먼저 확인해요.
- 시간(2.18초, 2.19초, 27ms, 13ms, 4.4초, 4.5초, 1.0초, 60초에 11번)은 Playwright로 띄운 브라우저 둘을 한 컴퓨터에서 돌려 잰 값이에요. 버튼을 누르거나 주문 요청이 끝난 때부터 글자가 화면에 나타난 때까지예요. 한 번 잰 값이라 돌릴 때마다 조금씩 달라요.
- 25쪽의 1번과 12번은 `count`, `leak` 변형에서 손님 a로 메뉴와 내 주문을 다섯 번 오간 뒤 `touch-order.mjs`로 주문 하나를 바꾸고, 그 뒤에 찍힌 "주문 알림" 줄을 센 값이에요. 개발 모드(StrictMode)라 정리 함수가 없으면 들어올 때마다 구독이 2개씩 남아요. 알림 함수는 구독 수만큼 불리지만 서버로 가는 연결은 하나예요. 같은 쿼리로 `onSnapshot`을 여섯 번 부르고 디버그 기록을 세었더니 알림 함수는 6번, 서버로 보낸 `addTarget`은 1번이었어요(firebase 13.5.1, 에뮬레이터, 2026-12-23).
- 테스트 계정은 에뮬레이터에만 있는 `owner@example.com`, `a@example.com`, `staff@example.com`이에요. 비밀번호는 저장소에 두지 않고 실행할 때 `TEST_PW`로 넘겨요. 화면의 uid는 에뮬레이터가 만든 값이에요.
- `.env.local`의 비공개 키는 덱과 README에 넣지 않았어요. `collect.py`가 출력에 키나 토큰이 섞이면 `-----BEGIN PRIVATE KEY-----\nMIIE…`처럼 가려요.
- `make-admin.mjs`는 표시를 붙이기만 해요. 빼는 스크립트는 태그에 없어요. 표시를 빼도 이미 만든 세션 쿠키는 만료될 때까지(3강에서 만든 쿠키는 5일) 옛 표시를 가져요.
- 이 환경은 Google Fonts에 닿지 않아 next dev는 Next.js 18강의 `fontmock.js`를 `NEXT_FONT_GOOGLE_MOCKED_RESPONSES`로 넘겨 글꼴 응답만 흉내 냈어요.

```bash
# 1. 출력과 화면을 처음부터 다시 받아요 (챕터 폴더에서, 클론은 /home/claude/w/r120)
TEST_PW=… bash tools/capture/run.sh
# 2. 캡처 폴더를 res.json, shots/, pages/로 모아요 (포트를 기본값으로 바꾸고 키를 가려요)
python3 tools/collect.py /home/claude/w/cap120 /home/claude/w/r120
# 3. 장 만들기와 검사
python3 tools/gen.py slides
node ../tools/build_player.js slides firebase-realtime-slides.html
node ../tools/export.js slides firebase-realtime-slides.pdf
node ../tools/check.js slides /home/claude/review/120check
node ../tools/boxcheck.js slides
node ../tools/playshots.js firebase-realtime-slides.html /home/claude/review/120
```

- `run.sh`는 `use.sh`로 태그를 바꿔 가며 `cap.mjs`의 단계(signups, why119, get119, poll119, f120, count, nofilter, emuui)를 차례로 부르고, 끝나면 dev 서버와 에뮬레이터를 끄고 클론을 `f120`으로 되돌려요. 단계 하나만 다시 받을 때는 `use.sh`, `srv.sh emu <로그>`, `srv.sh dev <로그>`를 먼저 부르고 `node tools120/capture/cap.mjs <단계>`를 클론에서 실행해요.
