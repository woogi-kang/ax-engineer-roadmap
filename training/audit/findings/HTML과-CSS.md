# HTML과 CSS 결함 기록

교안 전체 조사 1단계 기록이에요. 등급과 판정 기준은 [판정 기준](../RUBRIC.md)에 있어요. 줄 번호는 조사를 시작한 커밋(fc011d4a) 기준이에요.

| 교안 | 실행 확인 | 심각 | 큼 | 작음 | 판정 |
| --- | --- | ---: | ---: | ---: | --- |
| HTML 문서 구조 (`training/54-html-basics`) | 일부 | 0 | 2 | 12 | 보강 |
| 텍스트 태그 (`training/55-html-text`) | 일부 | 0 | 1 | 4 | 보강 |
| 링크와 이미지 (`training/56-html-links-images`) | 일부 | 0 | 2 | 4 | 보강 |
| 목록과 표 (`training/57-html-lists-tables`) | 일부 | 1 | 2 | 4 | 보강 |
| 입력 폼 (`training/58-html-forms`) | 일부 | 0 | 3 | 6 | 보강 |
| 시맨틱 태그로 페이지 구성하기 (`training/59-html-semantic`) | 일부 | 1 | 1 | 7 | 보강 |
| CSS 기초: 글꼴과 색상 (`training/60-css-basics`) | 일부 | 1 | 2 | 7 | 보강 |
| 박스 모델: 여백과 테두리 (`training/61-css-box-model`) | 일부 | 0 | 1 | 6 | 보강 |
| flex로 가로 배치하기 (`training/62-css-flex`) | 일부 | 0 | 2 | 4 | 보강 |
| grid로 칸 나누기 (`training/63-css-grid`) | 일부 | 0 | 3 | 5 | 보강 |
| 반응형 화면 만들기 (`training/64-css-responsive`) | 일부 | 1 | 3 | 6 | 보강 |
| CSS 정리와 마무리 (`training/65-css-finish`) | 일부 | 1 | 3 | 8 | 보강 |

## HTML 문서 구조

`training/54-html-basics` · 판정 `보강` · 실행 확인 `일부`

실행 메모: HTML 파일, 소스와 구조 차이, charset 유무, Prettier 3.10.3 정리 결과, 실습 칸 7개 중 바꿔 보라는 칸을 Chromium으로 확인했어요. VS Code 안의 확장 설치, Emmet, F5와 launch.json, Select debugger 목록은 VS Code 화면이 필요해서 실행하지 않았어요. 확장 ID와 Live Preview 기본 포트 3000은 마켓플레이스와 소스로 확인했어요.

공통 문제 표시: R1, R2, R3, R4, R6

### 큼 · rs54-2 · `training/54-html-basics/README.md:184`

- 원문: `저장해도 들여쓰기가 그대로예요`
- 문제: 30쪽처럼 `</h1>`을 빠뜨리고 저장하면 Prettier가 문법 오류로 멈춰서 파일이 하나도 정리되지 않아요. 처음 배우는 사람이 이 강의에서 가장 자주 낼 실수예요. 그런데 README와 34쪽, 37쪽은 정리가 안 되는 원인으로 Format On Save와 기본 포매터 설정만 알려 줘요. 두 설정이 모두 맞으니 수강생은 여기서 막혀요. 30쪽 노트는 '오류 메시지가 없어요. Prettier도 닫는 태그를 대신 넣어 주지는 않아요'까지만 말하고, 정리가 멈춘다는 것과 Prettier 메시지에 고장 난 자리가 나온다는 것은 말하지 않아요. 2강 README 186~187줄에 가서야 나와요.
- 근거(실행): tools/pages/unclosed.html을 Prettier 3.10.1로 돌리니 `SyntaxError: Unexpected closing tag "body". ... (11:3)`과 종료 코드 2가 나왔어요. 설치된 확장 esbenp.prettier-vscode 12.4.0에 든 3.7.4도 같아요. 이 확장의 dist/extension.js는 오류가 나면 `Error formatting document.`를 기록하고 상태 표시줄을 alert로 바꾼 뒤 원래 글을 그대로 돌려줘요. 같은 덱의 34쪽, 37쪽과 README 183~184줄에는 이 원인이 없어요.
- 고칠 방법: 30쪽에 '저장해도 줄이 정리되지 않으면 닫는 태그부터 봐요' 장면을 더하고, 오른쪽 아래 Prettier를 눌러 `Unexpected closing tag "body"`를 읽는 법을 보여 줘요. README 184줄, 34쪽, 37쪽의 원인에 '닫는 태그가 빠졌어요'를 첫 번째로 넣어요.
- 작업 크기: 중
- 재확인에서 새로 찾은 결함이에요.

### 큼 · rs54-1 · `training/54-html-basics/slides/source.html:6`

- 원문: `서버가 보낸 파일 글자 그대로예요`
- 문제: 25쪽과 README 실습 5-4는 Ctrl+U로 소스를 열면 내 파일이 글자 그대로 보인다고 해요. 수업 도구인 Live Preview는 HTML을 보낼 때 head 바로 뒤에 자기 스크립트 한 줄을 끼워 넣어요. 그래서 수강생이 실습대로 열면 3번 줄에 쓴 적 없는 `<script ... src="/___vscode_livepreview_injected_script">`가 보여요. 덱 그림에는 이 줄이 없고, 교안 어디에도 설명이 없어요. 바로 아래 문장이 '둘이 다르면 브라우저가 내 코드를 다르게 이해한 거예요'라서 내 실수로 오해하기 쉬워요. 4쪽, 28쪽, 확인 문제 w2·c3의 '폴더의 파일을 그대로 보내요'도 Live Preview에는 맞지 않아요. 다음 단계가 막히거나 웹 서버 개념이 틀어지지는 않아서 큼으로 봤어요.
- 근거(실행): 설치된 확장 ms-vscode.live-server 0.4.20의 out/extension.js에서 `_injectIntoFile`, `_insertionTags`(head, body, html, !DOCTYPE), `_scriptInjection`을 그대로 꺼내 examples/profile을 내보냈어요. curl 응답 3번 줄이 `<head><script type="text/javascript" src="/___vscode_livepreview_injected_script"></script>`였고, Chromium의 view-source 화면에도 같은 줄이 나왔어요. 덱 그림은 tools/shots.js의 연습용 서버로 찍어서 이 줄이 없어요. training 전체를 검색해도(audit 제외) 이 스크립트를 설명한 곳이 없어요. VS Code 창에서 직접 켜 보지는 않았어요.
- 고칠 방법: 25쪽 그림을 Live Preview로 연 실제 소스로 바꾸고 '3번 줄의 script는 Live Preview가 자동 새로고침을 하려고 끼워 넣은 줄이에요. 내 파일에는 없어요'라고 적어요. 실습 5-4에도 같은 한 줄을 넣어요. 4쪽, 28쪽, w2, c3은 'Live Preview는 새로고침용 한 줄만 더해서 보내요'로 맞춰요.
- 작업 크기: 중
- 재확인에서 새로 찾은 결함이에요.

### 작음 · 54-2 · `training/54-html-basics/README.md:117`

- 원문: `휴대폰 화면용 설정이라 이 과정에서는 다루지 않아요.`
- 문제: 이 과정에서는 안 다룬다고 듣고 viewport 줄을 지웠는데, 같은 과목 11강(64)이 그 줄을 다시 넣는 것부터 시작해요. 18쪽 노트와 README:193도 같은 말을 해요.
- 근거(원문대조): 64-css-responsive/README.md 3줄 "`index.html`의 `head`에 viewport 한 줄을 더하고"와 65~68줄의 실습을 대조했어요.
- 고칠 방법: "휴대폰 화면용 설정이에요. 11강에서 다시 넣으니 지금은 지워요"로 고치고 18쪽 노트도 맞춰요.
- 작업 크기: 소

### 작음 · rs54-14 · `training/54-html-basics/README.md:141`

- 원문: `` VS Code 안에 `127.0.0.1:3000/index.html`이 열려요. ``
- 문제: 요즘 Live Preview는 VS Code에 들어 있는 브라우저로 페이지를 열면서 주소 끝에 `?vscode-livepreview=true`를 붙여요. 8쪽 노트는 주소가 `127.0.0.1:3000/index.html`인지 확인하라고 해서, 뒤에 붙은 글자를 보고 잘못 열었다고 생각할 수 있어요.
- 근거(원문대조): 확장 0.4.20은 useIntegratedBrowser 기본값이 true이고, `launchFileInEmbeddedPreview`가 `http://호스트:포트/경로?vscode-livepreview=true`를 `workbench.action.browser.open`으로 열어요. VS Code 1.151.1 번들에 이 명령이 있어요. 화면을 직접 켜서 보지는 않았어요.
- 고칠 방법: '주소가 `127.0.0.1:3000/index.html`로 시작하는지 봐요. 뒤에 `?vscode-livepreview=true`가 붙어도 괜찮아요'로 고치고 8쪽 그림을 새 화면으로 바꿔요.
- 작업 크기: 소
- 재확인에서 새로 찾은 결함이에요.

### 작음 · rs54-9 · `training/54-html-basics/README.md:144`

- 원문: `소스 보기를 열어 봐요.`
- 문제: 학습 목표 여섯째는 F12와 Ctrl+U로 브라우저가 내 코드를 어떻게 읽었는지 확인하는 거예요. 실습은 두 창을 열어 보라고만 하고 무엇을 견줄지, 무엇이 보여야 하는지 적지 않았어요. 확인 문제 17개 중에도 두 화면의 차이를 묻는 문제가 없어요.
- 근거(원문대조): quiz.json에서 F12는 e2 해설에만 나오고 소스 보기는 나오지 않아요. practice.json 7칸에도 없어요.
- 고칠 방법: 실습 5에 '`</h1>`을 지우고 저장한 뒤 F12와 Ctrl+U를 나란히 열어 p의 자리를 견줘요'를 넣고, 두 화면을 주고 빠진 태그를 고르는 문제를 하나 더해요.
- 작업 크기: 소
- 재확인에서 새로 찾은 결함이에요.

### 작음 · rs54-13 · `training/54-html-basics/README.md:148`

- 원문: `` `~/cafe-site` 폴더를 새로 만들어 열고 ``
- 문제: profile 창을 켜 둔 채 새 창에서 cafe-site를 열면 3000번은 이미 쓰는 중이라 Live Preview가 다른 번호로 켜져요. launch.json은 3000번으로 고정돼 있어서 F5를 누르면 카페 대신 프로필이 열려요. 'profile 창은 닫고 열어요'는 36쪽 접힌 노트에만 있고, 실습과 문제 해결 표에는 이 장면이 없어요.
- 근거(원문대조): 확장 0.4.20은 EADDRINUSE가 나면 httpPort를 1 늘려 다시 켜고, 설정 설명에도 빈 번호를 찾을 때까지 늘린다고 적혀 있어요. 예제 두 폴더를 두 포트로 내보내니 앞 번호에서는 '김하늘의 프로필'이 그대로 나왔어요. VS Code 창 두 개로 직접 재현하지는 않았어요.
- 고칠 방법: 실습 6에 'profile 창을 먼저 닫아요'를 넣고, 문제 해결 표에 'F5를 눌렀는데 다른 폴더의 페이지가 나와요' 줄을 더해요.
- 작업 크기: 소
- 재확인에서 새로 찾은 결함이에요.

### 작음 · 54-1 · `training/54-html-basics/practice.json:19`

- 원문: `닫는 태그 </p>를 지워 보세요. 오류는 나지 않지만 모양이 달라질 수 있어요.`
- 문제: 안내대로 </p>를 지워도 화면이 하나도 안 바뀌어서 무엇을 봐야 하는지 모르고 끝나요. 같은 칸의 예문 "태그 하나가 요소 하나예요"(20줄)는 16쪽과 README:55의 "여는 태그, 내용, 닫는 태그 셋을 합쳐 요소"와 어긋나요. h54g(59줄)는 시작 코드에 이미 </h1>이 없는데 "지웠다 다시 넣어 보세요"라고 해요.
- 근거(실행): 사이트 실습 칸에서 첫 </p>를 지우기 전과 후 화면을 찍어 비교하니 픽셀까지 같았어요. Chromium으로 연 구조도 p 두 개 그대로예요. 요소 정의는 README:55와 20줄을 대조했어요.
- 고칠 방법: h54b는 </p> 대신 h1이나 strong처럼 닫는 태그가 빠지면 화면이 바뀌는 예로 바꾸고, 예문을 "여는 태그부터 닫는 태그까지가 요소 하나예요"로 고쳐요. h54g 안내는 "</h1>을 넣어 보세요"로 바꿔요.
- 작업 크기: 소

### 작음 · rs54-5 · `training/54-html-basics/practice.json:51`

- 원문: `공백과 줄바꿈을 마음대로 바꿔 보세요. 화면은 그대로예요.`
- 문제: 마음대로 바꾸면 화면이 달라질 때가 있어요. '같아요' 가운데에서 Enter를 치면 '같아 요'로 벌어지고, 낱말 사이 칸을 모두 지우면 붙어 버려요. 23쪽의 '브라우저는 줄바꿈과 앞 칸을 무시해요'도 글 안의 줄바꿈에는 맞지 않아요. 2강은 엔터와 여러 칸을 '띄어쓰기 한 칸으로 봐요'라고 바르게 설명해요. 태그 앞 들여쓰기에 대한 본문 설명은 맞고, 실습 칸에서 달라진 화면이 바로 보여서 작음으로 봤어요.
- 근거(실행): Chromium에서 `<p>   화면은\n   같아\n요.</p>`의 innerText는 '화면은 같아 요.', 공백을 지운 코드는 '화면은같아요.'였어요. 55-html-text/README.md:64와 견줬어요.
- 고칠 방법: 실습 목표를 '줄 앞의 칸과 태그 사이 줄바꿈을 바꿔 보세요. 화면은 그대로예요. 낱말 가운데에서 Enter를 치면 어떻게 될까요?'로 바꾸고, 23쪽은 '줄 앞의 칸을 무시해요. 글 안의 줄바꿈은 한 칸이 돼요'로 고쳐요.
- 작업 크기: 소
- 재확인에서 새로 찾은 결함이에요.

### 작음 · 54-3 · `training/54-html-basics/quiz.json:104`

- 원문: `` `<head>` 안의 `<title>김하늘의 프로필</title>`은 어디에 나오나요? ``
- 문제: 정답은 "브라우저 탭 이름"인데 보기 "화면에 나오지 않아요"도 맞는 말이에요. 교안은 `head`를 "화면에 안 나와요"라고 가르쳐서, 배운 대로 고른 사람이 틀렸다고 나와요.
- 근거(원문대조): README:156 "페이지 정보 (화면에 안 나와요)", h54d 안내 "화면에는 body 안의 것만 나오고"와 보기를 대조했어요.
- 고칠 방법: 셋째 보기를 "주소창의 주소"처럼 분명히 틀린 자리로 바꿔요.
- 작업 크기: 소

### 작음 · rs54-12 · `training/54-html-basics/slides/cmp-json.html:5`

