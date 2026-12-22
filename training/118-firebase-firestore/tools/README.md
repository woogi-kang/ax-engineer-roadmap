# Firebase 2강 강사용

[강의로 돌아가기](../README.md)

## 출처

아래 문서를 2026-12-16~17에 읽고 슬라이드와 README에 옮겼어요.

| 내용 | 문서 | 읽은 날 |
| --- | --- | --- |
| Admin SDK 설치, 서비스 계정 키(새 비공개 키 생성), `cert`로 앱 만들기 | [Add the Firebase Admin SDK to your server](https://firebase.google.com/docs/admin/setup) | 2026-12-16 |
| 서버용 라이브러리는 보안 규칙을 모두 건너뛰고 IAM으로 권한을 받아요 | [Get started with Cloud Firestore Security Rules](https://firebase.google.com/docs/firestore/security/get-started) | 2026-12-16 |
| 트랜잭션은 읽기를 쓰기보다 먼저 하고, 함수가 여러 번 돌 수 있어요 | [Transactions and batched writes](https://firebase.google.com/docs/firestore/manage-data/transactions) | 2026-12-16 |
| `FIRESTORE_EMULATOR_HOST`가 있으면 Admin SDK가 에뮬레이터로 가요 | [Connect your app to the Cloud Firestore Emulator](https://firebase.google.com/docs/emulator-suite/connect_firestore) | 2026-12-16 |
| 문서를 읽고 쓰고 지운 수만큼 세고, 결과가 없는 쿼리도 읽기 1번, 무료 한도는 태평양 시간 자정 무렵에 다시 채워져요 | [Understand Cloud Firestore billing](https://firebase.google.com/docs/firestore/pricing) | 2026-12-17 |
| Spark의 하루 무료 한도: 읽기 50,000, 쓰기 20,000, 지우기 20,000 | [Firebase pricing](https://firebase.google.com/pricing) | 2026-12-17 |

`credentials` 경고가 어디서 찍히는지는 문서에서 찾지 못했어요. 우리 코드에 그 단어가 없고, 경고가 나도 결과가 같다는 것까지만 직접 확인했어요.

## 파일 구조

```
start/             이 강의를 시작할 때의 next-cafe 파일 (1강 끝 모양)
slides/
  deck.json        슬라이드 순서와 파트 구분
  *.html           한 장에 한 파일 (1920×1080, 발표자 노트는 <aside>)
tools/
  capture.sh       f117과 f118 next-cafe, 에뮬레이터에서 수업 순서대로 명령을 실행하고 화면을 찍어요
  shots.js         capture.sh가 부르는 Playwright 화면 캡처
  race.mjs         관리자 둘이 동시에 메뉴를 더하는 실험. 수강생은 scripts/race.mjs로 저장해 돌려요
  try-delete.mjs   없는 문서 99를 지워 보는 실험. 수강생은 scripts/try-delete.mjs로 저장해 돌려요
  variants/        오류 장면용으로 f118 위에 덮어쓰는 파일 (e_browser_write, e_client_admin, e_leak, e_no_replace)
  collect.py       capture.sh의 출력을 tools/out/res.json으로 모으고, 쓰는 화면을 tools/out/shots/로 복사해요. 키와 포트를 바꿔 적어요
  base.py          편집기, 터미널, 브라우저 그림
  gen.py           장 생성 (도우미를 정의하고 slides.py를 실행)
  slides.py        34장의 내용
  out/             res.json, shots/*.png, pending_shots.json
firebase-firestore-slides.html   배포용 HTML
firebase-firestore-slides.pdf    슬라이드 PDF (커밋하지 않아요)
```

- 코드는 바꾸지 않아요. 시작은 next-cafe 태그 `f117`, 끝은 `f118`이에요. 오류 장면은 `tools/variants/`의 파일을 `f118` 위에 잠깐 덮어써서 재현하고, 끝나면 `f118`로 되돌려요.
  - `e_browser_write`: `/try-write` 실험 페이지(웹 SDK로 `menus` 읽기, 문서 1에 `setDoc`). 19쪽과 23쪽
  - `e_client_admin`: `"use client"`인 `KioskBoard.tsx`가 `adminDb`를 불러요. 24쪽
  - `e_leak`: `.env.local`에 `NEXT_PUBLIC_FIREBASE_PRIVATE_KEY`를 더하고 `KioskBoard.tsx`에서 찍어요. 25쪽. `grep`으로 `.next/static/chunks/`의 파일 하나에서 키를 찾았어요
  - `e_no_replace`: `admin.ts`에서 `replace`를 뺐어요. `.env.local`의 키도 큰따옴표 없이 바꿔 넣고 찍었어요. 큰따옴표로 감싼 키는 `replace`가 없어도 Next가 줄바꿈으로 바꿔서 이 오류가 나지 않아요. 26쪽
- 출력은 Node.js v26.14.0, npm 10.9.9, Next.js 16.5.1, React 19.3.1, `firebase-admin` ^14.7.0, `firebase` ^13.5.1, `firebase-tools` 16.0.0, `server-only` ^0.0.1, Java 25(에뮬레이터)에서 받았어요.
- 다른 작업과 겹치지 않게 포트를 옮겨서 찍었어요. dev 3118, Firestore 8180, websocket 9160, Auth 9199, UI 4100, hub 4410, logging 4510이에요. `collect.py`가 출력 글자의 포트를 수업 기준인 3000, 8080, 9099, 4000으로 바꿔 적었어요. 상태 코드와 경로는 같아요. 에뮬레이터 로그의 `::1` 경고 줄은 이 환경에서만 나온 것이라 슬라이드에 넣지 않았고, 이 줄들의 hub, logging 포트 숫자는 바꾸지 않았어요.
- 에뮬레이터 프로젝트는 `demo-next-cafe`예요. 서비스 계정 키는 연습용으로 만든 RSA 키예요. 슬라이드에는 `-----BEGIN PRIVATE KEY-----\nMIIE…`까지만 남기고 가렸어요(`collect.py`).
- Admin SDK 코드를 돌릴 때는 꼭 `FIRESTORE_EMULATOR_HOST`가 있는지 확인해요. 없으면 `demo-` 프로젝트라도 클라우드 주소로 나가려고 해요.
- 화면 캡처에서는 Next 개발 표시기를 숨겼어요. 26쪽만 오류 화면을 보여 주려고 그대로 뒀어요.
- 30쪽의 빌드 실패는 `.env.local`에서 `FIREBASE_`와 `FIRESTORE_`로 시작하는 줄을 모두 지우고, 성공은 에뮬레이터를 켠 채로 `npm run build`를 돌려 받았어요. 빌드 중에도 Firestore를 읽어서 에뮬레이터가 켜져 있어야 해요.
- `git diff --stat f117 f118`은 강의를 만든 next-cafe 저장소의 태그로 받은 출력이라 20쪽에만 남겼어요. 실습 칸에는 README를 처음부터 따라 한 폴더에서 받은 `git status --short`를 넣었어요. `make-demo-key.mjs`는 `f118` 태그에 없어요.
- `race.mjs`는 끝날 때 5번과 6번을 지워요. 지우는 줄은 화면을 찍은 뒤에 더했고 출력은 같아요. 어느 메뉴가 5번이 되는지는 돌릴 때마다 달라요.
- 콘솔 메뉴 이름(설정 > 서비스 계정, 새 비공개 키 생성, 키 생성)은 [Admin SDK 문서](https://firebase.google.com/docs/admin/setup)의 한국어판과 영어판을 2026-12-22에 보고 맞췄어요.
- 클라우드 프로젝트에서 받은 출력은 없어요. Vercel 배포, 클라우드 오류 문구, 실제 콘솔 화면은 확인하지 않았어요. 키 파일의 칸 이름은 `project_id`가 오류 메시지에 나온 것만 직접 확인했고, 나머지 칸은 Admin SDK 문서와 `cert`가 받는 이름을 따랐어요.
- `f118`에서 알아 둘 점: `deleteMenu`는 문서가 있는지 보지 않아서 없는 번호도 조용히 성공해요(17쪽에서 일부러 보여 줘요). `data/menus.json`은 seed에 쓰려고 그대로 남아 있어요.
- 콘솔 화면 두 장은 실제 Google 계정이 있어야 찍을 수 있어서 점선 자리만 두었어요. 찍으면 같은 이름으로 `tools/out/shots/`에 넣고 `gen.py`를 다시 실행해요. 목록은 `tools/out/pending_shots.json`에도 있어요.
  - `console_service_account.png` (7쪽): Firebase 콘솔 › 프로젝트 설정 › 서비스 계정 › 새 비공개 키 생성 버튼과 확인 창의 키 생성 버튼
  - `vercel_env_firebase.png` (29쪽): Vercel › 프로젝트 › Settings › Environment Variables에 `FIREBASE_PROJECT_ID`, `FIREBASE_CLIENT_EMAIL`, `FIREBASE_PRIVATE_KEY`를 더한 모습. 값은 가려요

## 다시 만들기

이 챕터 폴더에서 쳐요.

```bash
export PATH=/usr/lib/jvm/java-25-openjdk-amd64/bin:/tmp/n26/node_modules/node/bin:$PATH JAVA_HOME=/usr/lib/jvm/java-25-openjdk-amd64
export NODE_PATH=/home/claude/ax-engineer-roadmap/training/site/node_modules PLAYWRIGHT_BROWSERS_PATH=/home/claude/pw-browsers
PROJ=/home/claude/w/r118 CAP=/home/claude/w/r118/captures bash tools/capture.sh
python3 tools/collect.py /home/claude/w/r118/captures /home/claude/w/r118
python3 tools/gen.py slides
node ../tools/build_player.js slides firebase-firestore-slides.html
node ../tools/export.js slides firebase-firestore-slides.pdf
node ../tools/check.js slides /home/claude/review/118/raw
node ../tools/boxcheck.js slides
node ../tools/playshots.js firebase-firestore-slides.html /home/claude/review/118/played
```

`capture.sh`를 돌리기 전에 Next.js 19강의 공지 서버(127.0.0.1:8000)가 켜져 있어야 해요. 에뮬레이터와 dev 서버는 `capture.sh`가 켜고 끝나면 꺼요. 원본 출력은 `/home/claude/w/r118/captures/`에 있어요.
