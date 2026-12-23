# Firebase 결함 기록

교안 전체 조사 1단계 기록이에요. 등급과 판정 기준은 [판정 기준](../RUBRIC.md)에 있어요. 줄 번호는 조사를 시작한 커밋(fc011d4a) 기준이에요.

| 교안 | 실행 확인 | 심각 | 큼 | 작음 | 판정 |
| --- | --- | ---: | ---: | ---: | --- |
| Firebase 소개와 요금제 (`training/117-firebase-intro`) | 일부 | 1 | 4 | 6 | 다시 쓰기 |
| Firestore 데이터베이스 (`training/118-firebase-firestore`) | 일부 | 2 | 0 | 5 | 보강 |
| 로그인 (Auth) (`training/119-firebase-auth`) | 일부 | 1 | 3 | 2 | 보강 |
| 실시간 주문 현황 만들기 (`training/120-firebase-realtime`) | 일부 | 0 | 2 | 1 | 보강 |

## Firebase 소개와 요금제

`training/117-firebase-intro` · 판정 `다시 쓰기` · 실행 확인 `일부`

실행 메모: firebase 13.5.1과 firebase-tools 16.0.1을 작업 폴더에 설치해, 규칙 파일이 있을 때와 없을 때의 에뮬레이터 시작과 다시 읽기를 비교했어요(java 자리는 흉내 스크립트). 에뮬레이터 없이 hello 스크립트를 돌려 끝나지 않고 UNAVAILABLE이 되풀이되는 것도 봤어요. 실습 칸 rt2-2는 사이트에서 쳐 봤어요. 요금과 한도, 테스트 모드 설명은 공식 문서와 맞았어요. 못 돌린 것: 문서 쓰기와 읽기, PERMISSION_DENIED, 데이터 내보내기. Firestore 에뮬레이터는 미실행이에요. JDK 25와 에뮬레이터 jar가 이 컴퓨터에 없고 새로 내려받지 않기로 했어요. 콘솔, 구글 로그인, Vercel, 배포는 계정이 필요해 미실행이에요.

공통 문제 표시: R1, R2, R3, R4, R6, R8

### 심각 · 117-1 · `training/117-firebase-intro/README.md:306`

- 원문: `에뮬레이터는 이 파일을 저장하면 저절로 다시 읽어요.`
- 문제: 실습 3에서 firebase.json에 `"rules": "firestore.rules"`를 적고 에뮬레이터를 켜는데, 규칙 파일은 실습 8에서야 만들어요. 순서대로 따라 하면 에뮬레이터가 규칙 파일 없이 켜져서 모든 읽기와 쓰기를 허락하고, 나중에 파일을 만들어도 다시 읽지 않아요. 그래서 101자를 남겨도 `PERMISSION_DENIED`가 나오지 않고, 이 강의의 핵심인 '규칙이 막는 장면'을 볼 수 없어요. 18쪽 노트(slides/p3rules.html:14)도 저절로 다시 읽는다고 말해요.
- 근거(실행): firebase-tools 16.0.1을 작업 폴더에 설치하고 `emulators:start --project demo-next-cafe`를 두 번 켜서 비교했어요. (가) 규칙 파일 없이 켬: `Cloud Firestore rules file … does not exist.`, `The emulator will default to allowing all reads and writes.`가 나오고, 그 뒤 firestore.rules를 만들고 고쳐도 규칙 갱신 요청이 0번이에요. (나) 규칙 파일이 있는 채로 켬: 고치면 `Change detected, updating rules…`, `Rules updated.`가 나오고 갱신 요청이 1번이에요. 소스도 같아요(lib/emulator/controller.js 484~501줄은 파일이 있을 때만 rules를 넘기고, firestoreEmulator.js는 rules가 있을 때만 파일을 지켜봐요). 한계: 이 컴퓨터에 JDK 25와 에뮬레이터 jar가 없어 java 자리는 흉내 내는 스크립트로 바꿨어요. 101자가 실제로 저장되는 화면은 보지 못했어요.
- 고칠 방법: 실습 3에서 firebase.json과 함께 실습 8의 firestore.rules를 먼저 만들어요. 모두 막는 규칙을 먼저 두면 실습 4의 hello-firestore.mjs와 실습 7의 쓰기가 막히니 그 방법은 쓰지 않아요. 지금 순서를 지키려면 실습 8에 '파일을 처음 만들었으면 에뮬레이터를 한 번 껐다 켜요. 앞에서 쓴 한마디는 사라져요. 그다음부터는 저장하면 다시 읽어요'를 넣고, 실습 3 출력에 경고 두 줄을 보여 줘요. 18쪽 노트(slides/p3rules.html:14)도 맞춰요.
- 작업 크기: 소
- 재확인: 심각 그대로. 실습 3에서 켤 때 firestore.rules가 아직 없어서, firebase-tools 16.0.1을 그 순서로 돌리면 '모두 허용' 경고가 뜨고 실습 8에서 파일을 만들고 다시 저장해도 Rules updated.도 규칙 갱신 요청도 0번이었어요. 파일이 있는 채로 켜면 저장 한 번에 갱신 1번이고, 껐다 켜라는 말은 README, 슬라이드, 노트, 문제 해결 표에 없어서 적힌 PERMISSION_DENIED @ L7이 나오지 않아요.