- 원문: `"configurations"`
- 문제: 파일 이름을 launch.json이라고 적은 칸에서 type, request가 configurations와 나란히 있어요. 실제 파일에서는 두 칸이 configurations 목록 안의 중괄호에 들어 있어요. 12~13쪽에서 배운 구조와 달라 헷갈려요.
- 근거(원문대조): README 89~102줄과 12쪽의 launch.json, 27쪽 코드를 견줬어요.
- 고칠 방법: 실제 구조대로 `{ "version": "0.2.0", "configurations": [ { "type": "chrome", "request": "launch" } ] }`를 줄여서 보여 줘요. 파이썬 쪽도 같게 맞춰요.
- 작업 크기: 소
- 재확인에서 새로 찾은 결함이에요.

### 작음 · 54-5 · `training/54-html-basics/slides/comment.html:11`

- 원문: `6파트에서 볼 소스 보기로는 누구나 주석을 읽을 수 있어서`
- 문제: 소스 보기는 6파트가 아니라 바로 뒤 3파트 25쪽에 나와요. 노트를 보고 6파트를 찾으면 없어요.
- 근거(원문대조): 22쪽 노트와 25쪽 slides/source.html(3. HTML 뼈대)을 대조했어요.
- 고칠 방법: "3장 뒤에 볼 소스 보기"로 고쳐요.
- 작업 크기: 소

### 작음 · 54-4 · `training/54-html-basics/slides/e-charset.html:14`

- 원문: `가운데 막대를 끌어 보세요. 왼쪽은 깨진 화면, 오른쪽은 charset을 넣은 화면이에요.`
- 문제: 수강생이 charset 줄을 지우고 Live Preview로 열면 안 깨져요. 화면 주소는 수업과 같은 127.0.0.1:3000이고, 연습용 서버로 찍었다는 말은 접힌 노트에만 있어요.
- 근거(실행): Live Preview 0.4.20 소스 src/server/serverUtils/contentLoader.ts 340~341줄이 text 파일에 charset=UTF-8을 붙여요(github.com/microsoft/vscode-livepreview, 확인 2026-12-22). 같은 머리말을 보내는 서버로 열면 characterSet이 UTF-8, 안 보내는 서버로 열면 windows-1252로 `ê¹€í•˜ëŠ˜`이 나왔어요.
- 고칠 방법: 화면 설명에 "Live Preview는 글자 방식을 따로 알려 줘서 안 깨져요. 알려 주지 않는 서버로 찍은 화면이에요"를 넣어요.
- 작업 크기: 소

### 작음 · rs54-8 · `training/54-html-basics/slides/f5.html:12`

- 원문: `탭에 페이지 제목이 보여요`
- 문제: 덱을 보며 바로 따라 하면 index.html은 6쪽에서 빈 파일로 만들어지고 18쪽에서야 채워져요. 그 사이 8쪽 Show Preview와 15쪽 F5에서는 빈 흰 화면이 나오고 탭 이름도 주소예요. 덱 그림은 완성된 페이지이고, 아직 비어 있어도 된다는 말이 없어요. README 실습과 35쪽 과제 순서는 뼈대를 먼저 채우게 되어 있어 끝까지는 갈 수 있어요.
- 근거(원문대조): 읽기 묶음 6~18쪽에서 index.html에 내용을 넣으라는 안내를 찾았지만 없었어요. README 112~144줄은 4 뼈대 채우기 다음에 5 브라우저로 열기 순서예요.
- 고칠 방법: 6쪽에 예제 코드를 복사해 넣는 단계를 더하거나, 8쪽과 15쪽에 '아직 비어 있으면 흰 화면이 나와요. 3파트에서 채워요'를 적어요.
- 작업 크기: 소
- 재확인에서 새로 찾은 결함이에요.

### 작음 · rs54-10 · `training/54-html-basics/slides/why.html:17`

- 원문: `태그 하나뿐`
- 문제: 노트는 메모와 웹 페이지의 차이가 태그뿐이라고 하지만 파일 이름도 memo.txt에서 index.html로 바뀌었어요. memo.txt에 태그를 적으면 태그 글자가 그대로 보여요. 확장자가 .html이어야 태그로 읽는다는 말이 강의에 없어요. 실습은 처음부터 index.html만 써서 막히지는 않아요.
- 근거(실행): 같은 h1, p 코드를 .txt로 저장해 `text/plain`으로 열었더니 Chromium 화면에 `<h1>김하늘</h1>`이 글자 그대로 나왔어요. README와 슬라이드에서 '확장자'를 찾았지만 없었어요.
- 고칠 방법: 노트를 '바뀐 건 두 가지예요. 파일 이름이 .html이 됐고 태그를 붙였어요. .txt에 태그를 적으면 태그 글자가 그대로 보여요'로 고쳐요.
- 작업 크기: 소
- 재확인에서 새로 찾은 결함이에요.

## 텍스트 태그

`training/55-html-text` · 판정 `보강` · 실행 확인 `일부`

실행 메모: README의 HTML 전부와 엔터, 굵기 번짐, 엔티티 오타, 꺾쇠, 인용 여백을 Chromium으로 확인했고 적힌 것과 같아요. Prettier 3.10.3 오류 세 가지도 같아요. Live Preview 확장은 VS Code 화면이 필요해서 안 켰고, 같은 머리말과 404를 보내는 작은 서버로 대신했어요. VS Code 상태 표시줄의 Prettier 화면은 실행하지 않았어요.

공통 문제 표시: R1, R2, R3, R4

### 큼 · 55-1 · `training/55-html-text/practice.json:68`

- 원문: `큰 제목은 &lt;h1&gt;으로 써요.`
- 문제: 이 칸 안내(67줄)는 "&lt;를 <로 바꿔 보세요. h1이 사라져요"예요. 안내대로 `&lt;`만 바꾸면 h1뿐 아니라 뒤의 "으로 써요."까지 사라지고 "큰 제목은"만 남아요. 21쪽과 README는 뒤 글이 커진다고 해서 왜 다른지 알 수 없어요.
- 근거(실행): 사이트 칸 h55h에서 직접 바꿔 돌렸어요. 결과 글은 "큰 제목은 / 이름: 김하늘 / © 2026 김하늘"이고, `&gt;`까지 같이 바꿨을 때만 "으로 써요."가 큰 제목이 됐어요(Chromium, 2026-12-22).
- 고칠 방법: "`&lt;h1&gt;`을 `<h1>`로 바꿔 보세요. 글자 h1은 사라지고 뒤 글이 커져요"로 고쳐요.
- 작업 크기: 소
- 재확인: 작음에서 큼으로 바꿈. 안내대로 `&lt;`만 바꾸면 뒤의 글까지 사라지고 큰 제목이 생기지 않아요. 21쪽과 README 133줄이 가르친 결과와 반대인데 이유를 어디서도 말하지 않으니, 기준의 "따라 하면 겪는 결과를 설명하지 않음"에 해당해요.

### 작음 · 55-2 · `training/55-html-text/README.md:20`

- 원문: `` `blockquote`, `pre`, `code`를 언제 쓰는지 말할 수 있어요. ``
- 문제: 학습 목표에 있는 blockquote와 code를 언제 쓰는지 묻는 문제가 17문제 중 하나도 없어요. 실습 칸 h55f는 p를 지워 모양을 보는 것뿐이에요.
- 근거(원문대조): quiz.json 17문제를 모두 읽었어요. 이 파트 문제는 q1(pre), q2, q3(특수 문자)뿐이에요.
- 고칠 방법: "책의 한 구절", "문장 속 명령어", "칸을 맞춘 글"을 주고 태그를 고르게 하는 문제 하나를 더해요.
- 작업 크기: 소

### 작음 · rh-1-55-html-text-2 · `training/55-html-text/README.md:58`

- 원문: `힘줘서 읽기 / 책 제목, 외국어`
- 문제: `i`를 책 제목에 쓰라고 가르쳐요. HTML 표준에서 작품 제목을 나타내는 태그는 `cite`이고, `i`는 외국어 표현이나 전문 용어처럼 종류가 다른 글에 써요. 14·15쪽(slides/em.html:3), 문제 s2(quiz.json:102)도 같아요.
- 근거(공식문서): WHATWG HTML 명세 https://html.spec.whatwg.org/multipage/text-level-semantics.html 의 cite, i 절(2026-12-22 확인). cite 절은 책 같은 작품의 제목을 나타내는 요소라고 정의해요. cite는 scope에서 일부러 뺀 태그라 예만 바꾸면 돼요.
- 고칠 방법: 책 제목 대신 외국어 표현이나 전문 용어를 `i`의 예로 들어요. README, slides/em.html, quiz.json s2를 같이 고쳐요.
- 작업 크기: 소
- 재확인에서 새로 찾은 결함이에요.

### 작음 · rh-1-55-html-text-3 · `training/55-html-text/slides/trouble.html:7`

- 원문: `닫는 순서가 엇갈렸어요`
- 문제: 32쪽 막힐 때 표는 `Unexpected closing tag ...`의 원인을 닫는 순서가 엇갈린 것 하나로만 적어요. 같은 강의 25쪽과 README 187줄에서는 닫는 태그를 빠뜨려도 같은 메시지가 떠요.
- 근거(원문대조): README.md:187 `Unexpected closing tag "p"`(안에 연 태그를 닫지 않음)와 188줄 `"strong"`(순서가 엇갈림)을 대조했고, Prettier 3.7.4로 두 경우 모두 같은 앞부분의 메시지가 나오는 것을 확인했어요.
- 고칠 방법: 원인을 "닫는 태그가 빠졌거나 순서가 엇갈렸어요"로 고쳐요.
- 작업 크기: 소
- 재확인에서 새로 찾은 결함이에요.

### 작음 · rh-1-55-html-text-4 · `training/55-html-text/slides/why.html:11`

- 원문: `화면에는 한 줄로 이어져요`
- 문제: 4쪽은 화면에 한 줄로 이어진다고 적었는데 바로 옆 브라우저 그림에는 창 폭 때문에 글이 두 줄로 보여요. 엔터로 나뉜 줄인지 폭 때문에 접힌 줄인지 처음 보는 사람은 구별하기 어려워요.
- 근거(화면): 4쪽 화면 그림(shots/55-html-text/04.jpg)과 슬라이드 글을 대조했어요.
- 고칠 방법: 그림의 창을 넓혀 한 줄로 보이게 하거나, 폭이 좁아 접힌 것이라고 한 줄 적어요.
- 작업 크기: 소
- 재확인에서 새로 찾은 결함이에요.

## 링크와 이미지

`training/56-html-links-images` · 판정 `보강` · 실행 확인 `일부`

실행 메모: README 실습 1~5를 순서대로 파일로 만들어 메뉴, #contact, ../, 그림, 404, %20, C:/ 경로, 빠진 </a>를 Chromium으로 확인했고 동작은 적힌 대로예요. Live Preview 확장은 VS Code 화면이 필요해서 안 켰고, 같은 머리말과 404를 보내는 작은 서버로 대신했어요. 바깥 사이트, 메일 앱, 전화 링크는 누르지 않았어요. 올린 뒤 대소문자로 깨지는 장면은 배포가 필요해서 미실행이에요.

공통 문제 표시: R1, R2, R3, R4, R6

### 큼 · 56-1 · `training/56-html-links-images/README.md:127`

- 원문: `### 3. 연락처 자리와 메일, GitHub 링크`
- 문제: 2강에서 이미 `연락처` 제목과 이메일, 깃허브를 적었어요. 3강은 그것을 바꾸라는 말 없이 새 연락처 코드를 줘서, 순서대로 하면 연락처가 두 번 나와요. 완성 파일과 27쪽 코드에는 2강의 "배우고 있는 것", "좋아하는 말", 저작권 줄이 없고, 4쪽의 "2강까지" 화면도 수강생이 만든 페이지와 달라요. 왜 없어졌는지는 어디에도 없어요.
- 근거(실행): README 54~56의 코드를 순서대로 파일에 넣고 Chromium으로 열었어요. h2가 배우고 있는 것, 좋아하는 말, 연락처, 연락처, 오늘 쓴 글이었어요. 55 README:140~155와 example/profile/index.html, 4쪽 화면을 대조했어요.
- 고칠 방법: "2강에서 적은 연락처 제목과 문단을 아래 코드로 바꿔요"라고 적고, 완성 파일과 4쪽, 27쪽을 2강 끝 파일에서 이어지게 맞춰요.
- 작업 크기: 중

### 큼 · rh-1-56-html-links-images-1 · `training/56-html-links-images/README.md:203`

- 원문: `` `#contact`를 눌러도 안 움직여요 ``
- 문제: 문제 해결 표는 원인을 `id`가 없는 것 하나로만 적어요. 그런데 이 강의의 완성 예제처럼 짧은 페이지는 `id`가 맞아도 연락처 메뉴를 눌렀을 때 화면이 움직이지 않아요. 수강생은 맞게 쓴 코드를 틀렸다고 여기고 `id`를 계속 고치게 돼요. 31쪽 표(slides/trouble.html:13)도 같고, README 147줄은 연락처가 보이는 곳까지 내려간다고만 적어요. 이유는 17쪽 접힌 노트에만 있어요.
- 근거(실행): `example/profile/index.html`을 Chromium에서 1200x700, 1440x789, 720x760, 1920x950, 960x960 창으로 열고 연락처를 눌렀어요. 다섯 번 모두 scrollY가 0이었어요(연락처 제목의 위치 537px, 페이지 높이 약 660px). 주소에는 `#contact`가 붙었어요.
- 고칠 방법: 표에 "페이지가 짧아 이미 다 보여요"를 원인으로 더하고, 주소 끝에 `#contact`가 붙었는지 보거나 창 높이를 줄여 다시 눌러 보게 해요.
- 작업 크기: 소
- 재확인에서 새로 찾은 결함이에요.

### 작음 · 56-3 · `training/56-html-links-images/README.md:167`

- 원문: `완성한 파일은 이 폴더의 [example/profile](example/profile)에 있어요.`
- 문제: 완성 파일의 about.html에는 실습 1에 없는 사진과 "요즘은 HTML로 제 페이지를 만들고 있어요" 문단이 들어 있어요. 내 파일과 견주면 빠뜨린 단계가 있는지 헷갈려요.
- 근거(원문대조): README 94~105줄과 example/profile/about.html을 대조했어요.
- 고칠 방법: 실습 1 코드에 두 줄을 더하거나 예제 파일에서 빼요.
- 작업 크기: 소

### 작음 · rh-1-56-html-links-images-3 · `training/56-html-links-images/practice.json:19`

- 원문: `href 값을 바꿔 보세요.`
- 문제: 실습 칸이 `href`와 `target`을 지우고 그려서 값을 바꿔도 화면이 그대로예요. h56b(href 바꾸기), h56c(target), h56d(alt 지우기), h56h(메뉴 복사)는 바꾼 결과를 칸 안에서 확인할 수 없어요. 안내문이 있는 것은 h56a뿐이에요.
- 근거(실행): h56b, h56c, h56d, h56h의 값을 바꾸고 iframe의 HTML을 찍었어요. 링크에서 `href`와 `target`이 빠진 채 같은 글만 보였어요(site/components/practice/HtmlCell.tsx의 속성 제거).
- 고칠 방법: alt 칸은 `src`를 틀리게 바꿔 alt 글이 나타나게 하고, 링크 칸은 내 컴퓨터의 어느 파일에서 확인할지 적어요.
- 작업 크기: 소
- 재확인에서 새로 찾은 결함이에요.

