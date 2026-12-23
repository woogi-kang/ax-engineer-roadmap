# Firebase 1강 강사용

[강의로 돌아가기](../README.md)

## 출처

| 내용 | 출처 | 읽은 날 |
| --- | --- | --- |
| Spark와 Blaze의 한도, Blaze에서만 쓰는 제품, $300 크레딧 | [firebase.google.com/pricing](https://firebase.google.com/pricing) | 2026-12-22 |
| Storage가 Blaze 요금제인 까닭, 402·403 오류, `PROJECT_ID.firebasestorage.app` | FAQs about changes to Cloud Storage for Firebase announced in September 2024 | 2026-12-17 |
| API 키는 코드에 넣어도 돼요, 데이터는 보안 규칙이 지켜요 | Learn about using and managing API keys (2026-12-14 갱신본) | 2026-12-16 |
| 에뮬레이터 기본 포트, Node.js와 JDK 요구 사항(JDK 25 이상) | [Install, configure and integrate Local Emulator Suite](https://firebase.google.com/docs/emulator-suite/install_and_configure) (2026-12-18 갱신본) | 2026-12-22 |
| macOS의 JDK 25 패키지 `temurin@25`(25.0.5.1) | [Homebrew Formulae](https://formulae.brew.sh/cask/temurin@25), homebrew-cask 저장소의 `temurin@25.rb` | 2026-12-23 |
| Windows의 JDK 25 패키지 `EclipseAdoptium.Temurin.25.JDK`(25.0.5.102) | [microsoft/winget-pkgs](https://github.com/microsoft/winget-pkgs/tree/master/manifests/e/EclipseAdoptium/Temurin/25/JDK) | 2026-12-23 |
| 콘솔에서 프로젝트 만들기, 웹 앱 등록(Web 아이콘, Register app) | [Add Firebase to your JavaScript project](https://firebase.google.com/docs/web/setup) (2026-12-18 갱신본) | 2026-12-23 |
| 등록한 앱의 config 다시 보기(Your apps, Config), 프로젝트 ID를 보는 자리(Settings > General) | [Download Firebase config file or object](https://support.google.com/firebase/answer/7015592), [Understand Firebase projects](https://firebase.google.com/docs/projects/learn-more) | 2026-12-23 |
| 콘솔 메뉴 Databases & Storage > Firestore > Create database, 규칙 모드, Create | [Get started with Cloud Firestore](https://firebase.google.com/docs/firestore/quickstart) (2026-12-18 갱신본) | 2026-12-23 |
| 에디션 고르기(Standard edition), 서울 `asia-northeast3`, 위치는 만든 뒤 못 바꿔요 | [Manage databases](https://firebase.google.com/docs/firestore/manage-databases), [Locations](https://firebase.google.com/docs/firestore/locations) (2026-12-18 갱신본) | 2026-12-23 |
| Databases & Storage의 한국어 이름 "데이터베이스 및 스토리지" | [Cloud Firestore 청구 이해](https://firebase.google.com/docs/firestore/pricing?hl=ko) (한국어판, 2026-12-08 갱신본) | 2026-12-23 |
| 정해 둔 필드만 받는 `keys().hasOnly([...])` | [Control access to specific fields](https://firebase.google.com/docs/firestore/security/rules-fields) | 2026-12-22 |
| 테스트 모드와 프로덕션 모드 설명 | Get started with Cloud Firestore | 2026-12-16 |
| 문서와 컬렉션, 저절로 생기는 컬렉션 | Cloud Firestore Data model | 2026-12-16 |
| `allow read, write: if true;`를 쓰지 말 것, 콘솔의 기본 규칙 | Avoid insecure rules | 2026-12-16 |

## 파일 구조

```
start/             이 강의를 시작할 때의 next-cafe 파일 (Next.js 19강 끝 모양)
slides/
  deck.json        슬라이드 순서와 파트 구분
  *.html           한 장에 한 파일 (1920×1080, 발표자 노트는 <aside>)
tools/
  capture.sh       next-cafe 클론에서 태그를 바꿔 가며 명령, 에뮬레이터, 개발 서버를 실제로 돌리고 출력을 모아요
  shots.js         Playwright로 앱 화면과 Emulator UI를 찍어요
  collect.py       capture.sh의 출력을 정리해 tools/out/res.json과 tools/out/shots/를 만들어요
  variants/        함정 장면에만 쓰는 파일 (e_test_open, e_test_expired, e_twice)
  base.py          편집기, 터미널, 브라우저 창 그림
  gen.py           장 생성 (도우미를 정의하고 slides.py를 실행)
  slides.py        33장의 내용
firebase-intro-slides.html   배포용 HTML
firebase-intro-slides.pdf    슬라이드 PDF (커밋하지 않아요)
```

- 코드는 next-cafe 태그 `f117`의 파일 그대로예요. 1장의 화면과 `git status`는 태그 `f112`예요.
- 출력은 `capture.sh`가 Node.js 26.14.0, Next.js 16.5.1, firebase 13.5.1(로그에는 `Firestore (13.5.0)`로 찍혀요), firebase-tools 16.0.0, OpenJDK 25.0.5.1로 받았어요. Java 21 오류 장면만 OpenJDK 21.0.13.1로 `JAVA_HOME`을 바꿔 받았어요.
- 개발 서버는 다른 작업과 겹치지 않게 3117번 포트에서 켰고, 슬라이드와 README에는 수업 포트 3000으로 바꿔 적었어요. 에뮬레이터는 기본 포트(Firestore 8080, Auth 9099, UI 4000) 그대로예요.
- 에뮬레이터 출력에서 강의 준비 컴퓨터에서만 나온 줄은 뺐어요. 공지 문구를 받아 오지 못했다는 줄(`Unable to fetch the CLI MOTD`), IPv6(`::1`) 포트 경고, 같은 데모 ID로 다른 에뮬레이터가 떠 있다는 경고예요. 슬라이드의 에뮬레이터 표는 글꼴 때문에 테두리 선을 뺐고, README에는 중요한 세 줄만 옮겼어요.
- 경로 `/home/claude/w/r117`은 `~/next-cafe`로 바꿔 적었어요. 문서 ID와 시각은 실행할 때마다 달라요.
- 함정 장면은 `tools/variants`의 파일을 클론 위에 잠깐 덮어 받았어요. 테스트 모드 규칙 두 개는 콘솔의 테스트 모드 규칙과 같은 모양(`request.time < timestamp.date(…)`)으로 쓴 것이고 날짜만 2027-01-16과 2026-12-01로 정했어요. 콘솔이 실제로 넣는 날짜와 주석은 확인하지 못했어요. 다른 주소로 다시 연결하는 장면은 `hello-twice.mjs`로 받았어요. 같은 주소로 다시 연결하면 SDK가 그냥 넘어간다는 것은 firebase 13.5.1의 소스와 실행 결과로 확인했어요.
- 에뮬레이터가 꺼진 장면의 Console에서는 오류 줄만 옮겼고, 강의 준비 컴퓨터의 네트워크 때문에 사진 한 장을 못 받은 `ERR_TUNNEL_CONNECTION_FAILED` 줄은 뺐어요.
- `.env.local`은 throwaway 값이라도 Firebase 줄(`NEXT_PUBLIC_FIREBASE_…`)만 옮겼고, 2강용 서버 키 줄은 넣지 않았어요.
- 11~13쪽은 콘솔 화면 대신 누르는 순서를 글로 적었어요. 나중에 Google 계정으로 화면을 찍는 분은 순서와 이름이 이 세 쪽과 같은지 먼저 확인해요.
- JDK 설치 명령은 패키지 이름만 확인했고, 설치는 돌려 보지 않았어요. `Temurin 25.0.5.1`의 실행 파일로 `java -version`과 에뮬레이터가 켜지는 것은 확인했어요.
- 콘솔의 한국어 글자는 직접 보지 못해서 영문 이름을 앞에 적었어요. 괄호 안의 한국어 이름은 영문판과 순서가 같은 한국어 문서에서만 옮겼고, 그 문서에는 AI가 번역했다는 안내가 붙어 있어요. 한국어 빠른 시작 문서의 "빌드 > Firestore 데이터베이스"는 옛 메뉴라 쓰지 않았어요.
- 실습 8의 두 조건(`hasOnly`, `createdAt == request.time`)은 에뮬레이터에서 돌려 봤어요. 넣기 전에는 필드를 더한 글과 2099년 시각이 저장됐고, 넣은 뒤에는 둘 다 `false for 'create' @ L7`로 막혔어요.
- `demo-`로 시작하는 프로젝트 ID 설명은 문서 대신 CLI가 찍는 `Detected demo project ID` 줄을 따랐어요.

## 다시 만들기

이 챕터 폴더에서 쳐요.

```bash
export PATH=/usr/lib/jvm/java-25-openjdk-amd64/bin:/tmp/n26/node_modules/node/bin:$PATH JAVA_HOME=/usr/lib/jvm/java-25-openjdk-amd64
export PLAYWRIGHT_BROWSERS_PATH=/home/claude/pw-browsers NODE_PATH=/home/claude/ax-engineer-roadmap/training/site/node_modules
bash tools/capture.sh
python3 tools/collect.py /tmp/fb/cap117 /home/claude/w/r117
python3 tools/gen.py slides
node ../tools/build_player.js slides firebase-intro-slides.html
node ../tools/export.js slides firebase-intro-slides.pdf
node ../tools/check.js slides /tmp/review117/raw
node ../tools/boxcheck.js slides
node ../tools/playshots.js firebase-intro-slides.html /tmp/review117/played
```

`capture.sh`를 돌리기 전에 Next.js 19강의 공지 서버(127.0.0.1:8000)가 켜져 있어야 하고, 8080·9099·4000·3117번 포트가 비어 있어야 해요. 다 받은 뒤에는 개발 서버와 에뮬레이터를 꺼요.