### 큼 · 117-2 · `training/117-firebase-intro/README.md:25`

- 원문: `Supabase를 붙인 폴더가 아니라 Next.js 19강 끝 모양이에요.`
- 문제: 번호 순서대로 온 수강생의 `~/next-cafe`에는 이미 Supabase 1강~4강이 붙어 있어요. 19강 끝 모양으로 돌아가는 방법이 이 강의에도, 앞의 Supabase 강의에도 없어요. 첫 줄에서 시작 상태를 맞출 수 없어요.
- 근거(원문대조): 113 README 25줄은 `~/next-cafe`를 '그대로 써요'라고 하고, 113~116 README에서 폴더 복사, 브랜치, 커밋으로 19강 끝 모양을 남기라는 안내를 찾지 못했어요. 19강 끝 모양을 덮어쓰는 명령은 112 README 392줄에 있지만 접힌 강사용 칸이고 레포의 tools/start가 있어야 해요.
- 고칠 방법: 113강 시작 전에 `next-cafe`를 `next-cafe-supabase`로 복사하거나 브랜치를 나누는 한 단계를 넣고, 117강에서 그 이름으로 돌아가게 해요. 이미 지나온 사람을 위해 19강 끝 모양을 내려받는 링크도 둬요.
- 작업 크기: 중

### 큼 · 117-3 · `training/117-firebase-intro/README.md:26`

- 원문: `JDK 25 이상이 있어야 해요.`
- 문제: 네 강의가 모두 JDK 25 위에서 도는데 설치하는 방법이 없어요. '설치하고 새 터미널을 열어요'라고만 해서, 처음 배우는 사람은 무엇을 어디서 받아야 하는지 몰라 첫 명령에서 멈춰요. 문제 해결 표(350줄)와 23쪽도 설치 명령 없이 끝나요.
- 근거(원문대조): 117~120과 앞 강의 README에서 JDK, temurin, openjdk 설치 안내를 찾았지만 없었어요. firebase-tools 16.0.1의 lib/commandUtils.js는 최소 버전을 25로 두고, 더 낮으면 오류로 끝내요. 이 컴퓨터도 Java 1.8이라 그대로는 켤 수 없었어요.
- 고칠 방법: 다른 강의처럼 macOS와 Windows 설치 명령, 확인 명령, 새 터미널 열기를 한 단계로 넣어요. macOS는 Homebrew에 `temurin@25` cask가 있어요(formulae.brew.sh, 2026-12-22 확인). Windows 명령은 확인하지 못했어요: [TK: winget의 JDK 25 패키지 이름].
- 작업 크기: 소

### 큼 · 117-4 · `training/117-firebase-intro/README.md:268`

- 원문: `` ### 7. 손님 한마디 (`components/Reviews.tsx`, `/about`) ``
- 문제: `Reviews.tsx`는 addDoc 네 줄과 getDocs 세 줄만 보여 줘요. import, state, 폼 화면, `/about`에 붙이는 방법이 없는데 곧바로 '/about에서 한마디를 남겨요'로 넘어가요. 학습 목표 6번(손님 한마디를 쓰고 읽어요)을 따라 할 수 없어요.
- 근거(원문대조): README 268~287줄과 슬라이드 p3rv1.html(32~45줄), p3rv2.html(22~30줄)을 대조했어요. 1~21줄(import와 state)과 46줄 뒤(화면)는 어느 곳에도 없고, app/about/page.tsx를 고치는 코드도 없어요.
- 고칠 방법: `components/Reviews.tsx` 전체와 `/about`에 더할 두 줄을 README에 넣어요. 길이가 걱정되면 지금 있는 에뮬레이터 상자 출력(149~168줄)을 줄여 자리를 만들어요.
- 작업 크기: 중

### 큼 · 117-5 · `training/117-firebase-intro/practice.json:245`

- 원문: `--export-on-exit=./emulat`
- 문제: 29쪽 실습 칸(rt2-2)의 정답이 슬라이드 줄바꿈에서 잘려 있어요. README대로 `./emulator-data`까지 치면 '수업에서 친 명령과 달라요'가 나오고, 잘린 `./emulat`을 쳐야 통과해요. 두 번째 명령도 `--export-on-exit`를 빼야 통과해요. 명령 보기를 누르면 잘린 명령을 배우게 돼요.
- 근거(화면): 사이트(127.0.0.1:4178)를 Chromium으로 열어 칸에 쳐 봤어요. README의 두 명령(321, 323줄)은 거절, 잘린 두 명령은 통과(1/3, 2/3)였어요. ReplayCell.tsx의 same()은 띄어쓰기 수만 무시하고 글자를 그대로 비교해요.
- 고칠 방법: practice.json 245줄을 `--export-on-exit=./emulator-data`로, 256줄 끝에 ` --export-on-exit`를 붙이고 out의 `or-data`, `--export-on-exit` 줄을 지워요. 줄바꿈된 슬라이드에서 옮긴 다른 강의 칸도 같은 방법으로 찾아요.
- 작업 크기: 소