### 작음 · rh-1-56-html-links-images-5 · `training/56-html-links-images/slides/big.html:20`

- 원문: `이름 표시줄의 주소가 바뀌는 것이`
- 문제: 다른 장은 모두 "주소창"이라고 부르는데 이 장만 "이름 표시줄의 주소"라고 적어서 어디를 봐야 하는지 헷갈려요.
- 근거(원문대조): 같은 강의의 README와 다른 슬라이드에 나오는 "주소창"과 대조했어요.
- 고칠 방법: "주소창의 주소가 바뀌는 것이"로 고쳐요.
- 작업 크기: 소
- 재확인에서 새로 찾은 결함이에요.

### 작음 · rh-1-56-html-links-images-4 · `training/56-html-links-images/slides/e-close.html:10`

- 원문: `오류 메시지는 없어요.`
- 문제: `</a>`를 빠뜨린 장에서 오류 메시지가 없다고 적었어요. 브라우저에는 없지만, 이 강의가 쓰는 Prettier는 저장할 때 `Unexpected closing tag "p"`로 멈춰요. 2강에서 배운 단서인데 없다고 말해서 놓치게 돼요.
- 근거(실행): 27쪽 코드를 Prettier 3.7.4(설치된 확장 12.4.0의 것)로 돌리니 `Unexpected closing tag "p"`가 나왔어요.
- 고칠 방법: "브라우저에는 오류가 없어요. 저장해도 줄이 정리되지 않으면 Prettier 메시지를 봐요(2강)"로 고쳐요.
- 작업 크기: 소
- 재확인에서 새로 찾은 결함이에요.

## 목록과 표

`training/57-html-lists-tables` · 판정 `보강` · 실행 확인 `일부`

실행 메모: README의 목록, 표, 완성 코드를 Chromium으로 열고 Prettier 3.10.3으로 정리해 같은 모양인지 봤어요. 실습 칸 h57d, h57h, h57i는 안내대로 바꿔 봤어요. Live Preview 확장은 VS Code 화면이 필요해서 안 켰고, 같은 머리말과 404를 보내는 작은 서버로 대신했어요. 24~26쪽의 psql과 pandas 비교 출력은 다시 돌리지 않았어요.

공통 문제 표시: R1, R2, R3, R4, R6

### 심각 · 57-1 · `training/57-html-lists-tables/practice.json:75`

- 원문: `rowspan을 2에서 3으로 바꿔 보세요. 칸 수가 안 맞아서 모양이 흐트러져요.`
- 문제: 3으로 바꿔도 화면이 전혀 안 바뀌어요. 줄이 두 개뿐이라 브라우저가 두 줄까지만 그려요. 수강생은 제대로 따라 하고도 실패했다고 생각하거나, rowspan 숫자가 틀리면 늘 눈에 보인다고 잘못 알아요. 바로 앞 h57h(67줄)도 colspan을 3으로 키우면 화면이 그대로예요.
- 근거(실행): 사이트 실습 칸에서 rowspan 2와 3, colspan 2와 3의 미리보기를 찍어 비교하니 두 쌍 모두 픽셀까지 같았어요. Chromium이 잰 표 크기도 128×54로 같고 칸 좌표도 같아요.
- 고칠 방법: 안 맞는 모양이 실제로 보이는 조작으로 바꿔요. 예: 둘째 줄에 `<td>커피</td>`를 또 넣으면 칸이 오른쪽으로 밀려요(31쪽과 같은 장면). 또는 세 줄짜리 표로 바꾸고 rowspan 3을 보게 해요.
- 작업 크기: 소
- 재확인: 심각 그대로. 사이트 실습 칸에서 rowspan을 3으로 바꿔도 표와 칸의 위치, 크기가 2일 때와 모두 같았어요(표 112.9×54, 커피 칸 31.7×48). 이 칸이 시킨 유일한 실험의 결과를 반대로 적었고, 강의 안에 바로잡는 말도 없어요.

### 큼 · 57-2 · `training/57-html-lists-tables/README.md:113`

- 원문: `할 줄 아는 것과 이번 주 시간표를 넣어요. 저장하면 Prettier가 아래 모양으로 맞춰요.`
- 문제: 아래 완성 코드에는 3강의 사진, 소개 링크, 오늘 쓴 글, `id="contact"` 연락처가 없어요. 그대로 옮기면 사진이 사라지고 메뉴의 연락처를 눌러도 움직이지 않아요. 나머지를 남겨 두라는 말은 README에 없고, 화면을 줄이려고 뺐다는 설명은 33쪽 접힌 노트에만 있어요.
- 근거(실행): README 116~164줄을 index.html 본문으로 넣고 Chromium으로 열었어요. id=contact인 태그가 0개이고, 메뉴와 about.html에서 연락처를 눌러도 주소만 `#contact`가 붙고 scrollY는 0이었어요.
- 고칠 방법: "사진과 연락처는 그대로 두고 메뉴만 바꾼 뒤, 인사말 아래에 두 묶음을 넣어요"라고 적고 완성 파일을 예제 폴더에 둬요. 코드에는 남겨 둘 자리를 주석으로 표시해요.
- 작업 크기: 중

### 큼 · rh-1-57-html-lists-tables-2 · `training/57-html-lists-tables/README.md:197`

- 원문: `목록과 표는 틀려도 오류 메시지가 없어요.`
- 문제: 닫는 태그를 빠뜨리면 사실과 달라요. 목록 안의 목록에서 `</ul>`을 하나 빠뜨리거나 `</table>`을 빠뜨리면 수업에서 쓰는 Prettier가 저장할 때 `Unexpected closing tag`를 내고 정리를 멈춰요. 상자를 겹쳐 쓰는 강의라 가장 자주 할 실수인데, 문제 해결 표와 오류 다섯 장 어디에도 없어요. SQL이 파이썬 밑의 항목으로 들어가거나 다음 제목까지 들여 써진 화면을 보고도 표에서 원인을 찾지 못하고, 메시지가 없다는 말 때문에 Prettier도 열어 보지 않게 돼요. 36쪽 노트, 문제 e1 해설(quiz.json:127)도 같은 말을 해요.
- 근거(실행): Prettier 3.7.4로 돌렸어요. 안쪽 `</ul>`이 빠지면 `Unexpected closing tag "li"`, 바깥 `</ul>`이나 `</table>`이 빠지면 `Unexpected closing tag "body"`가 나와요. Chromium 화면에서는 SQL이 안쪽 목록(x 88px, 빈 동그라미)으로 들어가고, 뒤의 h2와 p는 x 48px로 들여 써졌어요. 2강 README 186~188줄은 이 메시지를 읽는 법을 이미 가르쳐요.
- 고칠 방법: "브라우저는 오류를 띄우지 않아요"로 좁히고, 표에 "다음 항목이나 제목까지 안쪽으로 들어가요, 저장해도 정리되지 않아요 / `</ul>`이나 `</table>`이 빠졌어요 / Prettier 메시지의 줄 위를 봐요"를 더해요.
- 작업 크기: 중
- 재확인에서 새로 찾은 결함이에요.

### 작음 · 57-3 · `training/57-html-lists-tables/README.md:76`

- 원문: `` 탐색기에서 새 파일 `practice.html`을 만들어요. ``
- 문제: 2강에서 같은 폴더에 practice.html을 이미 만들었어요. 새로 만들려고 하면 같은 이름이 있다고 막히는데, 비우고 쓰라는 말이 없어요. 3쪽도 "하나 더 만들어요"라고 해요.
- 근거(원문대조): 55 README:78 "`practice.html`을 새로 만들어요"와 57 README:76, 3쪽을 대조했어요.
- 고칠 방법: "2강의 practice.html을 열고 body 안을 비워요"로 고쳐요.
- 작업 크기: 소

### 작음 · 57-4 · `training/57-html-lists-tables/practice.json:36`

- 원문: `<li>맨 아래가 1</li>\n <li>가운데가 2</li>\n <li>맨 위가 3</li>`
- 문제: 화면에는 "3. 맨 아래가 1", "1. 맨 위가 3"처럼 번호와 글의 숫자가 서로 달라 보여요. reversed가 번호를 어떻게 붙이는지 읽기 어려워요.
- 근거(화면): 실습 코드를 Chromium으로 열어 화면을 봤어요.
- 고칠 방법: 항목을 "3등", "2등", "1등"처럼 붙는 번호와 같은 글로 바꿔요.
- 작업 크기: 소

### 작음 · 57-5 · `training/57-html-lists-tables/slides/nested.html:14`

- 원문: `안쪽 ul을 li 바깥, 두 li 사이에 넣는 실수는 오류와 함정 파트에서 봐요.`
- 문제: 오류와 함정 파트에는 그 장면이 없어요. 28쪽 노트에 한 문장으로만 나와서, 화면에 어떻게 보이는지 확인할 수 없어요.
- 근거(원문대조): 13쪽 노트와 27~31쪽 다섯 장의 글, 코드를 대조했어요.
- 고칠 방법: 28쪽에 안쪽 목록을 두 li 사이에 넣은 예를 나란히 놓거나 13쪽 노트에서 예고를 빼요.
- 작업 크기: 소

### 작음 · 57-6 · `training/site/content/experiments.json:1795`

- 원문: `각각 th의 scope를 col과 row로 정해요.`
- 문제: 직접 해 보기의 확인 글이 배운 적 없는 `scope` 속성으로 답해요. 이 강의는 scope를 일부러 뺐어요.
- 근거(원문대조): scope/57-html-lists-tables.md의 "`scope`와 `headers` ... 다루지 않아요"와 README, 슬라이드 전체를 대조했어요.
- 고칠 방법: 뒤 문장을 빼거나 "둘 다 th로 적어요"로 바꿔요.
- 작업 크기: 소

## 입력 폼

`training/58-html-forms` · 판정 `보강` · 실행 확인 `일부`

실행 메모: 실습 1~7을 순서대로 만들어 보내기, 라벨 클릭, 필수 칸, 범위 검사를 Chromium으로 눌러 봤어요. 주소 여섯 개는 적힌 것과 같고 한국어 말풍선 네 가지도 같아요. 실습 7은 File not found로 끝났어요. Live Preview 확장은 VS Code 화면이 필요해서 안 켰고, 같은 머리말과 404를 보내는 작은 서버로 대신했어요. post는 받을 서버 프로그램이 필요하고 교안도 그림으로만 다뤄서 실행하지 않았어요.

공통 문제 표시: R1, R2, R3, R4

### 큼 · 58-2 · `training/58-html-forms/README.md:167`

- 원문: `` 메뉴 줄에도 `| <a href="contact.html">메시지 보내기</a>`를 더해요. ``
- 문제: 4강에서 index.html의 `|` 메뉴를 `ul`, `li`로 바꿨어요. 그래서 더할 메뉴 줄이 없고, 적힌 대로 `|` 링크를 ul 안에 넣으면 4강이 틀린 코드로 가르친 "ul 바로 안의 글자"가 돼요. 3쪽도 "index.html도 같게"라고 해요.
- 근거(원문대조): 57 README:113과 116~120줄, 57의 28쪽, 58 README:167과 3쪽 화면을 대조했어요.
- 고칠 방법: index.html에는 `<li><a href="contact.html">메시지 보내기</a></li>`, about.html에는 `|` 링크를 넣는다고 나눠 적어요. 또는 4강에서 about.html 메뉴까지 ul로 바꾸고 58의 contact.html도 ul로 맞춰요.
- 작업 크기: 소

### 큼 · 58-1 · `training/58-html-forms/README.md:228`

- 원문: `` ### 7. 카페 하루 주문서 (`~/cafe-site/order.html`) ``
- 문제: order.html은 `action="thanks.html"`로 보내는데 thanks.html은 실습 1에서 `~/profile`에만 만들었어요. `~/cafe-site`를 열고 thanks.html을 복사하라는 단계가 없어서, 주문하기를 누르면 주소는 적힌 대로 나오지만 화면에는 File not found가 떠요. 이 화면이 왜 나오는지 README와 슬라이드 어디에도 설명이 없어요. 13쪽, 18쪽, 19쪽의 카페 예제도 같아요.
- 근거(실행): README의 order.html을 3강 cafe-site 파일들과 한 폴더에 두고 Chromium 160에서 주문했어요. 응답은 404, 주소는 thanks.html?menu=latte&size=large&add=shot&qty=2&day=2026-12-05로 README:268과 같은 값이에요(포트만 달라요). 서버는 레포의 56-html-links-images/tools/lpserver.js를 썼고, 설치된 Live Preview 0.4.20의 코드도 없는 파일에 주소를 옮기지 않고 404 페이지를 보내요. 슬라이드 13, 14, 18, 19, 32쪽은 결과로 주소만 보여 줘서 수강생 화면과 어긋나는 그림이 없어요. File not found의 뜻과 고치는 법은 3강 README:197과 22쪽에서 이미 가르쳐요.
- 고칠 방법: 실습 7 앞에 "VS Code로 `~/cafe-site`를 열고, 실습 1의 thanks.html을 복사해 넣어요"를 더해요. 카페 예제가 처음 나오는 13쪽에도 한 줄 적어요.
- 작업 크기: 소
- 재확인: 심각에서 큼으로 바꿈. README대로 만들어 주문하면 404와 File not found가 떠요. 하지만 주소는 README:268에 적힌 그대로 나오고 마지막 실습이라 막히는 다음 단계가 없어서, 심각이 아니라 단계를 건너뛴 큼이에요.

### 큼 · 58-3 · `training/58-html-forms/practice.json:27`

- 원문: `이 칸은 보내기가 막혀서 말풍선만 볼 수 있을 수 있어요.`
- 문제: @ 없이 적고 보내기를 눌러도 말풍선이 안 떠요. 아무 일도 안 일어나서 email 칸이 검사하지 않는다고 생각하기 쉬워요. 이 칸이 보여 주려던 것이 바로 그 검사예요. 문장도 어색해요.
- 근거(실행): 사이트의 h58c에서 haneul을 적고 눌렀더니 Console에 "Blocked form submission ... 'allow-forms' permission is not set"만 남고 커서는 버튼에 그대로 있었어요. site/components/practice/HtmlCell.tsx 60줄은 sandbox=""예요. HTML 표준의 Submit 절차는 sandbox 확인을 입력 검사보다 먼저 하고 끝내요(html.spec.whatwg.org/multipage/form-control-infrastructure.html, 확인 2026-12-22). 같은 코드를 sandbox 없이 열면 검사 메시지가 나와요.
- 고칠 방법: 가장 작은 수정은 안내를 "이 칸에서는 말풍선이 안 떠요. 내 컴퓨터의 contact.html에서 눌러 봐요"로 고치는 거예요. 칸에서 직접 보게 하려면 HtmlCell.tsx의 sandbox에 allow-forms를 넣는 방법이 있어요. 화면에서만 바꿔 시험하니 틀린 값이면 email 칸으로 초점이 갔고, 맞는 값이면 미리보기가 새로 열리며 적은 값이 지워졌어요. 모든 HTML 칸에 걸리는 보안 설정이라 바꾸기 전에 따로 검토해야 해요.
- 작업 크기: 중
- 재확인: 큼 그대로. 사이트 칸에서 haneul을 적고 눌러도 초점이 버튼에 그대로 있고 콘솔에 Blocked form submission만 남아서, 칸이 시킨 유일한 실험이 안 돼요. 12쪽과 README 실습 3은 옳게 설명하고 내 컴퓨터에서는 검사가 되니 심각은 아니에요.