### 작음 · 117-8 · `training/117-firebase-intro/README.md:170`

- 원문: `` `ui-debug.log`, `.firebase/`를 더해 두었어요. ``
- 문제: 만든 사람의 폴더에만 더해져 있어요. 수강생이 직접 더해야 하는데 이미 된 것처럼 읽혀서, `git status`에 로그 파일이 섞여 나와요.
- 근거(원문대조): README 126~170줄에 `.gitignore`를 고치는 단계가 없어요.
- 고칠 방법: '.gitignore에 아래 네 줄을 더해요'로 바꾸고 코드 칸을 넣어요.
- 작업 크기: 소

### 작음 · 117-10 · `training/117-firebase-intro/README.md:298`

- 원문: `allow create: if request.resource.data.text is string`
- 문제: 규칙이 `text`만 봐요. 브라우저에서 필드를 더 붙이거나 `createdAt`에 아무 시각이나 넣어도 막지 못해서, 목록 순서를 속일 수 있어요. 연습 앱이라 당장 막히지는 않지만 '아무 글이나 들어오지 않게 막는 곳'이라는 설명보다 약해요.
- 근거(공식문서): https://firebase.google.com/docs/firestore/security/rules-fields (2026-12-22 확인)는 정해 둔 필드만 받으려면 `keys().hasOnly([...])`를 쓰라고 안내해요. 에뮬레이터를 못 켜서 규칙을 돌려 보지는 못했어요.
- 고칠 방법: `request.resource.data.keys().hasOnly(['text','createdAt'])`와 `createdAt == request.time`을 더하거나, 이 규칙이 보지 않는 것을 한 줄로 밝혀요.
- 작업 크기: 소

### 작음 · 117-11 · `training/117-firebase-intro/README.md:370`

- 원문: `## 강사용`
- 문제: README가 429줄이에요. 400줄 규칙을 넘겨요.
- 근거(원문대조): `wc -l`로 셌어요(429줄).
- 고칠 방법: 에뮬레이터 상자 출력(149~168줄)을 세 줄로 줄이고, 19쪽, 21쪽과 겹치는 Supabase, Spark 비교 표, 출처 표를 덜어 내요. 강사용(370~421줄)은 tools 폴더 문서로 옮기면 50줄이 줄어요.
- 작업 크기: 중

### 작음 · 117-6 · `training/117-firebase-intro/slides/er1.html:9`

- 원문: `Firebase 문서의 설치 안내 페이지에는 아직 JDK 11 이상이라고 적혀 있어요.`
- 문제: 공식 문서가 그사이 바뀌어 이 말이 더는 맞지 않아요. README 401줄(강사용)에도 같은 말이 있어요. 할 일은 달라지지 않아요.
- 근거(공식문서): https://firebase.google.com/docs/emulator-suite/install_and_configure (2026-12-18 갱신, 2026-12-22 확인)는 'Java JDK version 25 or higher'라고 적어요.
- 고칠 방법: '문서와 도구 모두 JDK 25 이상'으로 고쳐요.
- 작업 크기: 소

### 작음 · 117-7 · `training/117-firebase-intro/slides/p3con3.html:4`

- 원문: `빌드 > Firestore Database > 데이터베이스 만들기`
- 문제: 콘솔 메뉴 이름이 바뀌어, 집에서 따라 하는 사람이 '빌드'를 찾다 헤매요.
- 근거(공식문서): https://firebase.google.com/docs/firestore/quickstart (2026-12-22 확인)는 'Databases & Storage > Firestore'로 안내해요. 콘솔의 한국어 이름은 계정이 있어야 해서 확인하지 못했어요.
- 고칠 방법: 콘솔 화면을 찍을 때 실제 메뉴 이름을 보고 고쳐요: [TK: 콘솔의 한국어 메뉴 이름].
- 작업 크기: 소

### 작음 · 117-9 · `training/117-firebase-intro/slides/p3rules.html:14`

- 원문: `진짜 프로젝트에 올리는 일은 2강에서 다뤄요.`
- 문제: 2강의 실습과 목표에는 규칙을 올리는 단계가 없어요. 실제로는 4강 30쪽에서 `npx firebase deploy --only firestore:rules`를 보여 줘요.
- 근거(원문대조): 118 README와 scope에는 규칙 배포가 없고, 120 quiz r2와 30쪽에 있어요. 2강에서는 32쪽 노트가 한 번 언급할 뿐이에요.
- 고칠 방법: '4강에서 다뤄요'로 고쳐요.
- 작업 크기: 소

## Firestore 데이터베이스

`training/118-firebase-firestore` · 판정 `보강` · 실행 확인 `일부`

실행 메모: firebase-admin 14.7.0으로 적힌 키와 직접 만든 키를 비교하고, `--env-file` 없이 돌린 seed의 TypeError, 값이 없을 때 next build가 멈추는 project_id 오류, `server-only` 빌드 오류를 재현했어요. 모두 적힌 문구와 맞았어요. 실습 칸 min5-2와 er5-1은 사이트에서 쳐 봤어요. 못 돌린 것: seed로 실제 옮기기, 트랜잭션 경쟁 출력, 규칙에 막히는 화면, 캐시 로그. Firestore 에뮬레이터는 미실행이에요. JDK 25와 에뮬레이터 jar가 이 컴퓨터에 없고 새로 내려받지 않기로 했어요. 콘솔, 구글 로그인, Vercel, 배포는 계정이 필요해 미실행이에요.

공통 문제 표시: R1, R2, R3, R4, R8

### 심각 · 118-1 · `training/118-firebase-firestore/README.md:163`

- 원문: `FIREBASE_PRIVATE_KEY="-----BEGIN PRIVATE KEY-----`
- 문제: 에뮬레이터 연습용 값이라고 준 비공개 키가 `MIIE…`로 가려져 있고, 연습용 키를 만드는 방법은 없어요. 1강은 콘솔과 계정 없이 할 수 있다고 했는데, 적힌 값을 그대로 넣으면 seed 스크립트가 키를 읽다 실패해요. 메뉴를 못 옮기니 `/menu`와 3강, 4강이 모두 막혀요. 145줄대로 콘솔에서 진짜 키를 받아 넣으면 지나갈 수 있지만, Google 계정과 프로젝트가 있어야 하고 그 줄은 '클라우드 프로젝트에서는'이라고만 해서 에뮬레이터로 하는 사람이 써도 된다는 안내가 없어요. 8쪽(slides/min3.html) 노트는 가짜 키여도 된다고만 하고 만드는 법은 말하지 않아요. 342줄 문제 해결은 이 오류의 원인을 큰따옴표와 `replace`로만 설명해서, 가려진 값을 붙여 넣은 사람은 답을 찾지 못해요.
- 근거(실행): firebase-admin 14.7.0에서 적힌 값을 그대로 `cert()`에 넣으면 `FirebaseAppError: Failed to parse private key.`(app/invalid-credential)가 나와요. 같은 자리에 직접 만든 RSA 키를 넣으면 지나가요. 28줄과 396줄은 '연습용으로 만든 가짜 키'라고만 하고, 레포에서 만드는 명령을 찾지 못했어요.
- 고칠 방법: Node 내장 `crypto.generateKeyPairSync('rsa', …)`로 연습용 키를 만들어 `.env.local`에 넣는 짧은 스크립트를 단계로 넣어요. 진짜 서비스에는 쓸 수 없는 키라는 말도 붙여요.
- 작업 크기: 중
- 재확인: 심각 그대로. README의 네 줄을 그대로 넣고 seed를 돌리면 firebase-admin 14.7.0이 `Failed to parse private key.`로 멈추고, 같은 자리에 직접 만든 RSA 키를 넣으면 cert()가 지나가요. 연습용 키를 만드는 법이 README, 슬라이드, 노트, 실습 칸, 119·120강에 없어서 계정 없이 하는 길이 여기서 끊겨요.

### 심각 · R8-118 · `training/118-firebase-firestore/README.md:202`

- 원문: `npx firebase emulators:start --project demo-next-cafe # 1강과 같아요 (터미널 1)`
- 문제: 202행은 `(터미널 1)` 괄호 때문에 zsh가 명령을 시작하지 않아 에뮬레이터가 안 켜져요. 203행은 설명이 스크립트 인자로 넘어가지만 그대로 실행돼요. Windows Git Bash(bash)에서는 주석으로 처리돼요. 이 교안에는 `#` 뒤를 빼고 치라는 안내가 없어요.
- 근거(실행): 맥 zsh 5.9를 대화형으로 켜서 README 줄을 그대로 넣음, 같은 줄을 bash 3.2 대화형에도 넣어 비교(2026-12-22). 202행 zsh: unknown file attribute: ^- (npx 자리에 넣은 가짜 스크립트가 불리지 않음), 203행은 인자 ['#','터미널','2']를 받고 끝까지 실행됨
- 고칠 방법: 설명을 코드 칸 밖의 글이나 표로 빼고, 명령 칸에는 칠 글자만 남겨요. 칸 안의 윗줄로 옮기면 그 줄도 zsh에서 `command not found: #`가 나요. check-markdown에 bash 칸의 `# 설명`을 막는 검사를 더하면 다시 생기지 않아요.
- 작업 크기: 소
- 재확인: 심각 그대로. 202행은 `(터미널 1)` 괄호 때문에 npx가 불리지도 않아 에뮬레이터가 안 켜지고, 다음 줄 스크립트가 붙을 곳이 없어요. 203행은 설명이 붙어도 그대로 실행돼요.