### 작음 · rh-1-58-html-forms-7 · `training/58-html-forms/README.md:73`

- 원문: `` Live Preview로 `contact.html`을 열어요. ``
- 문제: Show Preview로 열면 보내기 전부터 주소 뒤에 `?vscode-livepreview=true`가 붙어 있을 수 있어요. 이 강의는 `?` 뒤를 "여기부터 보낸 값"이라고 가르쳐서, 보내지도 않은 값이 왜 있는지 헷갈려요. 1강에서 넣은 F5로 Chrome을 열면 붙지 않는데 그렇게 하라는 말이 없어요.
- 근거(추론): 설치된 Live Preview 0.4.20의 코드(out/extension.js, launchFileInEmbeddedPreview)는 VS Code에 통합 브라우저 명령이 있으면 `?vscode-livepreview=true`를 붙여 열고, 이 설정의 기본값은 켜짐이에요. VS Code 1.151.1에 그 명령이 있어요. VS Code 창에서 직접 보지는 못했어요.
- 고칠 방법: "1강처럼 F5로 Chrome을 열어 확인해요. VS Code 안 미리보기의 `?vscode-livepreview=true`는 확장이 붙인 값이에요"를 적어요.
- 작업 크기: 소
- 재확인에서 새로 찾은 결함이에요.

### 작음 · 58-4 · `training/58-html-forms/README.md:148`

- 원문: `<p>별명 <input type="text" name="nickname" required /></p>`
- 문제: 실습 3에서 칸마다 label을 붙이라고 가르친 뒤 실습 5의 별명 칸에는 label이 없어요. 글자를 눌러도 칸이 안 골라지고, 화면 낭독기도 칸 이름을 못 읽어요.
- 근거(실행): Chromium에서 이 칸의 labels 수가 0이었어요. README 108~118줄의 label 설명과 대조했어요.
- 고칠 방법: `<label for="nickname">별명</label>`과 `id="nickname"`을 넣어요.
- 작업 크기: 소

### 작음 · 58-5 · `training/58-html-forms/slides/num.html:11`

- 원문: `숫자 말고 다른 글자는 칸에 들어가지 않고`
- 문제: Chrome의 number 칸에는 e, +, -, 점도 들어가요. 1e2처럼 적히는 걸 보면 설명과 달라 보여요.
- 근거(실행): Chromium number 칸에 `ab한1e2`를 치니 `1e2`가 들어갔어요.
- 고칠 방법: "숫자가 아닌 글자는 거의 들어가지 않고(e, +, -는 돼요)"로 고쳐요.
- 작업 크기: 소

### 작음 · 58-6 · `training/58-html-forms/slides/post.html:21`

- 원문: `숨겨야 하는 값은 post로 보내요.`
- 문제: post면 값이 안전하게 숨겨진다고 읽혀요. 주소창과 방문 기록에 안 남을 뿐이고, 보내는 길에서 가려 주는 것은 https예요.
- 근거(공식문서): MDN "Sending form data"는 https 주소로 보낼 때 데이터가 암호화된다고 적어요(developer.mozilla.org/en-US/docs/Learn_web_development/Extensions/Forms/Sending_and_retrieving_form_data, 확인 2026-12-22). 24쪽 화면과 노트에는 https가 없어요.
- 고칠 방법: 노트에 "보내는 길에서 가려 주는 건 https 주소예요" 한 문장을 더해요.
- 작업 크기: 소

### 작음 · rh-1-58-html-forms-5 · `training/58-html-forms/slides/x-contact.html:18`

- 원문: `오늘 배운 칸을 모두 썼어요.`
- 문제: 이 페이지에는 password, number, date, checkbox 칸이 없어요. 오늘 배운 칸을 모두 썼다는 말이 사실과 달라요.
- 근거(원문대조): README 170~219줄의 `contact.html`에 나오는 칸은 text, email, select, radio, textarea예요. 나머지는 32쪽 주문서와 11쪽에만 있어요.
- 고칠 방법: "글자 칸, 고르는 칸, 여러 줄 칸을 한 페이지에 모았어요"처럼 실제 쓴 칸으로 적어요.
- 작업 크기: 소
- 재확인에서 새로 찾은 결함이에요.

### 작음 · rh-1-58-html-forms-6 · `training/site/components/experiments/labs.mjs:433`

- 원문: `같은 키의 값을 모두 받을 때 getAll을 써요.`
- 문제: 직접 해 보기 화면이 자바스크립트의 `FormData`와 `getAll`을 설명 없이 보여 줘요. 자바스크립트는 다음 과목이라 수강생은 이 줄이 무엇인지 알 수 없어요.
- 근거(화면): 사이트 58강 직접 해 보기 화면에 `getAll("add") → ["shot"]`와 "폼에서 실제 FormData를 읽어요"가 보여요. curriculum.json에서 자바스크립트는 66강부터예요.
- 고칠 방법: `add=shot`처럼 이 강의에서 배운 주소 모양만 남기거나, `getAll`은 나중에 배우는 읽는 방법이라고 한 줄 적어요.
- 작업 크기: 소
- 재확인에서 새로 찾은 결함이에요.

## 시맨틱 태그로 페이지 구성하기

`training/59-html-semantic` · 판정 `보강` · 실행 확인 `일부`

실행 메모: 예제 네 개와 오류 여섯 가지를 vnu-jar 26.12.17(Java 17)로 검사했고 문구가 적힌 것과 같아요. 낭독기 구조와 p 안 div가 쪼개지는 모양도 Chromium으로 확인했어요. validator.w3.org에 직접 붙여 넣는 것은 바깥에 올리는 일이라 하지 않았고, 실제 화면 낭독기로 듣는 것도 실행하지 않았어요.

공통 문제 표시: R1, R2, R3, R4, R6

### 심각 · 59-1 · `training/59-html-semantic/slides/choose.html:12`

- 원문: `맞는 이름이 있으면 그 태그, 없으면 div예요. 헷갈리면 검사기가 알려 줘요.`
- 문제: 검사기는 태그를 알맞게 골랐는지 알려 주지 않아요. main 두 개나 제목 없는 section 같은 규칙 위반만 잡아요. 수강생은 메뉴를 aside로, 저작권을 header로 감싸도 No errors found를 보고 맞게 골랐다고 판단해요. 같은 장 노트도 "5파트의 검사기가 잘못 쓴 곳을 알려 줘요"라고 하고, 25~35쪽과 README에도 검사기의 한계를 말하는 곳이 없어요. 28쪽에서 제목 없는 section을 div로 바꾸라고 알려 주는 것만 맞는 경우예요.
- 근거(실행): 검사기와 같은 엔진(vnu-jar 26.12.17)으로 돌렸어요. div로만 묶은 examples/profile-div는 Error와 Warning이 0건이었어요. 완성본에서 nav와 aside, header와 footer를 서로 바꾸고 article을 div로 바꾼 파일도 0건이었어요.
- 고칠 방법: "검사기는 규칙을 어긴 곳만 알려 줘요. 태그를 알맞게 골랐는지는 이 표로 스스로 확인해요"로 고쳐요. 25쪽에 일부러 잘못 고른 파일도 통과하는 예를 보여 주면 좋아요.
- 작업 크기: 소
- 재확인: 심각 그대로. 완성본의 태그를 일부러 잘못 바꾼 파일 여덟 가지가 모두 정답과 똑같이 No errors found로 나왔어요. 검사기가 알려 준 건 제목 없는 section과 article뿐이라, 이 말을 믿으면 틀린 태그를 맞게 골랐다고 판단해요.

### 큼 · 59-2 · `training/59-html-semantic/README.md:25`

- 원문: `5강까지 따라 한 내 파일이 있으면 그 파일을 써도 돼요.`
- 문제: 5강까지 따라 한 파일에는 "소개", "공부 일기"(h3와 p), "요즘 듣는 노래"가 없어요. 실습 3~5단계가 이 칸들을 감싸라고 해서 내 파일로는 article과 aside를 붙일 곳이 없어요. 시작 파일을 쓰면 반대로 5강의 메시지 보내기 링크와 3강의 figure가 사라져요. 31쪽은 div를 바꾸라고 하는데 두 파일 모두 div가 없어요.
- 근거(원문대조): README 54~58을 순서대로 만든 index.html의 h2 목록과 examples/profile-start/index.html, README 64~66줄, 4쪽을 대조했어요. 세 제목은 54~58의 README와 예제 파일 어디에도 없어요.
- 고칠 방법: 앞 강의 끝 파일과 59 시작 파일을 같게 맞추거나, 0단계로 "소개, 공부 일기, 요즘 듣는 노래를 먼저 적어요"와 그 코드를 넣어요.
- 작업 크기: 중

### 작음 · rh-2-59-html-semantic-7 · `training/59-html-semantic/README.md:17`

- 원문: `속성 id, class, lang, title의 쓰임을 구별할 수 있어요`
- 문제: 목표 넷 중 lang은 23쪽에서만 가르치고 확인 문제와 실습 칸이 없어요.
- 근거(원문대조): quiz.json 17문제와 practice.json 6칸에 lang을 묻거나 고치는 것이 없어요. id, class는 a1~a3가 물어요.
- 고칠 방법: lang="en"인 한국어 페이지를 낭독기가 어떻게 읽을지 묻는 문제를 하나 더해요.
- 작업 크기: 소
- 재확인에서 새로 찾은 결함이에요.

### 작음 · 59-6 · `training/59-html-semantic/README.md:172`

- 원문: `18장(같은 화면 비교)은 가운데 막대를 끄는 눌러 보기 장이에요.`
- 문제: 같은 화면 비교는 19쪽이에요. 강사가 18쪽을 열면 footer가 나와요.
- 근거(원문대조): slides/deck.json의 순서에서 same이 19번째, footer가 18번째예요.
- 고칠 방법: 19장으로 고쳐요.
- 작업 크기: 소

### 작음 · 59-4 · `training/59-html-semantic/practice.json:19`

- 원문: `div를 header, main, footer로 바꿔 보세요. 화면은 그대로예요.`
- 문제: 시작 코드가 이미 header, main, footer라서 바꿀 div가 없어요.
- 근거(원문대조): h59b의 goal과 code를 대조했어요.
- 고칠 방법: 시작 코드를 div 세 개로 바꿔요.
- 작업 크기: 소

### 작음 · 59-5 · `training/59-html-semantic/practice.json:52`

- 원문: `<h3>아메리카노</h3>\n <p>3,500원</p>`
- 문제: 카페 하루 아메리카노가 여기서만 3,500원이에요. 1강, 3강, 5강과 이 강의 예제 파일은 4000원이에요. 여는 시간도 1강과 2강은 아침 8시, 이 강의 예제는 9시예요.
- 근거(원문대조): 54, 56, 58, 59의 예제 파일과 README, 55의 30쪽을 대조했어요.
- 고칠 방법: 4000원과 8시로 맞춰요.
- 작업 크기: 소

### 작음 · rh-2-59-html-semantic-4 · `training/59-html-semantic/slides/choose.html:8`

- 원문: `빼도 본문을 읽는 데 문제가 없는 덤인가요?`
- 문제: "위에서부터 차례로" 물으라고 하는데 aside 질문이 5번, footer 질문이 7번이라 저작권 줄이 aside에서 먼저 "예"가 돼요. 확인 문제 t4가 바로 이 장면을 물어요.
- 근거(원문대조): 20쪽 순서대로 저작권 줄을 대입하면 1~4번은 아니요, 5번 "빼도 본문을 읽는 데 문제가 없는 덤"은 예예요. 노트는 article, aside, section 질문이 main 안에서만 쓰인다고 하지만 화면에는 그 조건이 없어요.
- 고칠 방법: footer 질문을 main 앞(3번)으로 올리거나 4~6번을 "main 안에서"로 묶어 표시해요.
- 작업 크기: 소
- 재확인에서 새로 찾은 결함이에요.

### 작음 · rh-2-59-html-semantic-6 · `training/59-html-semantic/slides/header.html:12`

- 원문: `6파트의 공부 일기 글처럼 글 하나의 머리에도`
- 문제: 노트가 6파트의 공부 일기 글에 header가 있다고 하는데 완성본의 article에는 h3와 p뿐이에요.
- 근거(원문대조): examples/profile/index.html에 header는 페이지 머리 하나뿐이에요.
- 고칠 방법: "6파트의 공부 일기 글처럼"을 빼거나 완성본 article에 header를 넣어요.
- 작업 크기: 소
- 재확인에서 새로 찾은 결함이에요.

### 작음 · 59-3 · `training/59-html-semantic/slides/lang.html:9`

- 원문: `한국어 검색에 보여 줘요`
- 문제: lang="ko"를 넣으면 검색에 한국어 페이지로 나온다고 읽혀요. Google은 lang 속성을 언어 판단에 쓰지 않아요. 낭독기와 번역 설명은 그대로 두면 되고 할 일도 달라지지 않아요.
- 근거(공식문서): Google Search Central: "We don't use any code-level language information such as lang attributes"(developers.google.com/search/docs/specialty/international/managing-multi-regional-sites, 확인 2026-12-22)
- 고칠 방법: 검색 엔진 줄을 빼고 23쪽 노트의 "검색 엔진도"를 지워요.
- 작업 크기: 소

## CSS 기초: 글꼴과 색상

`training/60-css-basics` · 판정 `보강` · 실행 확인 `일부`

실행 메모: README 3~6번 CSS를 6강 완성본에 붙여 Chromium 폭 900에서 열고 완성본과 비교했어요. tools/steps와 samples 16개, 실습 칸 12개 중 6개(c, e, i, j, k, l), Prettier 3.10.3의 Missed semicolon과 정리 결과를 실행했어요. 404 오류도 났어요. VS Code의 Live Preview와 저장할 때 정리, F12 창을 손으로 여는 단계는 화면 없는 브라우저라 못 했어요.

공통 문제 표시: R1, R2, R3, R4, R7

### 심각 · 60-1 · `training/60-css-basics/practice.json:75`

- 원문: `세 줄이 모두 같은 파랑이에요. 한 줄만 바꿔 보세요.`
- 문제: 21쪽 실습 칸이 `royalblue`, `#2459c9`, `rgb(36, 89, 201)`을 놓고 세 줄이 모두 같은 파랑이라고 적었어요. 실행하면 첫 줄만 더 밝은 파랑이에요. "같은 색을 이름, #hex, rgb()로 적는다"를 배우는 칸이라 수강생은 royalblue가 #2459c9라고 잘못 외우거나, 다르게 보이는 화면을 자기 실수로 알아요. 21쪽 슬라이드는 tomato, #ff6347, rgb(255, 99, 71)로 맞게 적혀 있어요.
- 근거(실행): 실습 코드를 그대로 열어 getComputedStyle로 읽은 color: .a rgb(65, 105, 225), .b rgb(36, 89, 201), .c rgb(36, 89, 201). Chromium(playwright), run/css-1
- 고칠 방법: 코드의 세 값을 슬라이드와 같은 tomato, #ff6347, rgb(255, 99, 71)로 바꾸고 문구를 "세 줄이 모두 같은 토마토색"으로 고쳐요. 파랑을 쓰려면 royalblue, #4169e1, rgb(65, 105, 225)로 맞춰요.
- 작업 크기: 소
- 재확인: 심각 그대로. 실습 칸 코드를 그대로 Chromium에 넣으면 이름 줄은 rgb(65, 105, 225), 나머지 두 줄은 rgb(36, 89, 201)이라 셋이 같은 파랑이 아니에요. 색 표기를 서로 바꿔 읽는 것이 학습 목표인데 그 목표의 실습 칸이 틀린 짝을 가르치고, 이 칸을 바로잡는 말은 강의에 없어요.

### 큼 · 60-3 · `training/60-css-basics/README.md:67`

- 원문: `` `header`에 `background-color`, `footer`에 `text-align: center`를 적어요. ``
- 문제: 실습 5~6번은 속성 이름만 있고 값이 없어요. 완성 파일의 `nav a`(파란색, 밑줄 없음), `h2`(30px), `#contact`(주황), `.hello`와 `footer`의 글자색은 단계에 아예 없어요. 바로 아래 "완성한 모양" 코드(72~92줄)도 링크한 완성 파일과 달라요. 단계에 없던 `#contact`가 나오고 header, footer, nav a, h2는 빠졌어요. 혼자 따라 한 사람은 밑줄 있는 메뉴와 24px 제목으로 끝나고, 8강부터 나오는 화면과 달라요.
- 근거(실행): 실습 3~6번만 적은 CSS와 완성 CSS를 열어 비교했어요. nav a 밑줄 underline과 none, h2 24px과 30px, #contact rgb(29, 35, 48)과 rgb(178, 106, 0), footer 글자색 rgb(29, 35, 48)과 rgb(106, 113, 128)로 달라요(값이 없는 header 바탕은 슬라이드 값을 넣었어요). Chromium(playwright), run/css-1
- 고칠 방법: 5~6번에 값을 적고, nav a, h2, #contact 단계를 하나 더해요. 72~92줄 코드는 완성 파일 38줄과 똑같이 두거나 빼고 링크만 남겨요.
- 작업 크기: 소

### 큼 · 60-2 · `training/60-css-basics/quiz.json:305`

- 원문: `` `head`에 `link` 한 줄만 늘었어요 ``
- 문제: 문제 r1의 정답과 해설, 32쪽 화면 맨 아래 문장(slides/x-profile.html:11)이 HTML은 link 한 줄만 늘었다고 해요. 실제로는 인사말 `<p>`에 `class="hello"`도 더해야 하고, README 실습 4번과 32쪽 노트는 그렇게 적혀 있어서 같은 강의 안에서 말이 달라요. 실습을 그대로 한 수강생은 자기가 고친 것과 다른 문장을 정답으로 골라야 해요. 7쪽(slides/link.html:10)의 같은 문장은 link만 붙이는 단계의 설명이라 그 자리에서는 틀리지 않지만 같이 다듬는 편이 나아요. 8강 README:173(강사용)에도 같은 문장이 있어요.
- 근거(실행): 6강 완성 HTML에 7강 완성 CSS만 붙여 Chromium으로 열면 header p가 16px, 400, rgb(29, 35, 48)이고, class를 붙인 완성본은 22px, 700, rgb(74, 82, 98)이에요. 바로잡는 자리: README.md:65 "인사말 <p>에 class="hello"를 붙이고", 12쪽 index.html 18줄 <p class="hello">, 32쪽 노트 "link 한 줄과 인사말 p에 class 하나만 더했어요"(사이트에서는 접힌 발표자 노트). 작업 폴더 run/review-rv-web/css
- 고칠 방법: 정답을 "`head`에 `link` 한 줄을 넣고 인사말 `p`에 `class="hello"`를 붙였어요"로 바꾸고, 해설과 7쪽, 32쪽 문장, 8강 README:173도 같이 고쳐요.
- 작업 크기: 소
- 재확인: 심각에서 큼으로 바꿈. 정답 문장은 사실과 달라요(link만 더하면 인사말이 16px, 굵기 400 그대로예요). 하지만 README 실습 4번, 12쪽 코드, 32쪽 노트가 class를 붙이라고 바르게 알려 줘서 실습은 막히지 않고, 나머지 보기 셋이 분명히 틀려서 정답을 고르는 데도 지장이 없어요.

### 작음 · 60-6 · `training/60-css-basics/README.md:98`

- 원문: `| 명령 | 하는 일 |`
- 문제: 20쪽에서 배우고 문제 f3에도 나오는 `text-decoration: none`이 학습 목표(18줄)와 명령어 요약에 없어요. 36쪽 화면은 배운 속성이 여덟 개라고 하는데 목표에는 일곱 개만 있어요. 묶어서 고르기(`h1, h2`)와 안쪽 고르기(`nav a`)도 요약 표에 빠졌어요.
- 근거(원문대조): README 18줄, 98~111줄과 slides의 36쪽 화면을 대조했어요.
- 고칠 방법: 목표에 text-decoration을 더하고, 요약 표에 `text-decoration: none;`, `h1, h2 { }`, `nav a { }` 세 줄을 넣어요.
- 작업 크기: 소

### 작음 · rh-2-60-css-basics-7 · `training/60-css-basics/README.md:117`

- 원문: `F12 Console에 404가 떠요`
- 문제: "아무것도 안 바뀌어요"의 원인이 파일 이름 하나뿐이에요. link 줄을 빠뜨리거나 rel="stylesheet"를 빼먹어도 같은 화면인데 이때는 404가 없어서 표대로 찾으면 답이 안 나와요.
- 근거(실행): Chromium에서 link 줄을 지운 페이지와 rel을 뺀 페이지는 style.css 요청 자체가 없고 Console이 비어 있어요.
- 고칠 방법: "404가 없으면 link 줄과 rel=\"stylesheet\"가 있는지 봐요"를 해결 칸에 더해요.
- 작업 크기: 소
- 재확인에서 새로 찾은 결함이에요.

### 작음 · rh-2-60-css-basics-4 · `training/60-css-basics/slides/hex.html:10`

- 원문: `계산 결과는 개발자 도구가 알려 줘요`
- 문제: 목표는 색을 "서로 바꿔 읽어요"인데 16진수 두 자리를 숫자로 바꾸는 법도, 개발자 도구의 어디에서 형식을 바꾸는지도 없어요.
- 근거(원문대조): 22쪽은 24, 59, c9의 결과만 보여 주고 24쪽과 35쪽에도 색 표기를 바꾸는 조작이 없어요.
- 고칠 방법: Styles 칸의 색 네모를 Shift를 누른 채 누르면 표기가 바뀐다는 한 줄을 확인해 더하거나, 목표를 "같은 색인지 알아볼 수 있어요"로 낮춰요.
- 작업 크기: 소
- 재확인에서 새로 찾은 결함이에요.

### 작음 · 60-5 · `training/60-css-basics/slides/sel-id.html:4`

- 원문: `<h2 id="contact">연락처</h2>`
- 문제: 13쪽 HTML 칸의 줄 번호가 10과 66인데 내 파일에서는 14번과 80번 줄이에요. 줄 번호로 찾으면 다른 줄이 나와요.
- 근거(원문대조): grep -n으로 읽은 줄: 60 examples/profile/index.html 14, 80줄. 59 완성본은 13, 79줄.
- 고칠 방법: 줄 번호를 14와 80으로 고치거나 번호를 빼요.
- 작업 크기: 소

### 작음 · 60-4 · `training/60-css-basics/slides/size-color.html:10`

- 원문: `px는 화면의 점 하나예요.`
- 문제: 요즘 노트북과 휴대폰은 1px을 화면 점 여러 개로 그려요. 지금은 할 일이 달라지지 않지만, 11강에서 휴대폰 폭이 390px이라고 할 때 헷갈려요. 8강 f12.html:14, 11강 units.html:10에도 같은 말이 있어요.
- 근거(공식문서): MDN length: 고해상도 화면에서는 CSS 1px이 기기 점 여러 개를 뜻한다고 적혀 있어요. https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Values/length (2026-12-22 확인)
- 고칠 방법: "px는 CSS가 쓰는 기본 길이예요. 화면에 따라 점 하나나 여러 개로 그려요"로 바꿔요. 세 강의를 같은 문장으로 맞춰요.
- 작업 크기: 소

### 작음 · rh-2-60-css-basics-8 · `training/60-css-basics/slides/style-file.html:14`

- 원문: `저장할 때 모양이 바뀌면 문법이 맞다는 뜻이에요`
- 문제: 노트는 저장했는데 모양이 안 바뀌면 문법이 틀렸다는 신호라고 하는데, 이미 정리된 파일도 안 바뀌고 속성 이름 오타는 정리가 잘 돼요. 화면만 믿으면 맞는 파일을 의심하거나 오타를 놓쳐요.
- 근거(실행): Prettier 3.10.3으로 정리된 style.css를 다시 정리하면 달라지는 것이 없고, colour: red;는 오류 없이 정리돼요. 세미콜론이 빠지면 Missed semicolon으로 멈추는 것은 맞아요.
- 고칠 방법: "한 줄로 붙여 썼는데 저장해도 그대로면 문법을 확인해요. 속성 이름 오타는 Prettier가 못 찾아요"로 좁혀요.
- 작업 크기: 소
- 재확인에서 새로 찾은 결함이에요.

### 작음 · rh-2-60-css-basics-6 · `training/60-css-basics/slides/x-devtools.html:13`

- 원문: `안 먹는 규칙은 줄이 그어져요`
- 문제: 줄이 그어진다고 말하지만 그림에 취소선이 하나도 없어요. 실제 화면에서는 body에서 물려받은 color에 줄이 그어지는데 그림은 그 줄을 뺐어요.
- 근거(실행): Chromium 160 개발자 도구에서 .hello를 고르니 Inherited from body 칸의 color: #1d2330에 취소선이 있어요. 슬라이드 그림에는 font-family와 line-height만 있어요.
- 고칠 방법: 그림에 취소선이 그어진 color: #1d2330 줄을 넣어요.
- 작업 크기: 소
- 재확인에서 새로 찾은 결함이에요.

## 박스 모델: 여백과 테두리

`training/61-css-box-model` · 판정 `보강` · 실행 확인 `일부`

실행 메모: README 2~5번을 7강 완성본에 이어 붙여 폭 900에서 열고 완성본과 비교했어요. tools/samples 8개(360과 300px, 40px 겹침, solid 빠짐, 가운데 놓기)와 실습 칸 6개(c, d, e, g, h, i)를 쟀고 설명과 맞았어요. article의 테두리 2, 안쪽 16과 20, 아래 16도 맞아요. VS Code의 Live Preview와 저장할 때 정리, F12 창을 손으로 여는 단계는 화면 없는 브라우저라 못 했어요.

공통 문제 표시: R1, R2, R3, R4, R6

### 큼 · rh-2-61-css-box-model-1 · `training/61-css-box-model/slides/auto.html:15`

- 원문: `창이 900px이면 남는 180px을 90px씩 나눠요`
- 문제: 18, 19쪽의 숫자가 그 장에 실린 화면과 달라요. 14쪽에서 padding 24px을 이미 줬고 box-sizing은 22쪽에서 배우니, 장 순서대로 따라 하면 상자는 720px이 아니라 768px이고 양옆은 90px이 아니라 66px이에요. 19쪽 그림에서도 파란 머리 띠가 90px로 칠한 자리를 24px씩 덮고, 18쪽은 768px 길이의 자에 720px이라고 적었어요. 8쪽에서 배운 박스 그림으로 재 본 수강생은 자기가 틀린 줄 알아요.
- 근거(실행): Chromium 160에서 창 900px로 tools/stages/s4.css(19쪽 화면의 CSS)를 재니 main이 x 66, 폭 768이에요. s5.css(box-sizing 뒤)에서야 x 90, 폭 720이에요. 레포의 tools/out/boxes.json에도 profile-s4의 header가 [66, 0, 768, 338.7]로 적혀 있어요. 18쪽 자는 717px이고 화면 배율 840/900으로 나누면 768px이에요.
- 고칠 방법: box-sizing 규칙을 14쪽 앞이나 18쪽 앞으로 옮기고 s4a, s4 화면을 다시 찍어요. 순서를 두려면 18, 19쪽에 768px과 66px을 적고 "왜 720이 아닌지는 21쪽에서 봐요"를 더해요. README 실습 4번은 box-sizing을 함께 줘서 맞아요.
- 작업 크기: 중
- 재확인에서 새로 찾은 결함이에요.

### 작음 · 61-1 · `training/61-css-box-model/README.md:118`

- 원문: `머리와 바닥에 띠를 만들어요.`
- 문제: 완성 파일과 9강 시작 파일에 있는 `aside` 규칙(왼쪽 선 6px, 연분홍 바탕, 안쪽 여백 8px 20px)이 실습 단계에도 슬라이드에도 없어요. 단계대로 한 사람의 "요즘 듣는 노래" 칸은 민무늬인데 10강 화면에서는 분홍 칸으로 나와요.
- 근거(실행): 실습 2~5번을 7강 완성본에 이어 붙여 연 화면과 examples/profile을 요소 64개의 계산된 값으로 비교했더니 aside의 바탕색, padding, border만 달랐어요. `#a23b72`는 61~65의 README와 slides 어디에도 없어요. Chromium(playwright), run/css-1
- 고칠 방법: 실습 5번에 aside 규칙 5줄을 더해요. border-left를 처음 쓰는 자리라 한 줄 설명도 붙여요.
- 작업 크기: 소

### 작음 · rh-2-61-css-box-model-4 · `training/61-css-box-model/README.md:189`

- 원문: `14장(전후 비교)과 26장(프로필 가운데 칼럼)은`
- 문제: 14쪽이 막대를 끄는 장이라고 하는데 그림 두 장이 나란히 있을 뿐이에요. 구성 표(36줄)도 눌러 보기라고 적어서 끌어 보려는 사람이 헤매요.
- 근거(원문대조): slides/before-after.html에는 막대와 스크립트가 없고 x-profile.html에만 cmp-a, cmp-d와 script가 있어요.
- 고칠 방법: 36줄의 "(눌러 보기)"와 189줄의 14장을 빼요.
- 작업 크기: 소
- 재확인에서 새로 찾은 결함이에요.

### 작음 · rh-2-61-css-box-model-6 · `training/61-css-box-model/practice.json:52`

- 원문: `background: #fff;`
- 문제: 실습 칸 세 곳이 배우지 않은 background를 설명 없이 써요. 수업은 background-color만 가르쳐서 둘이 다른 속성인지 헷갈려요.
- 근거(원문대조): c61e, c61f, c61i가 background를 쓰고, 60강과 61강 본문과 슬라이드에는 background-color만 나와요.
- 고칠 방법: 세 칸을 background-color로 바꿔요.
- 작업 크기: 소
- 재확인에서 새로 찾은 결함이에요.

### 작음 · rh-2-61-css-box-model-3 · `training/61-css-box-model/slides/blockinline.html:14`