### 작음 · 118-3 · `training/118-firebase-firestore/README.md:218`

- 원문: `// data/menus.ts (일부)`
- 문제: 바뀐 함수는 다 있지만, 지울 줄(readMenus, FILE, fs import)과 새로 쓸 import 두 줄이 코드로 나오지 않아요. 노트에만 'fs 대신 server-only와 adminDb를 가져와요'라고 있어요.
- 근거(원문대조): README 217~259줄과 slides/min7.html을 대조했어요. import 줄은 두 곳 모두 없어요.
- 고칠 방법: 코드 맨 위에 새 import 줄을 넣고, 지울 함수 이름을 한 줄로 적어요.
- 작업 크기: 소

### 작음 · 118-4 · `training/118-firebase-firestore/README.md:309`

- 원문: `` `tools/race.mjs`는 바닐라라떼와 콜드브루를 ``
- 문제: 사이트에서 배우는 사람은 `race.mjs`와 `try-delete.mjs`를 받을 길이 없어요. 바로 아래 명령은 `tools/`를 뺀 `race.mjs`라 경로도 달라요. 334줄의 `git diff --stat f117 f118`은 수강생 폴더에 없는 태그라 실패해요. 119 README 456줄도 같아요.
- 근거(실행): 빈 저장소에서 `git diff --stat f117 f118`을 치면 `fatal: ambiguous argument 'f117': unknown revision`이 나와요. 사이트의 강의 화면에는 tools 파일로 가는 링크가 없어요.
- 고칠 방법: 두 스크립트를 내려받는 링크나 접힌 코드로 넣고, 태그 비교 줄은 명령어 요약과 실습 칸(p3diff-1)에서 빼거나 '만든 쪽 저장소의 출력'이라고 밝혀요.
- 작업 크기: 소

### 작음 · 118-2 · `training/118-firebase-firestore/README.md:331`

- 원문: `규칙을 고친 뒤에도 다시 켜요`
- 문제: 같은 강의가 규칙 다시 읽기를 다르게 말해요. 305줄, 347줄과 32쪽은 저장하면 저절로 읽는다고 하고, 331줄과 규칙 장의 노트(slides/p3rules.html:13)는 다시 켜야 한다고 해요. 다시 켜면 방금 옮긴 메뉴 네 개가 사라져요.
- 근거(실행): 117-1과 같은 실행에서, 규칙 파일이 있는 채로 켠 에뮬레이터는 저장만으로 `Rules updated.`를 냈어요. 끄면 데이터가 사라진다는 말은 117 README 318줄에 있어요.
- 고칠 방법: 331줄과 노트를 '저장하면 저절로 읽어요. Rules updated.가 안 보일 때만 다시 켜고 seed를 다시 돌려요'로 맞춰요.
- 작업 크기: 소

### 작음 · 118-6 · `training/118-firebase-firestore/README.md:365`

- 원문: `## 강사용`
- 문제: README가 431줄이에요. 400줄 규칙을 넘겨요.
- 근거(원문대조): `wc -l`로 셌어요(431줄).
- 고칠 방법: npm 설치 출력(124~139줄)을 두세 줄로 줄이고, 덱과 겹치는 핵심 개념 설명과 자료 표를 덜어 내요. 강사용(365~423줄)을 tools 문서로 옮기면 약 60줄이 줄어요.
- 작업 크기: 중

### 작음 · 118-5 · `training/118-firebase-firestore/practice.json:59`