- 원문: `(img는`
- 문제: 표가 인라인의 예외로 img의 크기만 적어서 img의 위아래 margin도 안 먹는 것으로 읽혀요. 사진 위아래를 띄우려는 수강생이 반대로 예측해요.
- 근거(실행): Chromium에서 img에 margin-top, margin-bottom 40px을 주니 감싼 div 높이가 104px에서 184px로 늘고 다음 문단이 80px 내려가요. span은 그대로예요.
- 고칠 방법: margin 위아래 줄에도 "(img는 ✓)"를 적어요.
- 작업 크기: 소
- 재확인에서 새로 찾은 결함이에요.

### 작음 · 61-2 · `training/61-css-box-model/slides/bs-fix.html:3`

- 원문: `box-sizing: border-box를 쓰면 width가 화면 폭이에요`
- 문제: 여기서 "화면 폭"은 화면에 보이는 상자의 폭인데, 11강에서는 같은 말을 창 폭(390px)으로 써요. 제목만 보면 width가 창 전체 폭이 된다고 읽혀요. README:56, bs-problem.html:18, 문제 s2의 정답도 같아요.
- 근거(원문대조): 61 bs-fix.html:3과 64 README의 화면 폭 쓰임을 대조했어요. 실제 상자는 300px이에요(실행).
- 고칠 방법: "width가 테두리까지 잰 상자 폭이에요"로 바꾸고 나머지 세 곳도 "상자 폭"으로 맞춰요.
- 작업 크기: 소

### 작음 · 61-3 · `training/61-css-box-model/slides/recap.html:11`

- 원문: `62에서는 이 상자들을 가로로 놓는 법을 배`
- 문제: 발표자 노트가 9강을 옛 폴더 번호 62로 불러요. 수강생이 받는 examples/profile/style.css 1줄과 41줄 주석("60 챕터까지", "61-2")도 같아요. 사이트에는 7강, 8강으로만 나와요.
- 근거(원문대조): recap.html:11, examples/profile/style.css:1, 41을 대조했어요.
- 고칠 방법: "9강에서는"으로 고치고, 주석은 "7강까지", "8강 2단계"처럼 바꿔요. 이어 쓰는 62~65의 예제 CSS 주석도 같이 고쳐요.
- 작업 크기: 소

## flex로 가로 배치하기

`training/62-css-flex` · 판정 `보강` · 실행 확인 `일부`

실행 메모: README 규칙을 8강 완성본에 이어 붙여 폭 900에서 열었더니 완성본과 요소 72개가 같았어요. 단계 파일 6개와 samples 11개에서 131, 274, 213.3px을 쟀고, 390과 1440에서도 열었어요. flex: 1과 flex-grow: 1을 비교했어요. VS Code의 Live Preview와 저장할 때 정리, F12 창을 손으로 여는 단계는 화면 없는 브라우저라 못 했어요. F12의 flex 배지도 못 눌렀어요.

공통 문제 표시: R2, R4, R5, R6

### 큼 · 62-1 · `training/62-css-flex/README.md:13`

- 원문: `## 학습 목표`
- 문제: 목표 6개를 확인할 문제도, 화면에서 바로 고쳐 볼 실습 칸도 없어요. 부모에 쓰는 속성과 자식에 쓰는 속성을 가르는 것이 핵심인데 스스로 맞혀 볼 자리가 없어요. 7강과 8강에는 문제 23개와 16개, 실습 칸 12개와 9개가 있어서 여기서 갑자기 끊겨요.
- 근거(원문대조): training/62-css-flex에 quiz.json과 practice.json이 없어요(ls로 확인).
- 고칠 방법: 파트마다 2~3문제를 넣어요(li에 건 flex의 결과 고르기, column에서 가운데 놓는 속성 고르기 등). 실습 칸은 카드 세 장의 `.cards`에서 gap, justify-content, `flex: 1`을 켜고 끄게 해요.
- 작업 크기: 중

### 큼 · 62-2 · `training/62-css-flex/README.md:56`

- 원문: `` 자식에 `flex: 1`을 주면 남는 자리를 똑같이 나눠 가져요. 같은 폭 카드를 만들 때 써요. ``
- 문제: 폭이 같아지는 까닭이 틀렸어요. 18쪽 카드 셋은 273, 177, 190px과 간격 32px로 672px을 이미 다 채워서 남는 자리가 0이에요. 그런데 19쪽에서 flex: 1을 주면 셋 다 213.3px이 돼요. 설명대로라면 폭이 그대로여야 해서, 따라 하면 겪는 변화를 이해할 수 없어요. 실제로는 시작 폭을 0으로 두고 전체를 나눠요. README:19, 13쪽 grow.html:12, 19쪽 p-cards2.html:7과 노트도 같아요. 같은 폭이 된다는 결과는 맞아서 심각으로 보지 않았어요.
- 근거(실행): 카드에 flex-grow: 1만 주면 273.2, 176.9, 189.9px 그대로이고, flex: 1이면 셋 다 213.3px이에요. 13쪽 예제도 flex-grow: 1은 274, 260.2, 287.8px, flex: 1은 셋 다 274px이에요(Chromium(playwright), run/css-1). MDN flex: 숫자 하나면 `<flex-grow> 1 0%`로 풀려요. https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/flex (2026-12-22 확인)
- 고칠 방법: "내용 폭은 잊고 0에서 시작해 부모 폭을 똑같이 나눠요"로 바꿔요. 18쪽과 19쪽 사이에 "남는 자리가 0인데 왜 같아질까"를 먼저 묻고, flex-grow: 1과 나란히 놓은 화면을 보여 줘요.
- 작업 크기: 중

### 작음 · 62-3 · `training/62-css-flex/README.md:63`

- 원문: `공부 일기 글은 세 개가 되게 하나 더 써요.`
- 문제: 8강을 마친 파일에는 공부 일기 글이 하나뿐이라 두 개를 더 써야 세 개가 돼요. 3쪽 슬라이드는 "글 두 개를 더 써서"로 맞게 적었어요. 하나만 더 쓰면 카드가 둘이라 213.3px이 안 나와요.
- 근거(원문대조): `<article` 수: 61 완성본 1개, 62 완성본 3개. 3쪽 화면과도 대조했어요.
- 고칠 방법: "두 개 더 써요"로 고치고, 더할 글 두 개의 HTML을 README에 그대로 보여 줘요.
- 작업 크기: 소

### 작음 · 62-4 · `training/62-css-flex/README.md:173`

- 원문: `63(grid)은 이 챕터의 끝 모양`
- 문제: 접힌 강사용 글과 예제 CSS 주석(examples/profile/style.css:41 "61-2", 97 "62:")에 옛 폴더 번호가 남아 있어요. 예제 CSS는 수강생이 열어 봐요.
- 근거(원문대조): README:173과 examples/profile/style.css:41, 97을 대조했어요.
- 고칠 방법: "10강(grid)", "8강 2단계", "9강"으로 바꿔요.
- 작업 크기: 소

### 작음 · rh-2-62-css-flex-4 · `training/62-css-flex/slides/f12.html:14`

- 원문: `gap(빗금)이 그려져요`
- 문제: 실제 배지를 누르면 gap뿐 아니라 연락처 오른쪽의 남는 자리에도 빗금이 그려져요. 크롬 화면을 보고 그렸다는 그림에는 없어서 남는 자리까지 gap으로 읽을 수 있어요.
- 근거(실행): Chromium 160 개발자 도구에서 ul의 flex 배지를 누르고 찍으니 홈과 소개, 소개와 연락처 사이 24px과 연락처 뒤 부모 끝까지 모두 빗금이에요.
- 고칠 방법: 그림에 남는 자리 빗금을 더하고 "gap과 남는 자리(빗금)"라고 적어요. README:115도 같아요.
- 작업 크기: 소
- 재확인에서 새로 찾은 결함이에요.

### 작음 · rh-2-62-css-flex-5 · `training/62-css-flex/slides/setup.html:12`

- 원문: `공부 일기`
- 문제: 편집기 줄 번호가 소개 21~27 다음에 공부 일기 28~35로 이어지는데 실제 파일에서는 사이에 할 줄 아는 것과 시간표가 있어요. 28번 줄을 찾으면 다른 칸이 나와요.
- 근거(원문대조): examples/profile/index.html에서 소개 묶음은 23~26줄, 공부 일기 묶음은 76~89줄이고 28~29줄은 할 줄 아는 것이에요.
- 고칠 방법: 공부 일기 쪽 줄 번호를 74부터로 고치거나 사이에 줄임표를 넣어요.
- 작업 크기: 소
- 재확인에서 새로 찾은 결함이에요.

## grid로 칸 나누기

`training/63-css-grid` · 판정 `보강` · 실행 확인 `일부`

실행 메모: README 규칙과 HTML 두 곳을 9강 완성본에 적용해 열었더니 완성본과 요소 78개가 같았어요. samples 22개의 열과 행 폭, 390, 900, 1000, 1200, 1440 화면, 함정(틀린 이름, 틀린 areas, main 안의 aside, 늘어나는 aside, 남긴 8강 규칙)을 쟀고 설명과 맞았어요. VS Code의 Live Preview와 저장할 때 정리, F12 창을 손으로 여는 단계는 화면 없는 브라우저라 못 했어요. F12의 grid 배지도 못 눌렀어요.

공통 문제 표시: R2, R4, R5, R6

### 큼 · 63-1 · `training/63-css-grid/README.md:13`

- 원문: `## 학습 목표`
- 문제: 목표 7개를 확인할 문제도, 화면에서 바로 고쳐 볼 실습 칸도 없어요. 함정 여섯 가지를 "찾아 고칠 수 있어요"가 목표인데 고쳐 볼 칸이 없어요. 7강과 8강에는 문제 23개와 16개, 실습 칸 12개와 9개가 있어서 여기서 갑자기 끊겨요.
- 근거(원문대조): training/63-css-grid에 quiz.json과 practice.json이 없어요(ls로 확인).
- 고칠 방법: 파트마다 2~3문제를 넣어요(200px 1fr 1fr의 폭 계산, 낱말 수가 틀린 areas의 결과 고르기 등). 실습 칸은 `grid-template-columns`와 `grid-template-areas`의 낱말을 바꾸게 하고, 함정 하나를 고장 난 채로 줘요.
- 작업 크기: 중

### 큼 · rh-3-63-css-grid-3 · `training/63-css-grid/README.md:55`

- 원문: `자식에 쓰면 그 자식 안의 글자만 칸에 들어가서 화면이 그대로예요.`
- 문제: 글자만 든 연습용 상자에서만 맞는 말이에요. 이 강의의 카드(article 안에 h3와 p)에 grid와 repeat(3, 1fr)을 주면 화면이 그대로가 아니라 카드 안의 제목과 글이 옆 칸으로 갈라져요. 21쪽 제목과 문제 해결 표의 증상도 "그대로"라서, 내 프로필에서 같은 실수를 하면 표에서 찾지 못해요.
- 근거(실행): 프로필 완성본에서 .cards 대신 .cards article에 display: grid; grid-template-columns: repeat(3, 1fr)을 줬어요. 폭 672px 카드 안에서 h3는 x=286, p는 x=495.3에 각각 209.3px 칸으로 나란히 섰어요. flex가 남아 있으면 칸이 18.7~54px로 좁아져 카드 높이가 320px이 돼요.
- 고칠 방법: "자식 안에 글자만 있으면 그대로, 태그가 있으면 그 태그들이 칸으로 갈라져요"로 고치고, 21쪽에 카드에 잘못 준 화면을 하나 더 보여 줘요. 문제 해결 표에 "카드 안 제목과 글이 옆으로 갈라져요"를 더해요.
- 작업 크기: 중
- 재확인에서 새로 찾은 결함이에요.

### 큼 · rh-3-63-css-grid-2 · `training/63-css-grid/README.md:67`

- 원문: `규칙을 하나 더할 때마다 저장하고 Live Preview 화면이 어떻게 바뀌는지 봐요.`
- 문제: 실습을 Live Preview로만 보게 하는데, 미리보기는 편집기 옆의 좁은 창이라 이 강의 완성 CSS가 찌그러져 보여요. 카드 세 칸의 너비가 서로 달라지고 가로 스크롤까지 생기는데, 왜 그런지도 넓은 창에서 보라는 말도 없어요. 문제 해결 표에서 가로 스크롤의 원인은 "%와 gap"뿐이라 풀리지 않아요.
- 근거(실행): 완성본(examples/profile)을 Chromium으로 폭을 바꿔 쟀어요. 카드 칸이 700px 창에서 112/112/112, 640px에서 98/89/89, 600px에서 98/69.3/68.7, 570px에서 98/69.3/61.5px이고 페이지 폭이 593px이라 23px이 옆으로 밀려요(소개 글 칸은 36.7px). README:135의 "같은 너비 열 셋"과 달라요. MDN grid-template-columns: minmax() 밖의 fr은 자동 최소 너비 minmax(auto, <flex>)를 가져요(2026-12-22 확인). 설치된 Live Preview 0.4.20은 미리보기를 편집기 옆 칸에 열어요.
- 고칠 방법: 실습 머리에 "900px보다 넓은 창에서 봐요. 1강의 F5로 Chrome을 열어요"를 넣고, 좁은 창에서 칸이 찌그러지는 것은 11강에서 고친다고 적어요. 문제 해결 표에도 한 줄을 더해요.
- 작업 크기: 소
- 재확인에서 새로 찾은 결함이에요.

### 작음 · rh-3-63-css-grid-4 · `training/63-css-grid/README.md:3`

- 원문: `카드를 다섯 장으로 늘리면 flex는 줄마다 따로 나눠서 아래 줄만 넓어지고`
- 문제: 실습 1단계에서 카드를 다섯 장으로 늘린 직후의 화면과 달라요. 9강이 끝난 CSS에는 flex-wrap이 없어서 다섯 장이 한 줄에 좁게 서요. 아래 줄만 넓어지는 화면은 4쪽처럼 flex-wrap과 min-width를 더해야 나와요. 실습에는 이때 무엇이 보이는지 말이 없어요.
- 근거(실행): 9강 끝 CSS에 카드 두 장만 더해 재면 다섯 장이 한 줄에 121.6px씩 서요. 4쪽 화면은 flex-wrap: wrap과 min-width: 200px를 더한 것이에요.
- 고칠 방법: 실습 1단계 끝에 "아직 flex라서 다섯 장이 한 줄에 좁게 서요"를 적고, 머리말에는 "줄을 바꾸게 하면"을 넣어요.
- 작업 크기: 소
- 재확인에서 새로 찾은 결함이에요.

### 작음 · 63-3 · `training/63-css-grid/README.md:38`

- 원문: `` 62 flex와 grid, 57 표, 61 가운데 놓기, 62 `gap`과 `flex: 1` ``
- 문제: 구성 표가 앞 강의를 옛 폴더 번호로 불러요. 10쪽(gap.html:12) "62 flex의 gap", 15쪽(span.html:12) "57 표의 colspan"은 슬라이드 화면에 그대로 보여요. 20쪽과 27쪽 노트도 같아요.
- 근거(원문대조): 네 파일을 grep으로 찾아 대조했어요.
- 고칠 방법: 9강, 4강, 8강으로 바꿔요.
- 작업 크기: 소

### 작음 · 63-2 · `training/63-css-grid/slides/e-child.html:4`

- 원문: `.wrap > div`
- 문제: 21쪽 함정 코드가 `>` 선택자를 설명 없이 써요. 7강은 태그, class, id, 쉼표, 띄어쓰기만 가르쳤어요. 4쪽(why.html:16)의 `min-width`도 여기서 처음 나오는데 설명이 없어요. 두 장 모두 보여 주기만 하는 코드라 할 일은 달라지지 않아요.
- 근거(원문대조): scope/60-css-basics.md의 선택자 목록과 54~62 README를 grep으로 찾았어요. `>` 선택자와 min-width를 가르친 곳이 없어요.
- 고칠 방법: `.wrap > div`는 배운 `.wrap div`로 바꾸고, 4쪽에는 "min-width는 이보다 좁아지지 않게 막아요" 한 줄을 더해요.
- 작업 크기: 소

### 작음 · rh-3-63-css-grid-6 · `training/63-css-grid/slides/e-typo.html:12`

- 원문: `행과 열이 하나씩 늘어서`
- 문제: 24쪽 노트는 이름을 틀리면 행과 열이 하나씩 는다고 하는데, 실제로는 둘씩 늘어요(그중 하나는 0px). 배지로 선을 세어 보면 노트와 달라요.
- 근거(실행): 이름을 틀린 화면에서 계산된 열은 517px 200px 0px 87px, 행은 80 80 80 0 80px이에요.
- 고칠 방법: "areas에 없는 이름이라 행과 열이 새로 생겨서"처럼 개수를 빼고 적어요.
- 작업 크기: 소
- 재확인에서 새로 찾은 결함이에요.

### 작음 · rh-3-63-css-grid-5 · `training/63-css-grid/slides/rows.html:11`

- 원문: `첫 행 140px, 둘째 행 60px이에요.`
- 문제: 13쪽 오른쪽 코드에는 왼쪽 코드에 있던 gap 줄이 없는데 화면은 칸 사이가 벌어져 있어요. 코드를 그대로 치면 화면과 달라요.
- 근거(실행): 샘플 화면을 재면 둘째 행이 y=180에서 시작해요(판 위 여백 24 + 첫 행 140 + 간격 16). 화면 CSS에는 gap: 16px이 들어 있어요.
- 고칠 방법: 코드 칸에 gap: 16px; 한 줄을 넣어요.
- 작업 크기: 소
- 재확인에서 새로 찾은 결함이에요.

## 반응형 화면 만들기

`training/64-css-responsive` · 판정 `보강` · 실행 확인 `일부`

실행 메모: README 다섯 단계를 10강 완성본에 적용했더니 390, 700, 1280에서 완성 CSS와 줄까지 같았어요. 320~1440 아홉 폭에서 가로 넘침이 없었고, 휴대폰 흉내(isMobile, 390)로 viewport 없음 980, 완성본 390을 쟀어요. viewport만 넣은 폭은 594로, 교안의 607과 글꼴 차이만큼 달라요. 함정 CSS 3개, em과 rem도 쟀어요. VS Code의 Live Preview와 저장할 때 정리, F12 창을 손으로 여는 단계는 화면 없는 브라우저라 못 했어요. 진짜 휴대폰과 F12 기기 툴바는 못 써 봤어요.

공통 문제 표시: R2, R4, R5, R6

### 심각 · 64-1 · `training/64-css-responsive/README.md:56`

- 원문: `` `em`은 부모 글자 크기 ``
- 문제: 글자 크기에 쓸 때만 맞는 말이에요. padding이나 width에 쓴 em은 그 태그 자신의 글자 크기를 따라가요. 10쪽 표(units.html:25~27)는 하필 `padding: 0.5em`을 예로 들고 "부모 글자"라고 적어서, 글자 20px인 버튼의 여백을 8px로 예상하게 돼요. 실제는 10px이에요. 14쪽 노트의 "버튼 안쪽 여백처럼 글자 크기에 맞춰 같이 커져야 하는 곳"이라는 조언과도 어긋나요.
- 근거(실행): 부모 16px, 자신 20px인 p에 `padding: 0.5em; width: 10em`을 주면 padding 10px, width 200px이에요(Chromium(playwright), run/css-1). MDN length: em은 그 요소의 계산된 font-size이고, font-size에 쓸 때만 물려받은 값이에요. https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Values/length (2026-12-22 확인)
- 고칠 방법: 표를 "em | 그 태그의 글자 크기의 몇 배(font-size에 쓰면 부모 글자)"로 고쳐요. README:56, 10쪽 노트, 14쪽 제목 아래 설명도 맞추고, 14쪽에 padding: 0.5em이 글자를 따라 커지는 버튼 한 쌍을 더해요.
- 작업 크기: 소
- 재확인: 심각 그대로. 부모 글자를 따르는 것은 font-size에 쓸 때뿐인데, 10쪽 표는 padding: 0.5em을 예로 들고 부모 글자라고 적었어요. 부모 16px, 자기 글자 32px인 상자로 재면 padding이 8px이 아니라 16px이고(MDN length 문서도 그 요소의 font-size라고 설명해요, 2026-12-22 확인), 단위가 무엇을 따라가는지 말하는 것이 학습 목표예요.

### 큼 · 64-2 · `training/64-css-responsive/README.md:13`

- 원문: `## 학습 목표`
- 문제: 목표 7개를 확인할 문제도, 화면에서 바로 고쳐 볼 실습 칸도 없어요. 옛 글의 min-width를 부등호로 바꿔 읽는 목표도, 폭 800에서 카드가 몇 칸인지 맞히는 연습도 없어요. 7강과 8강에는 문제 23개와 16개, 실습 칸 12개와 9개가 있어서 여기서 갑자기 끊겨요.
- 근거(원문대조): training/64-css-responsive에 quiz.json과 practice.json이 없어요(ls로 확인).
- 고칠 방법: 파트마다 2~3문제를 넣어요(폭 800에서 켜지는 규칙 고르기, `(max-width: 599px)` 바꿔 읽기, em 계산 등). 실습 칸은 미리보기 폭을 끌면서 `@media` 숫자와 부등호를 바꾸게 해요.
- 작업 크기: 중

### 큼 · rh-3-64-css-responsive-3 · `training/64-css-responsive/README.md:178`

- 원문: `휴대폰에서 옆으로 밀려요`
- 문제: 옆으로 밀리는 원인에 "칸"을 넣고 해결은 max-width: 100% 하나로 적었어요. 이 강의에서 실제로 옆으로 밀린 화면(5쪽)은 260px 열과 카드 세 칸 때문이라, 표대로 고치면 하나도 줄지 않아요. 33쪽 표도 같아요.
- 근거(실행): viewport 줄만 넣은 1단계 화면을 휴대폰 모드 390px로 열면 페이지 폭이 594px이에요. img, main, aside, .cards, article에 모두 max-width: 100%를 줘도 594px 그대로이고 aside 열도 260px이에요. 기본 규칙을 한 칸(1fr)으로 바꾼 3단계에서 390px이 돼요.
- 고칠 방법: 두 줄로 나눠요. 그림이 넓으면 max-width: 100%, 칸이 넓으면 기본 규칙의 열을 1fr 하나로 바꾸고 여러 칸은 @media 안에 둬요.
- 작업 크기: 소
- 재확인에서 새로 찾은 결함이에요.

### 큼 · rh-3-64-css-responsive-4 · `training/64-css-responsive/slides/e-unit.html:9`

- 원문: `1280px 창인데 카드가 2칸이고 aside가 아래로 내려갔어요.`
- 문제: 함정 장의 브라우저 그림에 정작 봐야 할 결과가 없어요. 28쪽은 카드 2칸과 내려간 aside, 27쪽은 카드 한 칸, 29쪽 오른쪽은 카드 2칸, 20쪽은 한 줄에 1장이라고 적었는데 그림은 모두 카드 위에서 잘렸고 창의 아래 절반이 흰 바탕이에요. 오류 메시지가 없어 화면으로만 알아채야 하는 함정이라 그림이 증상을 보여 줘야 해요.
- 근거(화면): 사이트에 올라간 35쪽 화면을 모두 봤어요. 27쪽 그림은 "할 줄 아는 것"에서, 20, 28, 29쪽은 "이번 주 시간표" 근처에서 끝나요. 27쪽에 넣은 그림은 2560x760, 28쪽은 2560x1040이라 창 칸(880x740)의 절반만 채워요. 65강 28쪽은 같은 함정을 카드가 보이는 그림으로 보여 줘요. 실제 카드 칸은 재 보니 글과 같아요(1032px 한 칸, 508px 두 칸).
- 고칠 방법: 네 장의 화면을 "공부 일기" 카드가 보이게 내려서 다시 찍고, 28쪽은 aside까지 나오게 줄여요.
- 작업 크기: 중
- 재확인에서 새로 찾은 결함이에요.

### 작음 · 64-5 · `training/64-css-responsive/README.md:15`

- 원문: `63 페이지를 휴대폰으로 열면`
- 문제: 학습 목표 첫 줄이 10강을 옛 폴더 번호 63으로 불러요. 쪽 번호 63으로도 읽혀요. README:35와 2쪽 노트(toc.html:10)도 같아요.
- 근거(원문대조): 세 곳을 grep으로 찾아 대조했어요.
- 고칠 방법: "10강에서 만든 페이지"로 바꿔요.
- 작업 크기: 소

### 작음 · rh-3-64-css-responsive-6 · `training/64-css-responsive/README.md:27`

- 원문: `Live Preview 미리보기 창에는 기기 툴바가 없어요.`
- 문제: 낡은 안내예요. 지금 Live Preview는 VS Code에 든 브라우저로 열리고, 거기에는 F12 개발자 도구와 기기 흉내 내기가 있어요. F5로 Chrome을 여는 방법은 그대로 돼요.
- 근거(원문대조): 설치된 Live Preview 0.4.20은 livePreview.useIntegratedBrowser가 기본 true라 workbench.action.browser.open으로 열어요. VS Code 1.151.1에는 workbench.action.browser.toggleDeviceEmulation 명령이 있어요(도구 막대에서는 기본으로 숨어 있어요). 코드로 확인했고 화면으로는 눌러 보지 않았어요.
- 고칠 방법: "미리보기 창에서는 기기 툴바가 바로 안 보여서 F5로 Chrome 창을 열어요"로 바꾸고 문제 해결 표 마지막 줄도 맞춰요.
- 작업 크기: 소
- 재확인에서 새로 찾은 결함이에요.

### 작음 · rh-3-64-css-responsive-5 · `training/64-css-responsive/README.md:155`

- 원문: `` 카페 하루(`~/cafe-site`)도 같은 600px과 900px으로 맞춰요. ``
- 문제: 실습 7단계는 span 2를 옮기는 것만 말해요. 완성 예제에는 index.html의 viewport 줄과, 머리를 세로로 뒀다가 600px에서 가로로 바꾸는 규칙도 들어 있는데 안내가 없어요.
- 근거(실행): 카페 index.html에 viewport 줄을 빼고 완성 CSS만 넣어 휴대폰 모드로 열면 폭 980px, 세 칸으로 그려져요. 앞 강의 끝 모양과 examples/cafe-site를 비교하면 HTML 한 줄과 header 규칙이 더 달라요.
- 고칠 방법: "index.html에도 1단계의 viewport 줄을 넣고, header는 기본을 column, 600px부터 row로 바꿔요"를 더해요.
- 작업 크기: 소
- 재확인에서 새로 찾은 결함이에요.

### 작음 · rh-3-64-css-responsive-7 · `training/64-css-responsive/slides/anatomy.html:16`

- 원문: `파이썬 프로그래밍 17강에서 본 상자 안의`
- 문제: 없는 내용을 가리켜요. 파이썬 프로그래밍 17강은 미니 프로젝트(장바구니)이고, 들여쓰기로 상자 안의 상자를 설명한 강의는 6강 조건문(폴더 17-python-if)이에요.
- 근거(원문대조): curriculum의 과목 번호와 폴더 17-python-if를 견줬어요. 폴더 번호 17이 강의 번호로 잘못 옮겨진 것이에요. 화면과 노트 두 곳에 있어요.
- 고칠 방법: 화면과 노트를 "파이썬 프로그래밍 6강"으로 고쳐요.
- 작업 크기: 소
- 재확인에서 새로 찾은 결함이에요.

### 작음 · 64-4 · `training/64-css-responsive/slides/setup.html:18`

- 원문: `9강의 flex, 10강의 grid 규칙은 그대로 두고 그 위에 더해 가요.`
- 문제: 실습 3번(README:92)은 "이미 있는 규칙의 값만 고쳐요"라고 해서 서로 달라요. 25쪽 제목(compare.html:3)도 값을 그대로 둔다고 해요. 3쪽 말대로 두면 휴대폰에서 세 칸이 남아요. 25쪽 표의 8강 예 `max-width: 1080px`(compare.html:10)은 10강 값이고 8강은 720px이에요.
- 근거(원문대조): setup.html:18, compare.html:3, 10, README:92, 61 README 실습 4번을 대조했어요.
- 고칠 방법: 3쪽을 "기본 규칙은 한 칸으로 고치고, 두 칸과 세 칸은 @media로 옮겨요"로, 25쪽 8강 예를 720px로 고쳐요.
- 작업 크기: 소

### 작음 · 64-3 · `training/64-css-responsive/slides/x-profile.html:1`

- 원문: `프로필 페이지 하나가 세 화면에 맞게 바뀌어요`
- 문제: 창 폭에 따라 규칙이 켜지고 꺼지는 것이 이 강의의 중심인데 슬라이드는 세 폭의 멈춘 화면만 나란히 보여 줘요. 8~10강과 12강에 있는 눌러 보기 장이 여기만 없어요. 실습에서 기기 툴바로 폭을 직접 바꿔 보게 해서 큼으로 보지 않았어요.
- 근거(화면): 64 README에 눌러 보기 장이 없고, 61, 62, 63, 65 README에는 적혀 있어요. 30쪽 화면을 열어 봤어요.
- 고칠 방법: 폭 막대를 끌면 같은 페이지의 칸 수와 켜진 @media 줄이 같이 바뀌는 장면을 6쪽이나 30쪽에 넣어요.
- 작업 크기: 중

## CSS 정리와 마무리

`training/65-css-finish` · 판정 `보강` · 실행 확인 `일부`

실행 메모: 정리 전후(s0, s1)를 390, 700, 1280, 1440에서 찍어 비교했더니 파일이 똑같았어요. h1 64px로 바꿔도 40px인 장면, hover 색, transition 중간 색, 함정 6개, 표 두 겹 선, 중첩 CSS를 실행했어요. 실습 2번의 새 파일은 그대로 만들어 봤어요. 179줄을 손으로 옮기는 일은 제공된 s1.css로 대신했어요. VS Code의 Live Preview와 저장할 때 정리, F12 창을 손으로 여는 단계는 화면 없는 브라우저라 못 했어요.

공통 문제 표시: R2, R4, R5, R6

### 심각 · rh-3-65-css-finish-1 · `training/65-css-finish/README.md:71`