- 원문: `node --env-file=.env.local`
- 문제: 10쪽 실습 칸(min5-2)의 정답에 슬라이드용 줄바꿈 `\`가 들어 있어요. README 203줄처럼 한 줄로 치면 거절돼요. 같은 명령을 쓰는 27쪽 칸(er5-1)은 한 줄로 통과해요.
- 근거(화면): 사이트에서 `node --env-file=.env.local scripts/seed-menus.mjs`를 쳤더니 min5-2는 '수업에서 친 명령과 달라요'(0/1), er5-1은 통과(1/1)였어요.
- 고칠 방법: min5-2의 cmd를 한 줄로 바꿔요.
- 작업 크기: 소

## 로그인 (Auth)

`training/119-firebase-auth` · 판정 `보강` · 실행 확인 `일부`

실행 메모: Auth 에뮬레이터(`--only auth`, Java 없이 동작)를 실제로 켜고, 교안 코드에 빠진 부분을 채운 next dev를 Chromium으로 눌러 봤어요. 가입, 세션 쿠키, 재시작 뒤 실패, 쿠키 기간 4분과 15일 거절, revoke 뒤 거절을 확인했고 `tsc --noEmit`은 exit 0이에요. 실습 칸은 사이트에서 쳐 봤어요. 못 돌린 것: 주문 저장, orders 규칙, a와 b의 내 주문 비교. Safari의 secure 쿠키도 확인하지 못했어요. Firestore 에뮬레이터는 미실행이에요. JDK 25와 에뮬레이터 jar가 이 컴퓨터에 없고 새로 내려받지 않기로 했어요. 콘솔, 구글 로그인, Vercel, 배포는 계정이 필요해 미실행이에요.

공통 문제 표시: R1, R2, R3, R4, R6, R8

### 심각 · 119-1 · `training/119-firebase-auth/README.md:402`

- 원문: `규칙을 고쳤으면 에뮬레이터를 껐다 켜요.`
- 문제: a로 가입하고(실습 6) 주문까지 한(실습 8) 뒤에 에뮬레이터를 끄라고 해요. 에뮬레이터는 끄면 계정, 메뉴, 주문이 모두 사라져서, 바로 다음 단계인 'a로 아메리카노 2잔을 주문하고'가 실패해요. 브라우저에는 옛 쿠키가 남아 있어서 왜 안 되는지도 알기 어려워요. 규칙은 저장만 하면 다시 읽으니 끌 필요도 없어요. 452줄과 471줄('에뮬레이터가 켤 때 읽은 규칙을 써요')도 같은 잘못이에요. 다시 가입하고 메뉴를 다시 넣으면 이어 갈 수 있지만, 이 단계에는 그 말이 없어요.
- 근거(실행): Auth 에뮬레이터(firebase-tools 16.0.1)와 next dev, Chromium으로 따라 했어요. 가입하면 /my-orders로 가고, 에뮬레이터를 껐다 켠 뒤에는 주문 POST가 401 `로그인이 필요해요`, 로그인이 `Firebase: Error (auth/user-not-found).`로 실패했어요. 규칙을 저절로 다시 읽는 것은 117-1의 실행에서 확인했고, 117 README 306줄, 118 README 305줄, 120 README 165줄과도 어긋나요. Firestore 에뮬레이터는 못 돌려서 메뉴와 주문이 사라지는 것은 117 README 318줄의 설명을 따랐어요.
- 고칠 방법: 402줄을 '저장하면 터미널에 Rules updated.가 떠요. 안 뜰 때만 껐다 켜요'로 고치고 452, 471줄도 맞춰요. 껐다면 계정, 메뉴, 주문이 모두 사라지니 seed와 가입부터 다시 하라고 26줄과 471줄에 적어요. 426줄도 같이 고쳐요. 끄지 않으면 실습 8의 a 주문이 1번으로 남아 있어서, 여기서 a로 또 주문하면 a는 1번과 2번, b는 3번이 돼요. '실습 8에서 a로 넣은 1번 주문을 확인하고 로그아웃한 뒤 b로 가입해 모카 1잔을 주문해요'로 바꾸면 적힌 결과와 맞아요.
- 작업 크기: 소
- 재확인: 심각 그대로. Auth 에뮬레이터에서 a로 가입하고 119줄 명령으로 껐다 켜니 옛 쿠키의 verifySessionCookie와 a의 로그인이 모두 auth/user-not-found였고, getUser()가 null이라 바로 다음 지시인 'a로 주문'이 막혀요. 규칙 파일이 있는 채로 켠 에뮬레이터는 저장만 해도 Rules updated.가 떠서 끌 필요가 없고, 26줄은 메뉴만 다시 넣으라고 해서 계정이 사라진 것을 알 수 없어요(466줄대로 다시 가입하면 이어 갈 수는 있어요).

### 큼 · 119-3 · `training/119-firebase-auth/README.md:177`

- 원문: `` `components/LoginForm.tsx`는 클라이언트 컴포넌트예요. ``
- 문제: 로그인 화면을 만들 재료가 다 나오지 않아요. `app/login/page.tsx`와 `app/my-orders/page.tsx`는 코드가 아예 없고, `LoginForm.tsx`의 import, state, 입력 칸, `MESSAGES` 표와 `data/orders.ts`의 나머지 함수, 위쪽 메뉴에 `AuthNav`를 넣는 줄도 없어요. 처음 배우는 사람은 실습 6의 `/login`을 열 수 없어요.
- 근거(원문대조): README 실습 4~9와 슬라이드의 줄 번호를 대조했어요. LoginForm은 13~41줄 일부와 70~89줄만, MyOrders는 19~35줄만, orders.ts는 50~64줄 둘레만 보여요. 저는 빠진 파일을 직접 채운 뒤에야 `tsc --noEmit`이 통과했어요(exit 0).
- 고칠 방법: 새 파일(login/page.tsx, LoginForm.tsx, my-orders/page.tsx, MyOrders.tsx)은 접힌 칸에 전체 코드로 두고, 고치는 파일은 바뀐 줄과 자리를 함께 보여 줘요. 끝 모양을 내려받는 링크도 있으면 좋아요.
- 작업 크기: 중

### 큼 · 119-2 · `training/119-firebase-auth/README.md:531`

- 원문: `` `GET /api/orders`는 로그인 확인 없이 모든 주문(`userId`, `customer` 이메일 포함)을 돌려줘요. ``
- 문제: 이 강의에서 주문에 손님 이메일과 uid를 넣기 시작하는데, `GET /api/orders`는 로그인 없이 누구에게나 전부 돌려줘요. 20쪽은 '서로의 주문을 못 봐요'로 끝나고 28쪽은 배포까지 이야기해서, 수강생은 다 막혔다고 믿어요. 이 사실은 접힌 강사용에만 있어요. 구멍은 4강에서 막지만 3강에서 멈추거나 배포하면 이메일이 드러나요. 앞 강의부터 열려 있던 길이고 `/admin`은 범위에서 일부러 뺐으므로 큼으로 봤어요.
- 근거(원문대조): 119 README 531줄과 120 README 179~189줄을 대조했어요. 120은 3강 상태에서 로그인 없이 친 curl의 실제 출력(200과 `a@example.com`)을 실었어요. 119의 본문, 슬라이드, 노트에는 GET 이야기가 없어요.
- 고칠 방법: 실습 10에 로그인 없이 GET을 부르는 한 줄을 넣어 직접 보게 하고, '4강에서 막아요. 그 전에는 배포하지 않아요'라고 적어요. GET에도 getUser 확인을 바로 넣는 방법도 있어요.
- 작업 크기: 소

### 큼 · 119-4 · `training/119-firebase-auth/practice.json:13`

- 원문: `npx firebase emulators:start`
- 문제: 실습 칸 4개 가운데 3개가 README의 진짜 명령을 받지 않아요. 6쪽 칸은 `--project demo-next-cafe`를 붙이면 틀렸다고 하고, 25쪽과 29쪽 칸은 `curl … -H 'Cookie: __session=abc'`처럼 줄인 글자를 `…`까지 그대로 쳐야 통과해요. 6쪽 명령을 실제로 치면 `demo-next-cafe`가 아닌 다른 프로젝트 이름으로 켜져요. 앱의 이름과 달라져 계정이 어긋날 수 있는데, 그 결과까지는 돌려 보지 않았어요. 슬라이드 min1.html:8도 옵션이 빠져 있어요.
- 근거(화면): 사이트에서 쳐 봤어요. `npx firebase emulators:start --project demo-next-cafe`는 거절, `npx firebase emulators:start`는 통과였고, README 431줄의 curl 명령도 25쪽 칸에서 거절됐어요. 실제 firebase-tools 16.0.1을 `--project` 없이 켜면 `demo-no-project`로 시작해요. 줄인 명령은 practice.json 44, 51, 58, 73, 86줄이에요.
- 고칠 방법: min1-2와 6쪽에 `--project demo-next-cafe`를 붙여요. er3-1과 rt2-1은 실제로 칠 수 있는 전체 명령으로 바꾸고, 줄임표가 필요하면 치는 칸 대신 출력만 보여 줘요.
- 작업 크기: 중

### 작음 · 119-6 · `training/119-firebase-auth/README.md:489`

- 원문: `## 강사용`
- 문제: README가 562줄이에요. 네 강의 가운데 가장 길고 400줄 규칙을 크게 넘겨요.
- 근거(원문대조): `wc -l`로 셌어요(562줄).
- 고칠 방법: 강사용(489~554줄)을 tools 문서로 옮기고, 자료 표, 덱과 겹치는 핵심 개념 표 둘, 따라 치지 않는 실습 10의 출력을 덜어 내요. 이렇게 해도 400줄 안팎이라, 119-3의 전체 코드는 접힌 칸이나 내려받는 파일로 넣어야 해요.
- 작업 크기: 중

### 작음 · 119-5 · `training/119-firebase-auth/slides/min4.html:15`

- 원문: `manage-cookies의 예제와 같아요.`
- 문제: 쿠키 옵션이 공식 예제와 같다고 하지만, 강의 코드에는 예제에 없는 `sameSite`와 `path`가 있어요. 예제에 있는 CSRF 확인과 5분 안에 로그인했는지 보는 확인은 뺐는데 그 말이 없어요.
- 근거(공식문서): https://firebase.google.com/docs/auth/admin/manage-cookies (2026-12-22 확인)의 쿠키 옵션은 maxAge, httpOnly, secure 셋이고, 같은 문서가 CSRF 토큰과 auth_time 5분 확인을 보여 줘요.
- 고칠 방법: '예제에 sameSite와 path를 더했어요'로 고치고, 뺀 확인 두 가지를 한 줄로 밝혀요.
- 작업 크기: 소

## 실시간 주문 현황 만들기

`training/120-firebase-realtime` · 판정 `보강` · 실행 확인 `일부`

실행 메모: Auth 에뮬레이터와 next dev, Chromium으로 관리자 표시 흐름을 따라 했어요. `/admin/orders`는 403, make-admin 뒤에도 403, 다시 로그인하면 200으로 적힌 대로였어요. 끝 상태 코드의 `tsc --noEmit`은 exit 0이에요(빠진 부분은 직접 채웠어요). 리스너 요금과 커스텀 클레임 설명은 공식 문서와 맞았어요. 못 돌린 것: onSnapshot 알림과 시간, 정리 함수 1번과 12번, token.admin 규칙, 로그인 없이 보내는 PATCH와 GET(/admin 화면이 Firestore를 기다리다 멈췄어요). Firestore 에뮬레이터는 미실행이에요. JDK 25와 에뮬레이터 jar가 이 컴퓨터에 없고 새로 내려받지 않기로 했어요. 콘솔, 구글 로그인, Vercel, 배포는 계정이 필요해 미실행이에요.