- 원문: `같은 선택자는 한 규칙으로 합치고, 줄 그어진 값은 빼요.`
- 문제: README 71줄은 줄 그어진 값을 빼라고만 하고, 어느 창 폭에서 봐야 하는지 말하지 않아요. 600px 이상 창에서는 @media에 진 휴대폰용 기본값에도 줄이 그어지고, 900px 이상에서는 body의 칸 설정까지 그어져요. 넓은 창에서 그대로 빼면 390px과 700px 화면이 겹쳐서 본문이 안 보이는데, 교안의 확인은 지금 보는 창 하나뿐이라 그 자리에서는 드러나지 않아요. 9쪽 그림에 body의 완성 모양이 있지만 @media에 진 값을 남기라는 설명은 없고, .intro와 .cards는 나오지 않아요. 33쪽 노트의 '줄이 그어진 값이 없는지 봐요'도 완성 파일과 맞지 않아요.
- 근거(실행): Chromium 160에서 CDP(CSS.getMatchedStylesForNode)로 잰 결과와 실제 개발자 도구 화면을 같이 봤어요. 11강 끝 파일에서 @media에 져서 줄이 그어진 기본값은 390px 0줄, 700px 3줄(99, 100, 105줄), 1280px 5줄(99, 100, 105, 115, 116줄)이에요. 1280px에서 다섯 줄을 모두 뺀 정리본은 1280px에서 다른 점 0개, 390px은 페이지 높이 2652px이 2003px로, 700px은 2233px이 1701px로 줄고 두 폭 모두 바닥 띠가 본문을 덮어요. 9쪽 그림을 보고 body만 지키면 700px과 1280px은 같고, 390px에서 사진 옆 글이 폭 118px로 눌려요. 완성 파일(examples/profile/style.css)도 1280px에서 같은 다섯 줄에 줄이 그어져 33쪽 노트의 '줄이 그어진 값이 없는지' 확인을 통과하지 못해요.
- 고칠 방법: 첫 제안의 '같은 폭에서 두 규칙이 겨뤄 진 값'은 1280px에서 기본값과 @media도 같은 폭에서 겨루니 헷갈려요. 'F12 기기 툴바로 폭을 390에 맞추고, 그때 줄이 그어진 값만 빼요. 넓은 창에서 @media (width >= ...) 규칙에 져서 그어진 값은 휴대폰용이니 남겨요'로 바꿔요. 390px에서 그어진 여섯 줄(14, 18, 29, 38, 43, 60줄)만 빼면 390, 700, 1280px 모두 다른 점이 0개인 것을 확인했어요. 정리 뒤에는 세 폭을 모두 보게 하고, 핵심 개념 55줄과 9쪽, 21쪽, 33쪽 노트도 같은 기준으로 맞춰요.
- 작업 크기: 중
- 재확인: 심각 그대로. 11강 끝 파일을 1280px 창의 실제 개발자 도구로 열면 휴대폰용 기본값 다섯 줄(body의 grid-template-columns와 grid-template-areas, .intro의 flex-direction과 align-items, .cards의 grid-template-columns)에도 줄이 그어지고, README 71줄대로 빼면 1280은 다른 점 0개인데 390과 700은 네 칸이 한자리(24, 24)에 겹쳐 바닥 띠가 페이지를 덮어요. 줄 그어진 값이 창 폭에 따라 달라진다는 말이 README, 슬라이드, 노트에 없고, 적힌 확인(Live Preview 화면이 그대로인지)도 넓은 창에서는 통과해서 수강생이 잘못된 파일을 맞다고 판단해요.
- 재확인에서 새로 찾은 결함이에요.

### 큼 · 65-1 · `training/65-css-finish/README.md:13`

- 원문: `## 학습 목표`
- 문제: 목표 7개를 확인할 문제도, 화면에서 바로 고쳐 볼 실습 칸도 없어요. 함정 여섯 가지를 알아보는 목표가 있는데 스스로 가려 볼 문제가 없어요. 7강과 8강에는 문제 23개와 16개, 실습 칸 12개와 9개가 있어서 여기서 갑자기 끊겨요.
- 근거(원문대조): training/65-css-finish에 quiz.json과 practice.json이 없어요(ls로 확인).
- 고칠 방법: 파트마다 2~3문제를 넣어요(어느 h1이 이기는지, header에 적은 변수를 footer가 쓰면, transition 자리 등). 실습 칸은 `:root`의 `--main`을 바꾸고 transition 줄을 `:hover` 안팎으로 옮기게 해요.
- 작업 크기: 중

### 큼 · 65-2 · `training/65-css-finish/README.md:71`

- 원문: `` 새 파일에 아래 틀을 먼저 적고, 지금 `style.css`의 규칙을 칸에 맞게 옮겨요. ``
- 문제: 새 파일을 언제 어떻게 `style.css`로 바꾸는지가 없어요. index.html은 고치지 말라고 하니(27줄) 새 파일은 화면에 연결되지 않아요. 그대로 따라 하면 "화면이 그대로인지" 보는 확인은 규칙을 빠뜨려도 통과하고, 3번에서 `--main`을 초록으로 바꿔 저장해도 화면이 그대로예요. 맨 위의 "고치는 파일은 style.css 하나"를 떠올리면 되돌아올 수 있어서 심각으로 보지 않았어요.
- 근거(실행): 11강 완성 폴더에 초록 변수를 넣은 new.css를 두고 index.html은 그대로 열었더니 h1이 rgb(36, 89, 201), header가 rgb(229, 236, 250)으로 바뀌지 않았어요. 같은 CSS를 연결하면 rgb(31, 138, 76), rgb(230, 244, 236)이에요. Chromium(playwright), run/css-1
- 고칠 방법: "지금 style.css를 style-old.css로 이름을 바꾸고, 새 style.css를 만들어요"를 첫 줄에 넣어요. 옮긴 뒤 새로 고침, 화면 비교, 빠진 규칙 찾기, 옛 파일 지우기까지 단계로 적어요.
- 작업 크기: 소
- 재확인: 큼 그대로. 새 파일을 style.css로 바꾸는 단계가 빠져서, 그대로 하면 3번에서 초록으로 바꿔도 h1이 rgb(36, 89, 201) 그대로이고, 규칙을 잘라 옮기면 스타일이 모두 사라져요. 다만 과제 문장(67줄), 3쪽, 9쪽이 결과 파일을 style.css로 적어 두어 되돌아올 실마리가 있으니 건너뛴 단계로 봐요.

### 큼 · rh-3-65-css-finish-4 · `training/65-css-finish/slides/e-typo.html:3`

- 원문: `변수 이름을 틀리면 그 줄은 없던 일이 돼요`
- 문제: 없던 일이 되는 것은 24쪽처럼 var() 없이 적은 경우예요. 변수 이름을 틀리면 그 줄이 이긴 채로 값만 비어서, 위에 적은 색으로 돌아가지 않고 투명이나 부모 색이 돼요. 이 강의는 같은 선택자가 두 번 나오는 파일을 다루니까, 제목대로 믿으면 위 규칙이 되살아날 거라고 틀리게 예측해요. 그 장의 화면과 고치는 방법은 맞아요.
- 근거(실행): 완성본에 header 배경 #e5ecfa를 적고 아래에 한 줄을 더해 쟀어요. var(--bnad)는 투명(rgba(0, 0, 0, 0)), --band는 #e5ecfa가 남아요. nav a의 color를 var(--mian)으로 적으면 링크 기본색이 아니라 본문 글자색 rgb(29, 35, 48)이에요. MDN Using CSS custom properties: "the initial or inherited value of the property is used"(2026-12-22 확인)
- 고칠 방법: 제목을 "변수 이름을 틀리면 값이 빈 채로 이겨요"처럼 바꾸고, 위에 적은 색도 안 돌아온다는 한 줄을 더해요. 24쪽에는 그 줄이 통째로 버려진다는 차이를 적어요.
- 작업 크기: 소
- 재확인에서 새로 찾은 결함이에요.

### 작음 · rh-3-65-css-finish-7 · `training/65-css-finish/README.md:67`

- 원문: `단계마다 저장하고 Live Preview 화면이 그대로인지`
- 문제: 4단계의 간격 32px은 창이 900px 이상일 때만 보이는데, 실습은 Live Preview로 어떻게 바뀌는지 보라고만 해요. 편집기 옆 미리보기는 그보다 좁아서 적어도 아무 변화가 없고, 넓은 창에서 보라는 말도 없어요. (같은 줄의 단계 번호 어긋남은 첫 기록 65-3에 있어요.)
- 근거(원문대조): 완성본의 --gap은 899px까지 24px, 900px부터 32px이에요. 16쪽도 1100px 창으로 보여 줘요.
- 고칠 방법: 4단계에 "F5로 연 Chrome 창을 900px보다 넓게 두고 봐요"를 적어요.
- 작업 크기: 소
- 재확인에서 새로 찾은 결함이에요.

### 작음 · 65-3 · `training/65-css-finish/README.md:126`

- 원문: `메뉴와 카드가 마우스에 반응하게 만들어요.`
- 문제: 완성 파일은 메뉴 간격(`nav ul`의 gap)이 24px에서 8px로 바뀌었는데 실습 5번과 17쪽에 그 말이 없어요. 3번도 24px 여섯 곳 가운데 다섯 곳만 `var(--gap)`으로 바꾼다는 말이 없어요. 12쪽은 여섯 줄을 다 고친다고 해서, 메뉴 간격까지 변수로 바꾸면 넓은 화면에서 32px로 벌어져요. 또 67줄의 "1~2단계, 3~4단계"는 여섯 단계 실습과 안 맞아요.
- 근거(원문대조): stages/s0(24px), s2(nav ul만 24px 그대로), s4(8px)와 README, var-why, var-media, hover 장을 대조했어요.
- 고칠 방법: 3번에 바꿀 자리 다섯 곳을 적고, 5번 코드에 `nav ul { gap: 8px; }`를 까닭과 함께 넣어요. 67줄은 1~2번과 3~6번으로 고쳐요.
- 작업 크기: 소

### 작음 · rh-3-65-css-finish-5 · `training/65-css-finish/slides/e-typo.html:12`

- 원문: `F12 Styles에서도 줄이 그어지지 않고 멀쩡한 줄처럼 보여요.`
- 문제: 지금 Chrome은 없는 변수 이름을 회색으로 보여 줘요. ⚠와 줄은 없지만 멀쩡한 줄과는 달라서, 찾는 방법으로 알려 줄 수 있어요.
- 근거(화면): Chromium 개발자 도구를 띄워 header를 고르면 var(--bnad)의 이름은 회색, var(--gap)과 var(--radius)의 이름은 파란색이에요.
- 고칠 방법: "⚠와 줄은 없지만 이름이 회색이에요. 있는 변수는 파란색이에요"로 바꿔요.
- 작업 크기: 소
- 재확인에서 새로 찾은 결함이에요.

### 작음 · rh-3-65-css-finish-8 · `training/65-css-finish/slides/merge.html:19`

- 원문: `body는 5번 칸에 그대로 둬요.`
- 문제: 칸 번호가 중간에 바뀌어요. 8~11쪽은 다섯 칸(5번이 화면 폭)이고, 변수 칸이 생긴 뒤와 README 실습은 여섯 칸(6번이 화면 폭)이에요. 번호가 하나씩 밀렸다는 말이 없어서 실습 때 9쪽을 보면 자리가 어긋나요. 11쪽 줄 번호도 8쪽보다 하나 작아요.
- 근거(원문대조): 8쪽은 "2 머리와 메뉴 30–56줄", 11쪽은 같은 주석이 29줄이에요. s1.css의 실제 줄은 30이에요. 28쪽과 README:52는 화면 폭이 6번이에요.
- 고칠 방법: 13쪽이나 14쪽에 "변수 칸이 맨 앞에 생겨서 번호가 하나씩 밀려요"를 넣고, 11쪽 줄 번호를 30부터로 맞춰요.
- 작업 크기: 소
- 재확인에서 새로 찾은 결함이에요.

### 작음 · 65-4 · `training/65-css-finish/slides/nest.html:9`

- 원문: `2026년 6월부터 주요 브라우저가 모두 읽어요.`
- 문제: 주요 브라우저가 모두 지원한 때는 2023년 12월이에요. 2026년 6월은 그로부터 30개월이 지나 "널리 지원"으로 분류된 때예요. 같은 장의 노트와 README:219는 맞게 적었어요. 읽기만 하는 참고 장이에요.
- 근거(공식문서): web-features nesting: baseline_low_date 2023-12-11, baseline_high_date 2026-06-11. https://raw.githubusercontent.com/web-platform-dx/web-features/main/features/nesting.yml.dist , MDN 중첩 선택자 "available across browsers since December 2023" https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Selectors/Nesting_selector (2026-12-22 확인)
- 고칠 방법: "2023년 12월부터 주요 브라우저가 모두 읽어요"로 고쳐요.
- 작업 크기: 소

### 작음 · rh-3-65-css-finish-11 · `training/65-css-finish/slides/var-basic.html:11`

- 원문: `자바스크립트 1강`
- 문제: "앞에서 배운 변수와 같은 생각이에요" 아래에 자바스크립트 1강의 const가 있어요. 자바스크립트는 다음 과목이라 아직 배우지 않았어요.
- 근거(원문대조): curriculum 순서에서 66-js-values는 65 다음이에요. 35쪽도 "다음 자바스크립트 1강부터는"이라고 해요.
- 고칠 방법: 자바스크립트 칸을 빼거나 "다음 과목에서 볼 모양"으로 따로 적어요.
- 작업 크기: 소
- 재확인에서 새로 찾은 결함이에요.

### 작음 · 65-5 · `training/65-css-finish/slides/why-map.html:45`

- 원문: `@media 안까지 세면 여섯 번이에요.`
- 문제: 화면은 body가 5곳이라고 하는데 노트는 여섯 번, 여섯 곳이라고 해요. 노트를 읽는 수강생은 하나를 더 찾게 돼요.
- 근거(원문대조): stages/s0.css에서 `body {`는 2, 42, 77, 113, 172줄로 다섯 곳이에요(grep -n).
- 고칠 방법: 노트를 "다섯 번", "다섯 곳"으로 고쳐요.
- 작업 크기: 소

### 작음 · 65-6 · `training/65-css-finish/slides/x-layout.html:17`

- 원문: `59 · 61`
- 문제: 30쪽 표의 그냥 블록 칸이 앞 강의를 옛 폴더 번호로 적어요. README:203(강사용)의 "64 그대로"와 4쪽 코드 화면의 주석 "64-2"도 같아요.
- 근거(원문대조): x-layout.html:17, README:203, 4쪽 그림을 대조했어요.
- 고칠 방법: "6강 · 8강", "11강"으로 바꿔요.
- 작업 크기: 소

## 재확인에서 뺀 것

다른 쪽이 원문을 다시 보고 결함이 아니라고 판정한 것이에요. 건수에 넣지 않았어요.

- rs54-3 `training/54-html-basics/quiz.json:104` (작음): 확인 문제가 본문 장면을 되묻는 문제예요. 한 사람이 40편 271문제를 같은 기준으로 재니 40편 모두 절반 이상이고 새 장면을 묻는 문제가 0개였어요. 강의마다의 결함이 아니라 전체에 걸친 구조 문제라서, 강의별로 세지 않고 REPORT의 되풀이 문제로 옮겼어요.
- 56-2 `training/56-html-links-images/README.md:118` (작음): 그림을 받는 링크와 내 사진을 써도 된다는 말이 3쪽에만 있다는 설명이 사실과 달라요. README "시작하기 전에"에 두 가지가 모두 있어요.