공통 문제 표시: R1, R2, R3, R4, R6

### 큼 · 120-1 · `training/120-firebase-realtime/README.md:135`

- 원문: `` `tools/practice/listen-menu.mjs`와 `change-price.mjs`를 ``
- 문제: 실습의 첫 단계가 '이 폴더의 파일을 복사해요'인데, 사이트에서 배우는 사람에게는 그 폴더가 없고 링크도 없어요. `change-price.mjs`의 코드는 어디에도 나오지 않아 첫 예제에서 멈춰요. 뒤 단계도 비슷해요. `make-admin.mjs`(14쪽)는 14~18줄만, `proxy.ts`(17쪽)는 import 없이 5~21줄만 보이고, `/admin/orders/page.tsx`에서 지울 코드와 `getUser()`에 `admin`을 더한 코드는 글로만 설명해요.
- 근거(원문대조): 사이트의 120강 화면에서 레포로 가는 링크는 맨 위 주소와 LICENSE뿐이에요. README 실습 1, 3, 5, 6, 10번과 슬라이드 claim, proxy, api, images, mini1의 줄 번호를 대조했어요. 저는 빠진 부분을 직접 채운 뒤 `tsc --noEmit`이 통과했어요(exit 0).
- 고칠 방법: 두 스크립트를 README에 넣거나 내려받는 링크를 달아요. make-admin.mjs, proxy.ts, lib/auth.ts는 전체 코드를 접힌 칸에 두고, 지울 코드는 앞뒤 비교로 보여 줘요.
- 작업 크기: 중

### 큼 · 120-2 · `training/120-firebase-realtime/slides/live.html:3`

- 원문: `관리자가 누르면 두 화면이 새로 고치지 않고 바뀌어요`
- 문제: 이 강의의 핵심은 문서가 바뀌는 순간 두 화면이 같이 바뀌는 일이에요. 그런데 7쪽의 시간 줄, 11쪽과 12쪽의 앞뒤 화면은 모두 멈춘 그림이고 실습 칸은 명령을 따라 치는 재생형이에요. 옛 쿠키가 관리자 표시를 못 받는 과정(15~16쪽)도 멈춘 그림과 글이에요. '직접 해 보기'에는 25쪽의 정리 함수가 있을 때와 없을 때를 비교하는 두 칸이 있지만, 결과 숫자를 견줄 뿐 문서가 바뀌어 화면으로 가는 과정은 보여 주지 않아요. 에뮬레이터를 못 켠 수강생은 이 강의의 핵심 변화를 보지 못해요.
- 근거(화면): 고른 화면 9장(1, 3, 6, 10, 21, 23, 25, 28, 31쪽)을 열고 나머지는 슬라이드 HTML과 practice.json, training/site/content/experiments.json의 120강 칸을 읽었어요. 문서 변경이 두 화면에 닿는 과정을 단계로 넘기는 장면은 없었어요.
- 고칠 방법: 주문 문서, 관리자 화면, 손님 화면 셋을 놓고 '완료로 바꾸기'를 한 단계씩 넘기는 장면을 만들어요. 5초마다 받기와 지켜보기를 바꿔 보고, 정리 함수를 켜고 끄며 구독 수를 예상하게 해요. 브라우저 안의 흉내라고 밝히면 에뮬레이터가 없어도 돼요.
- 작업 크기: 대

### 작음 · 120-3 · `training/120-firebase-realtime/README.md:183`

- 원문: `curl -s localhost:3000/api/orders | jq -c`
- 문제: `jq`는 앞에서 배운 적도 설치한 적도 없어요. 없는 컴퓨터에서는 `command not found: jq`로 끝나 로그인 없이 주문이 다 보이는 장면을 놓쳐요. 19쪽 실습 칸도 이 명령이에요.
- 근거(원문대조): 1~119강 README와 scope에서 `jq`를 찾았지만 없었어요.
- 고칠 방법: `| jq …`를 빼고 받은 JSON을 그대로 보여 주거나, jq가 무엇인지와 설치 명령을 한 줄 넣어요.
- 작업 크기: 소
