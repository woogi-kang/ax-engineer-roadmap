# Next.js 결함 기록

교안 전체 조사 1단계 기록이에요. 등급과 판정 기준은 [판정 기준](../RUBRIC.md)에 있어요. 줄 번호는 조사를 시작한 커밋(fc011d4a) 기준이에요.

| 교안 | 실행 확인 | 심각 | 큼 | 작음 | 판정 |
| --- | --- | ---: | ---: | ---: | --- |
| Next.js 소개 (`training/94-why-nextjs`) | 일부 | 1 | 0 | 4 | 보강 |
| 설치와 프로젝트 구조 (`training/95-nextjs-setup`) | 일부 | 1 | 0 | 4 | 보강 |
| 파일 기반 라우팅 (`training/96-next-routing`) | 일부 | 1 | 0 | 2 | 보강 |
| App Router 특수 파일 (`training/97-next-special-files`) | 일부 | 1 | 0 | 3 | 보강 |
| 서버 컴포넌트와 클라이언트 컴포넌트 (`training/98-next-server-client`) | 전부 | 1 | 2 | 2 | 보강 |
| 서버에서 데이터 가져오기 (`training/99-next-fetch`) | 전부 | 0 | 1 | 1 | 보강 |
| 캐싱과 재검증 (`training/100-next-cache`) | 전부 | 1 | 3 | 1 | 보강 |
| 메타데이터와 SEO (`training/101-next-metadata`) | 전부 | 1 | 1 | 4 | 보강 |
| 이미지, 폰트, 환경 변수 (`training/102-next-assets-env`) | 일부 | 2 | 0 | 2 | 보강 |
| 빌드와 배포 (`training/103-next-deploy`) | 일부 | 1 | 1 | 4 | 보강 |
| 폼과 Server Action (`training/104-next-server-actions`) | 일부 | 2 | 2 | 4 | 보강 |
| 폼 결과와 오류 표시 (useActionState) (`training/105-next-action-state`) | 전부 | 2 | 3 | 4 | 보강 |
| 낙관적 업데이트 (useOptimistic) (`training/106-next-optimistic`) | 전부 | 1 | 1 | 5 | 보강 |
| HTTP 요청과 API 만들기 (`training/107-next-http`) | 일부 | 4 | 0 | 2 | 보강 |
| URL로 검색 상태 관리하기 (`training/108-next-url-state`) | 전부 | 0 | 2 | 3 | 보강 |
| 전역 상태 관리 (Context, Zustand) (`training/109-next-zustand`) | 전부 | 0 | 2 | 5 | 보강 |
| TanStack Query: 조회와 캐시 (`training/110-next-tanstack-query`) | 전부 | 1 | 0 | 5 | 보강 |
| TanStack Query: 변경과 미리 불러오기 (`training/111-next-query-mutation`) | 전부 | 0 | 1 | 4 | 보강 |
| 미니 프로젝트: 카페 주문 앱 (`training/112-next-cafe-order`) | 전부 | 3 | 3 | 2 | 보강 |

## Next.js 소개

`training/94-why-nextjs` · 판정 `보강` · 실행 확인 `일부`

실행 메모: 94 tools의 두 앱을 Vite 8.4.5와 Next.js 16.5.1(Node 26.14.0)에서 켜고 소스 보기, JS 끄기, 오류 두 장면, build와 start, /about metadata를 확인했어요. Node 18 장면(설치하지 않음)과 느린 휴대폰 시간(2.0초, 1.0초, 3.1초)은 재지 않았어요.

공통 문제 표시: R1, R2, R3, R4, R6, R7

### 심각 · 94-1 · `training/94-why-nextjs/README.md:54`

- 원문: `` Next.js는 손님이 주소 `/`로 오면 `app/page.tsx`가 내보낸 함수를 불러요. ``
- 문제: 완성본(npm run build, npm start)에서는 손님이 와도 이 함수를 부르지 않아요. 이 앱의 `/`는 build 때 한 번 그려 둔 Static 페이지라서요. 배우는 사람은 '손님이 올 때마다 함수가 돌아 최신 내용이 나온다'고 예상하게 돼요. 같은 말이 min_code.html(12쪽), lib_fw.html(9쪽 노트), 퀴즈 b2 해설에도 있고, 21쪽의 '미리 HTML로 만들어 둔 페이지'와 서로 어긋나요.
- 근거(실행): `Home`에 console.log를 넣고 Next.js 16.5.1로 실행했어요. `npm run build` 출력에 2번 찍히고 `/`는 ○ (Static)이었어요. `npm start` 뒤 `/`를 네 번 요청해도 로그는 0줄이었어요.
- 고칠 방법: '개발 서버에서는 열 때마다, 완성본에서는 build 때 미리 불러 둬요'로 고치고, 요청마다 도는 페이지는 뒤 강의에서 배운다고 한 줄 적어요. 12쪽, 9쪽 노트, 퀴즈 b2 해설도 같이 고쳐요.
- 작업 크기: 소
- 재확인: 심각 그대로. 강의의 next-cafe 코드에 로그를 넣어 보니 `next dev`에서는 열 때마다 `Home`이 불리지만, `next build` 뒤 `next start`에서는 `/`를 세 번 열어도 0번이고 응답은 `x-nextjs-cache: HIT`였어요. 21쪽 빌드 표의 `○ /`와도 어긋나고, 이를 바로잡는 말은 21쪽의 접힌 노트에 따로 있을 뿐이라 완성본에서 함수가 몇 번 불리는지 틀리게 예측해요.

### 작음 · 94-5 · `training/94-why-nextjs/README.md:129`

- 원문: `버전: Next.js 16.5.1(2026-12-07 공개`
- 문제: 지금 개발 서버의 오류 창에는 버전이 `16.5.1 (stale)`로 떠요. 새 버전이 나왔다는 표시인데 19쪽 그림에는 없고 설명도 없어서 처음 보는 사람은 자기가 잘못했다고 여길 수 있어요. DECK-GUIDE는 이럴 때 노트와 강사용 절에 한 줄 적으라고 해요. 95~98도 같아요.
- 근거(실행): 직접 띄운 오류 창 글자가 'Next.js 16.5.1 (stale) Turbopack'이었어요. `grep -l stale 9[4-8]-*/README.md 9[4-8]-*/slides/*.html` 결과가 없었고, DECK-GUIDE.md:32에 이 규칙이 있어요.
- 고칠 방법: 94~98의 오류 창이 나오는 장 노트와 README 문제 해결 앞에 '버전 옆 (stale)은 새 버전이 나왔다는 표시예요. 수업은 그대로 해도 돼요'를 한 줄 넣어요.
- 작업 크기: 소

### 작음 · 94-2 · `training/94-why-nextjs/practice.json:99`

- 원문: `Now using node v26.14.0 (npm v11.7.0)`
- 문제: 실행한 출력을 보여 주는 재생형 칸인데 실제 출력과 달라요. s4의 npm 버전이 80강과 실제 값(11.21.3)과 다르고, s3의 메뉴 이름 grep은 네 줄이 아니라 여덟 줄이 나와요. s2의 `ls app`에는 10쪽 화면에 있는 favicon.ico가 빠져 있어요.
- 근거(실행): Node v26.14.0의 `npm -v`는 11.21.3이에요. `curl -s localhost:5411 | grep -oE "아메리카노|라떼|모카|녹차"`은 개발 서버와 완성본에서 모두 8줄이었어요(이름이 화면 HTML과 뒤쪽 스크립트에 한 번씩 들어가요).
- 고칠 방법: 세 칸을 다시 실행해 출력을 그대로 옮겨요. s3은 `| sort -u`를 붙이면 네 줄로 깔끔해져요.
- 작업 크기: 소

### 작음 · 94-4 · `training/94-why-nextjs/slides/lib_fw.html:19`

- 원문: `왼쪽은 React 3강에서 읽은 my-cafe의 main.tsx예요`
- 문제: 9쪽 왼쪽 코드의 강조 띠가 한 줄 위로 밀려 있어요. `createRoot`부터 `</StrictMode>`까지(6~9번 줄)를 덮어야 하는데 빈 5번 줄부터 8번 줄까지 덮어요.
- 근거(화면): shots/94-why-nextjs/09.jpg와, 애니메이션이 끝난 뒤 직접 찍은 화면에서 모두 5~8번 줄에 띠가 있었어요.
- 고칠 방법: 띠의 top을 코드 한 줄만큼 내려요.
- 작업 크기: 소

### 작음 · 94-3 · `training/94-why-nextjs/slides/x_move.html:9`

- 원문: `4강`
- 문제: index.html의 title과 lang이 app/layout.tsx로 가는 이야기를 4강에서 배운다고 가리켜요. 실제로는 2강(95 README 6번)에서 고치고, 4강(97)에는 metadata가 나오지 않아요. 22쪽 노트의 'metadata는 4강에서'도 같아요.
- 근거(원문대조): 95-nextjs-setup/README.md의 '6. `app/layout.tsx`에서 탭 이름과 언어를 바꿔요'와 97 README 전체를 대조했어요. 97에는 metadata라는 말이 없어요.
- 고칠 방법: 24쪽의 4강을 2강으로 바꾸고, 22쪽 노트는 metadata를 자세히 다루는 강의 번호로 고쳐요.
- 작업 크기: 소

## 설치와 프로젝트 구조

`training/95-nextjs-setup` · 판정 `보강` · 실행 확인 `일부`

실행 메모: create-next-app 16.5.1로 새 프로젝트를 만들고 README 5~8번과 오류 다섯 가지를 실행했어요. 대문자 이름, 겹치는 폴더, 서버 두 번 켜기, export default, 경로 오타는 적힌 문장 그대로였어요. 3000번 포트가 필요한 3001 안내와 Node 18 장면, Windows 명령, 질문 화면을 손으로 고르는 일은 하지 않았어요.

공통 문제 표시: R1, R2, R3, R4, R7

### 심각 · 95-1 · `training/95-nextjs-setup/README.md:210`

- 원문: `` 7. React 6강에서 만든 `src/components` 폴더를 `next-cafe` 맨 위에 `components`로 복사하고 ``
- 문제: 이 순서까지 온 사람의 `my-cafe`는 React 14강까지 고친 상태예요(94 README도 그렇게 말해요). 그 `components` 폴더를 복사하면 MenuList가 useState와 useEffect를 써서 Build Error가 나고, 8번의 `npm run build`도 멈춰요. 까닭과 고치는 법은 5강에 가야 나와요. 30쪽의 '파일은 한 글자도 안 고쳤어요'는 6강 때 파일로만 맞아요. 남은 components 폴더는 다음 강의에서도 타입 오류를 내요.
- 근거(실행): 94 tools의 React 14강 끝 모양을 복사해 그대로 따라 했어요. 화면은 500과 "You're importing a module that depends on `useEffect` into a React Server Component module."이었고, `npm run build`도 같은 문장으로 실패했어요. `tsc`는 Header의 count, MenuList의 onAdd, '../data/menu' 세 곳에서 오류를 냈어요. 강의가 실제로 쓴 tools/files/components85로 바꾸면 화면과 build가 모두 됐어요.
- 고칠 방법: 7번에 6강 모양의 Header, MenuList, Footer, OrderButton 코드를 접은 칸으로 넣고 그걸 새로 만들게 해요. '14강까지 고친 폴더를 그대로 복사하면 안 되는 까닭은 5강에서 봐요'도 적어요. 30쪽 노트도 맞춰요.
- 작업 크기: 중
- 재확인: 심각 그대로. React 7~14강이 같은 `src/components`를 계속 고쳐서, 14강 끝 모양을 복사하면 dev는 500, `next build`는 `useEffect`와 `useState` 오류 2건으로 멈췄어요. 6강 모양을 넣으면 빌드가 끝났지만, 6강 모양으로 되돌리라는 말이나 그 코드는 README와 30쪽 화면, 노트 어디에도 없어요.

### 작음 · 95-5 · `training/95-nextjs-setup/README.md:20`

- 원문: `자주 나는 오류 여섯 가지를 메시지로 알아보고 고쳐요.`
- 문제: 목표는 여섯 가지인데 문제 해결 표에는 오류가 일곱 개예요.
- 근거(원문대조): README.md:266~274 표의 줄을 셌어요. Node 18, 대문자 이름, 겹치는 폴더, 켜져 있는 서버, 쓰는 포트, export default, 경로 오타까지 7개예요.
- 고칠 방법: 일곱 가지로 고쳐요.
- 작업 크기: 소

### 작음 · 95-2 · `training/95-nextjs-setup/quiz.json:61`

- 원문: `` 꺼진 상태(`No`)로 시작하는 두 항목은 무엇인가요? ``
- 문제: 스무 문제 중 열한 문제(w3, q1, q2, q3, f3, d1, d2, c1, e1, s2, s3)가 이름을 외웠는지 묻거나 틀린 보기가 바로 보여요. 'Node.js 없이도 실행돼요', 'CSS 파일만 불러올 수 있어요', 'Prettier' 같은 보기예요. 설정을 바꿨을 때나 파일을 옮겼을 때 무슨 일이 생길지 예상하게 하는 문제는 d3, e2, e3 정도예요. 정답이 가장 긴 보기인 문제도 15개예요.
- 근거(원문대조): quiz.json의 스무 문제를 모두 풀고 보기 길이를 셌어요.
- 고칠 방법: 외우는 문제를 줄이고 '이 폴더 상태에서 주소를 열면?', 'build 뒤에 page.tsx를 고치면?', '이 오류 문장이면 어느 파일을 고칠까?'처럼 결과를 예상하는 문제로 바꿔요. 보기 길이도 맞춰요.
- 작업 크기: 중
- 재확인: 큼에서 작음으로 바꿈. 본문을 되묻는 부분은 전체 문제로 옮겼어요. 남는 것은 틀린 보기가 약한 몇 문제라 작음으로 적어요.

### 작음 · 95-3 · `training/95-nextjs-setup/slides/enode.html:10`

- 원문: `Windows는 관리자 권한 Git Bash에서 nvm use 26.14.0처럼 버전을 끝까지 적어요`
- 문제: Windows에서 Node 버전을 바꾸는 법이 곳마다 달라요. 25쪽 노트는 26.14.0까지 적으라 하고, 같은 강의 README 문제 해결 표와 80강, 94강은 `nvm use 26`이라고 해요.
- 근거(원문대조): 95 README.md:268, 80 README.md:104, 94 slides/e_node18.html:9와 대조했어요. Windows에서는 실행해 보지 않았어요.
- 고칠 방법: Windows에서 한 번 확인한 뒤 한 가지로 통일해요.
- 작업 크기: 소

### 작음 · 95-4 · `training/95-nextjs-setup/slides/install.html:14`

- 원문: `create-vite 9.4.0, Vite 8.4.1`
- 문제: 이 강의는 Vite를 실행하지 않는데 노트 열다섯 장이 출력의 근거로 create-vite와 Vite 버전을 적어요. 정작 쓴 create-next-app 버전은 빠져 있어요. 앞 강의 문구가 옮겨 온 것으로 보여요.
- 근거(원문대조): `create-vite 9.4.0`이 들어 있는 슬라이드 파일을 세니 95강에서 15개였어요. README 강사용 절에는 create-next-app 16.5.1로 실행했다고 적혀 있어요.
- 고칠 방법: 15장 노트의 괄호를 'Node.js v26.14.0, npm 11.21.3, create-next-app 16.5.1'로 바꿔요.
- 작업 크기: 소

## 파일 기반 라우팅

`training/96-next-routing` · 판정 `보강` · 실행 확인 `일부`

실행 메모: README 1~5번을 순서대로 쌓아 여덟 주소를 열고, 대문자 Page.tsx, export default 빠뜨림, await 없는 params, 숫자와 글자 비교, Link와 a의 메모 차이를 실행했어요. 글자와 오류 문장은 적힌 대로였고, Link를 눌렀을 때 요청은 2개가 아니라 5개였어요(a는 20개로 같아요. 환경 차이로 보고 결함으로 잡지 않았어요). 뒤로 가기 장면(16쪽)과 공유 장면(30쪽)은 따로 실행하지 않았어요.

공통 문제 표시: R1, R2, R3, R4, R7

### 심각 · 96-1 · `training/96-next-routing/README.md:240`

- 원문: `` `await params`를 기다리는 동안 보여 줄 화면이 없다는 알림이에요. 오류는 아니에요 ``
- 문제: 2강에서 배운 `npm run build`를 이 상태에서 치면 바로 이 까닭으로 build가 실패해요. 240번 줄의 '오류는 아니에요'와 23쪽 화면의 '오늘은 화면이 맞게 나오면 됐어요'를 믿고 완성본을 만들면 처음 보는 영어 오류를 만나고, 이 강의에는 원인을 이어 주는 말이 없어요. 204번 줄은 '오류는 아니에요'라고 적지는 않았지만 build가 멈춘다는 말이 빠져 있어요.
- 근거(실행): README 코드를 끝까지 쌓고 Next.js 16.5.1에서 `npm run build`를 쳤어요. exit 1과 'Error: Route "/menu/[id]": Next.js encountered uncached or runtime data during prerendering.', 'Export encountered an error on /menu/[id]/page: /menu/[id], exiting the build.'가 나왔어요. `[id]/loading.tsx`를 두니 알림이 사라지고 build도 exit 0으로 끝났어요. https://nextjs.org/docs/messages/blocking-prerender-dynamic 도 확인했어요(2026-12-22).
- 고칠 방법: '개발 서버에서는 화면이 나오지만 이대로 build하면 멈춰요'로 고쳐요. 4번 끝에 `[id]/loading.tsx` 한 파일을 미리 두게 하고 자세한 설명은 4강으로 넘기면 build까지 이어져요. 23쪽과 204번 줄도 같이 고쳐요.
- 작업 크기: 소
- 재확인: 심각 그대로. README를 끝까지 따라 한 상태에서 `next build`를 치면 바로 이 `await params` 때문에 `/menu/[id]`에서 종료 코드 1로 멈추고 `next start`도 켜지지 않았어요. `[id]/loading.tsx`를 두면 종료 코드 0으로 끝났고, 이 강의 어디에도 빌드가 막힌다는 말은 없어요.

### 작음 · 96-2 · `training/96-next-routing/practice.json:93`

- 원문: `5000원`
- 문제: 재생형 칸의 출력이 실제와 달라요. s3은 `5000원`이 한 덩어리로 나온다고 하지만 HTML에는 `5000<!-- -->원`으로 나뉘어 있어서 안 잡혀요. s1은 page.tsx를 만드는 단계 없이 `ls`에 page.tsx가 보여요. s4의 오류 자리 (9,22)는 26쪽 코드(9번 줄 57번째 칸)와 맞지 않아요.
- 근거(실행): `curl -s localhost:5412/menu/2 | grep -oE "라떼|5000원|오늘은 품절이에요"`를 실행하니 '라떼', '오늘은 품절이에요'가 두 번씩 네 줄 나왔고 5000원은 없었어요. 26쪽 코드에서 params.id의 id 자리를 세면 57번째이고, `const id = params.id;`로 적으면 tsc가 (9,21)을 알려 줬어요.
- 고칠 방법: 다섯 칸을 실제로 실행해 다시 옮겨요. s3은 `5000`만 찾게 하고 s1에는 파일을 만드는 명령을 넣어요.
- 작업 크기: 소

### 작음 · 96-3 · `training/96-next-routing/slides/x_map.html:5`

- 원문: `app/about/page.tsx`
- 문제: 28쪽은 '모든 페이지에 메뉴 줄'을 넣은 뒤의 모음 그림인데 /about 화면에만 위쪽 메뉴 줄이 없어요. 3파트에서 한 일이 안 된 것처럼 보여요.
- 근거(화면): shots/96-next-routing/28.jpg에서 여섯 화면 중 /about만 갈색 메뉴 줄이 없어요. 같은 코드를 띄우면 /about에도 메뉴 줄이 나왔어요.
- 고칠 방법: 메뉴 줄이 있는 상태로 /about을 다시 찍어 바꿔요.
- 작업 크기: 소

## App Router 특수 파일

`training/97-next-special-files` · 판정 `보강` · 실행 확인 `일부`

실행 메모: README를 3강 끝 상태에 이어 쌓아 개발 서버와 완성본에서 확인했어요. 2초 기다림, 1 Issue, loading, 오류와 다시 시도, notFound, 없는 주소, 대문자 Loading.tsx(Mac에서도 무시돼요), 루트 레이아웃 오류 두 가지가 모두 재현됐어요. 11쪽의 폴더 안 layout은 코드만 읽었어요.

공통 문제 표시: R1, R2, R3, R4, R6, R7

### 심각 · 97-1 · `training/97-next-special-files/practice.json:100`

- 원문: `HTTP/1.1 404 Not Found`
- 문제: 24쪽 실습 칸이 `curl -I /menu/99`의 결과를 404라고 보여 주는데 실제로는 200이에요. loading.tsx가 있으면 안내 화면을 먼저 보내면서 상태 번호가 200으로 정해지기 때문이에요. 배우는 사람은 notFound()가 늘 404를 준다고 믿게 되고, 상태 번호로 없는 메뉴를 가려내는 코드를 짜면 틀려요. 본문에도 이 차이가 없어요.
- 근거(실행): README 끝 상태에서 `curl -sI localhost:5412/menu/99`와 완성본 5413 모두 'HTTP/1.1 200 OK'였어요. loading.tsx를 모두 빼면 404, `/nothing`은 늘 404였어요. https://nextjs.org/docs/app/api-reference/file-conventions/not-found (수정일 2026-11-23, 확인 2026-12-22)도 보내기가 시작된 뒤에는 200으로 남고 noindex 표시를 넣는다고 적어요.
- 고칠 방법: 출력을 200으로 바로잡고, 24쪽이나 25쪽에 '/menu/99는 200, /nothing은 404'를 나란히 놓아 까닭을 한 줄로 설명해요. 검색 로봇용 noindex 표시도 덧붙여요.
- 작업 크기: 소
- 재확인: 심각 그대로. 이 강의대로 `loading.tsx`를 둔 상태에서 `curl -I /menu/99`는 dev와 `next start` 모두 `200 OK`였고, loading 파일을 모두 빼야 404가 나왔어요(`/nothing`은 늘 404). Next.js 16.5.1에 든 공식 문서 `not-found.md`와 `loading.md`도 보내기가 시작된 뒤에는 200으로 남는다고 적어요.

### 작음 · 97-3 · `training/97-next-special-files/README.md:65`

- 원문: `loading.tsx /menu/3을 기다리는 동안`
- 문제: 파일 지도에는 `[id]/loading.tsx`가 있고 29쪽 노트는 이 모양 그대로 5강으로 이어 간다고 하는데, 실습에는 이 파일을 만드는 순서가 없어요. 마지막 줄의 `app/not-found.tsx`도 만들라고만 하고 코드가 없어요. 또 `app/menu/loading.tsx` 하나면 상세 페이지의 1 Issue도 바로 사라지는데, 14쪽 노트는 상세 페이지에 같은 파일을 따로 둬야 사라진다고 말해요.
- 근거(실행): `app/menu/loading.tsx`만 만든 상태에서 /menu/1을 여니 1 Issue가 없었고 `npm run build`도 통과했어요. https://nextjs.org/docs/app/api-reference/file-conventions/loading 은 loading이 page와 그 아래 자식까지 감싼다고 적어요(확인 2026-12-22).
- 고칠 방법: 실습에 두 파일의 코드를 넣어요. '위 폴더의 loading이 아래 주소까지 맡고, [id]에 따로 두면 안내 글을 바꿀 수 있어요'라고 고쳐요.
- 작업 크기: 소

### 작음 · 97-2 · `training/97-next-special-files/practice.json:27`

- 원문: `12:export default function RootLayout({ children }: { children: React.ReactNode }) {`
- 문제: s1 칸의 출력이 강의 코드와 달라요. 3강까지 만든 layout.tsx는 `LayoutProps<"/">`를 쓰고 children은 22번과 34번 줄에 있어요. `find` 결과에는 3강에서 만든 about/map/page.tsx도 빠져 있어요.
- 근거(실행): 쌓은 프로젝트에서 children 줄을 찾으니 `export default function RootLayout({ children }: LayoutProps<"/">) {`와 `{children}`이 나왔어요. 9쪽 그림도 LayoutProps 모양이에요.
- 고칠 방법: 실제로 실행한 출력으로 바꿔요.
- 작업 크기: 소

### 작음 · 97-4 · `training/97-next-special-files/slides/big2.html:21`

- 원문: `28에서 들여쓰기를 상자 안의 상자로 읽었던 것과 같아요`
- 문제: 노트에 강의 이름 없이 옛 폴더 번호 28이 남아 있어요. 배우는 사람은 어느 강의인지 알 수 없어요.
- 근거(원문대조): 같은 노트의 다른 곳은 'React 14강', '3강'처럼 불러요. 번호 규칙을 쓰는 README 25번 줄과 대조했어요.
- 고칠 방법: 가리키는 강의를 과목 이름과 강 번호로 바꿔요.
- 작업 크기: 소

## 서버 컴포넌트와 클라이언트 컴포넌트

`training/98-next-server-client` · 판정 `보강` · 실행 확인 `전부`

실행 메모: 준비 코드를 직접 채운 뒤 README와 슬라이드의 코드를 모두 쌓고 오류 여덟 가지, 로그 위치, 소스 보기 속 파일 목록, Fold와 Notice, 검색칸, build와 start를 확인했어요. 실습 다섯 칸도 Vite에서 실행했어요. README 순서 그대로는 1번에서 멈춰요.

공통 문제 표시: R1, R2, R3, R4, R7

### 심각 · 98-1 · `training/98-next-server-client/README.md:83`

- 원문: `` 1. `npm run dev`를 켠 터미널을 보이게 두고 `components/MenuCard.tsx`의 함수 첫 줄에 로그를 넣어요. ``
- 문제: README만 따라 하면 첫 단계에서 적힌 로그 네 줄을 볼 수 없어요. 4강의 `app/menu/page.tsx`는 Link 목록이라 `MenuCard`를 부르지 않아서, 25번 줄대로 파일만 가져와 로그를 넣으면 오류도 로그도 없이 화면이 그대로예요. page에서 `MenuCard`를 부르게 바꾸면 React 9강 코드의 `useState` 때문에 Build Error가 떠요. 6쪽은 수량 버튼을 글자로 비워 둔 다른 코드를 쓰는데 README에는 그 말이 없고, page를 바꾸는 단계와 `id`, `Link`가 든 `MenuCard` 코드도 없어요.
- 근거(실행): 88 README의 MenuCard 코드를 그대로 넣고 page에서 부른 뒤 로그 한 줄을 넣었어요. /menu는 500, 터미널의 'MenuCard를 그려요'는 0줄이고 "You're importing a module that depends on `useState` into a React Server Component module."가 나왔어요. 수량 버튼을 뺀 서버 컴포넌트로 바꾸자 네 줄이 적힌 대로 나왔어요.
- 고칠 방법: 실습 앞에 '0. 준비'를 넣어 page.tsx에서 MenuCard를 부르는 코드와 수량 자리를 비운 MenuCard 전체 코드를 줘요. 또는 1번에서 Build Error를 먼저 만나게 하고 비우는 순서로 바꿔요.
- 작업 크기: 중
- 재확인: 심각 그대로. README가 말한 시작 상태에 로그만 넣으면 4강 `page.tsx`가 `MenuCard`를 쓰지 않아 200에 로그 0줄이고, page에서 부르게 바꾸면 `useState` 때문에 500에 로그 0줄이었어요. 6쪽처럼 수량 자리를 비운 `MenuCard`와 고친 `page.tsx`를 넣어야 네 줄이 나오는데 실습에는 그 단계가 없어요.

### 큼 · 98-2 · `training/98-next-server-client/practice.json:28`

- 원문: `브라우저로 가는 JS는 파란색 Client(QtyIsland)와 숫자 price props뿐이에요.`
- 문제: 다섯 칸이 모두 브라우저에서 도는 보통 React라 서버와 클라이언트의 차이를 확인할 수 없어요. 이름만 ServerNotice, MenuCardServer이고, c3은 '브라우저로 가는 JS는 Client뿐'이라고 쓰지만 전부 브라우저에서 실행돼요. 서버라고 적은 컴포넌트에 useState와 onClick을 넣어도 잘 움직여서 강의의 핵심과 반대 결과를 보여 줘요.
- 근거(실행): 다섯 칸을 Vite에서 실행했고, c4의 ServerNotice에 `const [n, setN] = useState(0)`과 누르는 버튼을 넣으니 오류 없이 '눌림0'이 '눌림1'로 바뀌었어요. 실제 Next.js에서 같은 일을 하면 Build Error예요(98-1의 증거).
- 고칠 방법: 실제 next dev로 얻은 출력을 재생형으로 보여 줘요. 예를 들면 useState를 넣은 저장, "use client"를 붙인 뒤, 버튼을 누른 뒤의 터미널과 Console을 나란히 놓아요. 지금 칸을 남기려면 '모두 브라우저에서 도는 흉내예요'라고 적고 서버 규칙을 어기면 막아 줘요.
- 작업 크기: 중

### 큼 · 98-3 · `training/98-next-server-client/slides/c3.html:10`

- 원문: `버튼이 보여요. 아직 안 눌려요`
- 문제: 이 강의에서 가장 헷갈리는 것은 요청이 서버에서 HTML이 되고 브라우저에서 깨어나는 순서예요. 그런데 13쪽의 세 줄 목록과 5쪽의 멈춘 그림, 글로만 설명해요. '보이지만 안 눌리는' 순간을 넘겨 보거나 직접 겪을 곳이 없고, 어느 단계에서 누구 코드가 도는지 예상하게 하지도 않아요. 94강 7쪽에서도 같은 순서를 그림 하나로만 보여 줘요.
- 근거(화면): shots/98-next-server-client/05.jpg와 13.jpg를 봤고, 실습 칸과 직접 해 보기에도 이 순서를 다루는 장면이 없어요. 공식 문서는 HTML 표시, RSC Payload로 맞추기, JavaScript로 하이드레이션 세 단계로 설명해요(https://nextjs.org/docs/app/getting-started/server-and-client-components, 확인 2026-12-22).
- 고칠 방법: 기준작의 장면 도구로 요청, 서버 컴포넌트 실행, 클라이언트 컴포넌트 첫 HTML, 화면 표시, JS 도착, 깨우기, 누르기를 앞뒤로 넘기게 해요. 단계마다 터미널과 Console에 찍히는 로그를 먼저 예상하게 해요.
- 작업 크기: 대

### 작음 · 98-5 · `training/98-next-server-client/quiz.json:217`

- 원문: `` 오류 화면에는 브라우저에서 눌러야 하는 다시 시도 버튼(`onClick`)이 있기 때문이에요 ``
- 문제: error.tsx에 "use client"가 필요한 까닭을 버튼으로만 설명해요. 버튼이 없는 error.tsx도 필요해요. 이 설명대로면 글만 있는 오류 화면에는 안 붙여도 된다고 생각하게 돼요. 29쪽도 같아요.
- 근거(실행): onClick 없이 글 한 줄만 돌려주는 error.tsx에서 "use client"를 빼니 똑같이 'app/menu/error.tsx must be a Client Component.' Build Error가 났어요. https://nextjs.org/docs/app/api-reference/file-conventions/error 도 오류를 받는 컴포넌트는 Client Component여야 한다고 적어요(확인 2026-12-22).
- 고칠 방법: '오류를 받아 대신 그리는 일은 브라우저에서도 해야 해서, 버튼이 없어도 늘 필요해요'로 고쳐요.
- 작업 크기: 소

### 작음 · 98-4 · `training/98-next-server-client/slides/e3.html:11`

- 원문: `고친 뒤 터미널 오류도, Issue 표시도 없어요`
- 문제: 26쪽에서 고친 코드(useEffect 안에서 바로 setQty)는 화면은 되지만 2강에서 배운 `npm run lint`에서 오류가 나요. 또 'qty'를 저장하는 코드가 없어서 따라 해도 늘 0잔이라 고친 효과를 볼 수 없어요.
- 근거(실행): create-next-app이 만든 eslint 설정으로 `npx eslint components/QtyButton.tsx`를 실행하니 'Calling setState synchronously within an effect can trigger cascading renders  react-hooks/set-state-in-effect' 오류 1개가 나왔어요.
- 고칠 방법: 저장하는 줄을 같이 보여 주고, lint 규칙을 지키는 방법으로 바꾸거나 이 경고가 왜 나는지 한 줄 적어요.
- 작업 크기: 소

## 서버에서 데이터 가져오기

`training/99-next-fetch` · 판정 `보강` · 실행 확인 `전부`

실행 메모: Next.js 16.5.1, React 19.3.1, Python 3.13 http.server, macOS. 레포의 tools 복사본에서 포트만 5520~5529로 바꿔 돌렸어요. tools/demo.js의 16개 상태를 dev로 모두 돌렸고 CORS, 1 Issue, loading, Suspense, 404, ECONNREFUSED, 짧은 주소, await 빠뜨리기, async client, /api/menus, /kiosk가 교안과 같았어요. README만으로는 /kiosk를 만들 수 없어 tools의 완성 파일을 썼어요.

공통 문제 표시: R1, R2, R3, R4

### 큼 · 99-1 · `training/99-next-fetch/README.md:121`

- 원문: `` 8. `app/api/menus/route.ts`를 만든 뒤 ``
- 문제: 학습 목표(README:22)와 구성 표(README:43)는 브라우저 컴포넌트가 `/api/menus`를 같은 출처로 받는 키오스크 화면까지 만든다고 해요. 그런데 실습은 8단계에서 JSON 주소를 여는 데서 끝나요. `components/KioskBoard.tsx`는 22쪽에 9~13줄만 보이고 `app/kiosk/page.tsx` 코드는 README, 슬라이드, practice 어디에도 없어요. 혼자 따라 온 수강생에게는 `/kiosk`가 없는데, 100강 README:25와 101강 실습 9단계, 103강의 Route 표는 이 화면이 있다고 보고 시작해요.
- 근거(원문대조): README, slides/*.html, practice.json에서 `KioskBoard`와 `app/kiosk`를 검색했어요. 코드가 보이는 곳은 slides/rt3.html:10(9~13줄)뿐이에요. tools의 완성 코드로는 `/kiosk`가 열려요(Next.js 16.5.1 dev, 2026-12-22).
- 고칠 방법: 실습 8단계 뒤에 `components/KioskBoard.tsx` 전체 코드와 `app/kiosk/page.tsx` 전체 코드를 넣고, `/kiosk`를 열어 품절인 라떼가 빠졌는지 보는 단계를 더해요.
- 작업 크기: 중

### 작음 · 99-2 · `training/99-next-fetch/README.md:120`

- 원문: `` 7. `data/menus.ts`의 연습용 `getMenus`를 ``
- 문제: 7단계는 `getMenus`를 진짜 `fetch`로 바꾸라고만 하고 완성 코드가 없어요. 상세 page는 `import { menus }`를 `import { getMenus }`로 바꿔야 하는데 그 말이 없어요. 20쪽도 두 파일의 일부(8~14줄, 10~16줄)만 보여 줘요. 목표에 있는 `Suspense`로 목록 자리만 기다리게 하기도 실습 단계가 없고 12쪽과 practice c2에만 있어요.
- 근거(원문대조): README:108~121과 slides/rt1.html:4, 7을 대조했어요. import 줄은 README와 슬라이드에 없어요.
- 고칠 방법: 7단계에 `data/menus.ts` 전체와 상세 page의 import 줄을 붙이고, `Suspense`로 바꿔 제목이 먼저 뜨는지 보는 단계를 하나 더해요.
- 작업 크기: 소

## 캐싱과 재검증

`training/100-next-cache` · 판정 `보강` · 실행 확인 `전부`

실행 메모: Next.js 16.5.1, React 19.3.1, Python 3.13 http.server, macOS. 레포의 tools 복사본에서 포트만 5520~5529로 바꿔 돌렸어요. README 순서대로 dev를 돌리고 build+start로 다시 확인했어요. minutes, max, expire 0, revalidatePath, 공지 캐시, 3초 걸리는 서버, 오류 5종(e_life, e_first, e_render, e_onearg, e_bypass)을 확인했고 cacheLife 표는 공식 문서와 대조했어요. hours와 days의 만료는 기다리지 않았어요.

공통 문제 표시: R1, R2, R3, R4, R7

### 심각 · 100-1 · `training/100-next-cache/practice.json:75`

- 원문: `"cmd": "curl -s http://localhost:3000/menu | grep -o \"4300원\""`
- 문제: 재생형 실습의 마지막 확인 명령이 적힌 출력을 낼 수 없어요. React가 서버에서 `{menu.price}원`을 그리면 숫자와 글자 사이에 주석이 들어가 `4300<!-- -->원`이 돼요. 자기 터미널에서 그대로 치면 아무것도 안 나와서, 수강생은 캐시를 버리는 데 실패했다고 판단해요.
- 근거(실행): Next.js 16.5.1에서 `{ expire: 0 }` 주소를 연 뒤 `curl -s localhost:5522/menu | grep -o "4300원"`을 쳤어요. dev와 build+start 모두 출력 0줄, exit 1이었어요. 같은 HTML에 `4300<!-- -->원</p>`가 있어서 캐시는 제대로 버려졌어요.
- 고칠 방법: 명령을 `grep -oE "4300(<!-- -->)?원"`으로 바꾸고 실제 출력 `4300<!-- -->원`을 적어요. 또는 `grep -c 4300`처럼 숫자만 찾아요. 주석이 왜 끼는지 한 줄 설명해요.
- 작업 크기: 소
- 재확인: 심각 그대로. README대로 캐시를 버린 뒤 이 명령을 그대로 치면 dev와 build+start 모두 출력이 없고 exit 1이에요. 받은 HTML은 `4300<!-- -->원`이라 캐시는 버려졌는데, 수강생은 안 버려졌다고 판단해요(브라우저로 보는 README 5단계는 맞아요).

### 큼 · 100-4 · `training/100-next-cache/README.md:87`

- 원문: `` 두 번째 칸 `"max"`는 메모에 옛 값 표시만 해요 ``
- 문제: 이 강의의 핵심은 메모가 채워지고, 표시되고, 버려지고, 다시 만들어지는 순서예요. 지금은 4쪽, 11쪽, 13쪽, 24쪽의 멈춘 그림과 글로 설명해요. 넘겨 볼 수 있는 것은 `cacheLife("minutes")`의 손님 A~D 네 장면뿐이고, 가장 헷갈리는 `"max"`와 `{ expire: 0 }`의 차이, `revalidatePath`와의 범위 차이는 직접 바꿔 볼 곳이 없어요.
- 근거(화면): 사이트 화면(/chapters/100-next-cache/)과 슬라이드 14장, site/content/experiments.json:4062~4115를 봤어요. practice 5개는 명령과 출력을 보여 주는 재생형이에요.
- 고칠 방법: 손님, Next 메모, 파이썬 서버를 세 줄로 두고 "손님 오기", "가격 고치기", "max로 버리기", "expire 0으로 버리기", "시간 지나기"를 눌러 보는 장면을 만들어요. 누르기 전에 다음 손님이 받을 가격을 먼저 고르게 해요.
- 작업 크기: 대

### 큼 · 100-3 · `training/100-next-cache/README.md:88`

- 원문: `품절과 가격처럼 한 명이라도 옛 값을 보면 곤란할 때 써요`
- 문제: `{ expire: 0 }`이면 모든 손님이 바로 새 값을 본다고 읽혀요(23쪽 제목도 "주소 하나로 세 화면에 바로 보여요"). 버려지는 것은 서버의 메모예요. build+start에서는 이미 사이트를 열어 둔 손님이 링크로 메뉴에 다시 들어가면 브라우저가 들고 있던 옛 화면을 계속 봐요. 품절을 막으려고 고른 방법이라 이 예외를 모르면 판단이 틀려요. 덱의 화면은 모두 dev에서 찍어서 이 차이가 드러나지 않고, 10쪽 노트가 "stale은 오늘 다루지 않아요"라고만 해요.
- 근거(실행): build+start에서 Playwright로 확인했어요. `/menu`를 연 손님이 홈으로 갔다가, revalidate 뒤 링크로 `/menu`에 다시 가면 4500원, 20초 뒤에도 4500원, 새로고침하면 4300원이에요. dev에서는 바로 4300원이에요. 공식 문서도 Route Handler에서 부르면 열려 있는 페이지의 브라우저 캐시는 바로 갱신되지 않는다고 하고, `hours`의 stale은 5분이에요(https://nextjs.org/docs/app/api-reference/functions/revalidateTag , https://nextjs.org/docs/app/api-reference/functions/cacheLife , 확인일 2026-12-22).
- 고칠 방법: "서버 메모는 바로 버려져요. 이미 열어 둔 화면은 새로고침하거나 stale 시간(기본 5분)이 지나야 바뀌어요"를 README:88과 23쪽 노트에 더해요. build+start로 확인하는 단계도 실습에 하나 넣어요.
- 작업 크기: 중

### 큼 · 100-2 · `training/100-next-cache/README.md:115`

- 원문: `` 4. `import { cacheLife, cacheTag } from "next/cache";`를 더하고 ``
- 문제: 실습 3~5단계 순서로는 `revalidateTag`의 효과를 볼 수 없어요. 3단계에서 가격을 4300으로 바꿔 옛 값 4500원을 확인한 다음, 4단계에서 `cacheLife`와 `cacheTag`를 적어 저장하면 함수 코드가 바뀌어 메모가 새로 만들어져요. 그래서 5단계에서 주소를 열기 전에 이미 4300원이 보여요. 코드를 저장하면 메모가 비워진다는 설명도 없어서, 수강생은 버리는 주소 덕분에 바뀌었다고 잘못 배워요.
- 근거(실행): README 순서대로 dev에서 실행했어요. `"use cache"`만 있을 때 4500원 → menus.json을 4300으로 고쳐도 4500원 → 4단계 코드를 저장한 직후 새로고침에서 4300원, 파이썬 요청 +1. 버리는 주소는 아직 만들지 않은 상태였어요.
- 고칠 방법: 태그까지 적고 `/menu`를 한 번 연 다음 가격을 다시 바꾸게(예: 4300 → 4700) 순서를 고쳐요. "코드를 저장하면 메모도 새로 만들어요"를 한 줄 더해요.
- 작업 크기: 소

### 작음 · 100-5 · `training/100-next-cache/practice.json:125`

- 원문: `"└ ◐ /menu/[id]"`
- 문제: `npm run build` 출력에서 `/_not-found`, `/about/map`, `/kiosk` 줄과 상세 page의 두 줄 모양을 줄였는데 줄였다는 표시가 없어요. 자기 화면과 비교하는 수강생은 무엇이 다른지 헷갈려요.
- 근거(실행): c100에서 `npx next build`를 실행한 표와 대조했어요. 실제로는 `└   /menu/[id]`와 `  └ ◐ /menu/[id]` 두 줄이에요. README와 25쪽의 표는 실제와 같아요.
- 고칠 방법: README의 표를 그대로 옮기거나 줄인 자리에 `…`를 넣어요.
- 작업 크기: 소

## 메타데이터와 SEO

`training/101-next-metadata` · 판정 `보강` · 실행 확인 `전부`

실행 메모: Next.js 16.5.1, React 19.3.1, Python 3.13 http.server, macOS. 레포의 tools 복사본에서 포트만 5520~5529로 바꿔 돌렸어요. dev에서 모든 페이지의 head, sitemap.xml, robots.txt, icon, noindex를 확인했어요. 메신저 로봇 User-Agent로도 받아 title 위치를 비교했어요. 오류 5종(e_typo, e_client, e_both, e_home, e_ogobj)도 확인했어요. 실제 메신저 카드와 Search Console은 배포가 필요해 돌리지 않았어요. 그림 두 장은 글꼴만 맥 글꼴로 바꿔 만들었어요.

공통 문제 표시: R1, R2, R3, R4, R7

### 심각 · 101-1 · `training/101-next-metadata/README.md:215`

- 원문: `` 9. 6강의 키오스크 화면(`app/kiosk/page.tsx`)을 검색에서 빼요. ``
- 문제: 6강(99-next-fetch) README에는 `app/kiosk/page.tsx`를 만드는 단계도 코드도 없어요. README를 따라온 수강생은 고칠 파일이 없어서 이 단계에서 멈춰요. 아래 코드 조각에는 `import type { Metadata } from "next";`도 없어서, 새로 만들어도 타입 오류가 나요.
- 근거(원문대조): dev(Next.js 16.5.1, 2026-12-22)에서 확인했어요. 파일이 없으면 `/kiosk`는 404, 적힌 metadata만 넣은 `page.tsx`는 500, 24쪽의 import를 넣으면 `Module not found: Can't resolve '@/components/KioskBoard'`와 500이에요. 7강 README:25도 `/kiosk`가 이미 있다고 적지만 만드는 단계는 없어요.
- 고칠 방법: 6강(99)에 `components/KioskBoard.tsx`와 `app/kiosk/page.tsx`의 전체 코드와 만드는 단계를 넣어요. 여기서는 import와 `export default`까지 든 `app/kiosk/page.tsx` 전체 코드를 보여 주고, "6강에서 안 만들었으면 두 파일을 먼저 만들어요"를 한 줄 더해요.
- 작업 크기: 소
- 재확인: 심각 그대로. 6강 README 실습 1~8에 `app/kiosk/page.tsx`와 `KioskBoard.tsx`를 만드는 단계가 없고, 6강 22쪽은 `KioskBoard.tsx`의 8~13줄만 보여요. 그 상태에서 9단계 코드만 넣거나 24쪽처럼 `KioskBoard`를 불러오면 `/kiosk`가 500이에요.

### 큼 · 101-2 · `training/101-next-metadata/README.md:27`

- 원문: `6강의 끝 모양을 이어서 고쳐요.`
- 문제: 바로 앞 7강에서 `getMenus()`에 `"use cache"`를 붙였는데, 이 강의는 6강의 끝 모양에서 시작한다고 해요. 순서대로 배운 수강생의 프로젝트에서는 `/menu/3`을 새로고침해도 파이썬 서버에 요청이 0번 가요. 목표 "한 번만 묻는다는 것을 확인할 수 있어요"와 11쪽의 "받은 요청 1"이 재현되지 않고, 요청이 준 까닭이 캐시인지 요청 메모이제이션인지 구별할 수도 없어요.
- 근거(실행): 같은 log page를 두 모양에 얹어 `/menu/3`을 세 번씩 열었어요. 6강 모양은 파이썬 요청이 44 → 45 → 46으로 열 때마다 1번, 7강 끝 모양은 47 → 47 → 47로 늘지 않았어요(Next.js 16.5.1 dev).
- 고칠 방법: 시작 모양을 "7강까지 만든 `next-cafe`"로 고치고, 이 확인을 할 때만 `"use cache"` 줄을 잠깐 지우게 해요. 캐시(여러 손님 사이)와 요청 메모이제이션(한 번 그리는 동안)의 차이를 두 줄로 비교해요.
- 작업 크기: 중

### 작음 · 101-6 · `training/101-next-metadata/README.md:129`

- 원문: `` 5. 1200 × 630 그림을 `app/opengraph-image.png`로 ``
- 문제: 1200 × 630 그림과 정사각형 그림을 어디서 구하거나 어떻게 만드는지 안내가 없어요. 혼자 따라 하는 사람은 여기서 그림부터 찾아야 해요.
- 근거(원문대조): README와 슬라이드에서 그림을 내려받는 곳이나 만드는 방법을 찾지 못했어요. 수업 그림은 강사용 tools/make_images.py가 만들어요.
- 고칠 방법: 연습용 그림 두 장을 내려받는 링크를 주거나, 크기만 맞으면 아무 PNG나 된다고 적어요.
- 작업 크기: 소

### 작음 · 101-3 · `training/101-next-metadata/practice.json:55`

- 원문: `curl -s http://localhost:3000/menu/3 | grep -oE`
- 문제: 출력(practice.json:60)에 적힌 그림 주소와 달리 실제로는 주소 뒤에 `?opengraph-image.…` 꼬리가 붙어요. README:136은 `?…`로 줄였다고 밝혔는데 practice에는 표시가 없어요.
- 근거(실행): dev에서 `/menu/3`의 head를 받아 보니 `opengraph-image.png?opengraph-image.21h4h47-15r8w.png`였어요.
- 고칠 방법: README처럼 `?…`를 붙여요.
- 작업 크기: 소

### 작음 · 101-5 · `training/101-next-metadata/quiz.json:139`

- 원문: `**아래 폴더**`
- 문제: 퀴즈 보기의 굵은 글씨 표시가 별표 그대로 나와요. 별표가 정답 보기에만 있어서 답이 티 나기도 해요.
- 근거(원문대조): site/lib/inline.ts의 renderInline은 백틱만 바꾸고 `**`는 바꾸지 않아요. 사이트 HTML에도 `**아래 폴더**`가 글자 그대로 들어 있어요(4178, 2026-12-22).
- 고칠 방법: 별표를 지워요.
- 작업 크기: 소

### 작음 · 101-4 · `training/site/content/experiments.json:4157`

- 원문: `generateMetadata는 title만 돌려줘요.`
- 문제: 힌트가 교안 코드와 달라요. 이 강의의 `generateMetadata`는 `title`과 `description`을 둘 다 돌려줘요. 같은 실험의 첫 장면도 og:description이 "모카 5500원이에요"를 따라간다고 해요.
- 근거(원문대조): experiments.json의 101-next-metadata 첫 장면, README의 `generateMetadata` 코드와 대조했어요. layout에 openGraph를 넣고 실행하면 og:title과 og:description이 모두 가게 값으로 남아요.
- 고칠 방법: "generateMetadata는 title과 description만 돌려주고 openGraph는 돌려주지 않아요"로 고쳐요.
- 작업 크기: 소

## 이미지, 폰트, 환경 변수

`training/102-next-assets-env` · 판정 `보강` · 실행 확인 `일부`

실행 메모: Next.js 16.5.1, React 19.3.1, Python 3.13 http.server, macOS. 레포의 tools 복사본에서 포트만 5520~5529로 바꿔 돌렸어요. build+start에서 /_next/image의 WebP와 크기, preload, 글꼴, NEXT_PUBLIC_ 값이 JS에 들어가는 것, .gitignore를 확인했어요. 설정 파일 세 모양으로 build해 비교했고, 가짜 비밀 키로 HTML을 받아 봤어요. width 빠짐, weight 빠짐, 허락 안 한 주소, 첫 HTML에 SHOP_PHONE이 들어가는 것도 확인했어요. localhost 사진의 private IP 오류와 LCP 경고, 브라우저의 Hydration 오류 화면은 돌리지 않았어요.

공통 문제 표시: R1, R2, R3, R4, R7

### 심각 · 102-2 · `training/102-next-assets-env/README.md:85`

- 원문: `const nextConfig: NextConfig = {`
- 문제: `next.config.ts` 코드가 `images`만 있는 전체 모양이고, 있던 설정에 더한다는 말이 없어요. 그대로 바꾸면 `cacheComponents`와 Tailwind 설정이 사라져요. 7강에서 `"use cache"`를 붙였으니 build가 멈춰요. practice의 `cat next.config.ts`(practice.json:33~54)도 `partialPrefetching`과 `turbopack.rules`가 빠진 파일을 완성본처럼 보여 줘요. 그 파일대로 쓰면 build는 되지만 화면의 Tailwind 스타일이 사라져요.
- 근거(실행): README 모양으로 바꾸고 `npx next build`를 하면 exit 1과 `To use "use cache", please enable the feature flag cacheComponents`가 나와요. practice 모양으로 바꾸면 `Parsing CSS source code failed` 경고가 나고, 만들어진 CSS에 `bg-amber-900`이 없어요. create-next-app 기본 파일에는 세 설정이 모두 있어요(Next.js 16.5.1).
- 고칠 방법: README와 practice 둘 다 기본 설정을 남긴 전체 파일을 보여 주고, 더한 `images` 칸만 표시해요. "있던 줄은 지우지 않아요"를 한 줄 적어요.
- 작업 크기: 소
- 재확인: 심각 그대로. README 블록 모양으로 바꾸면 dev의 `/menu`가 500이고 build가 `cacheComponents`를 켜라는 오류로 exit 1이에요. practice 모양은 build는 되지만 CSS에 `bg-amber-900`이 없어요. 12쪽은 `images` 칸만 더한다고 바르게 말하지만 README와 practice에는 그 말이 없어요.

### 심각 · 102-1 · `training/102-next-assets-env/README.md:111`

- 원문: `` `NEXT_PUBLIC_`이 없는 값은 서버에서만 읽혀요. ``
- 문제: `NEXT_PUBLIC_`만 안 붙이면 비밀 키가 안전하다고 가르쳐요. env3 노트는 "비밀 키를 넣어도 손님 화면으로 새어 나가지 않아요", 퀴즈 v1 해설은 "비밀 키가 브라우저 코드로 새어 나가지 않아요"라고 해요. 실제로 막아 주는 것은 JS 파일에 박히는 일뿐이에요. 값을 화면에 그리거나, 서버 컴포넌트가 `use client` 컴포넌트에 props로 넘기면 손님이 받는 HTML에 그대로 들어가요. 문제 해결 표(README:183)의 "서버 컴포넌트에서 그려요"를 비밀 키에 따라 하면 키가 공개돼요. 27쪽과 "직접 해 보기"의 "첫 HTML에는 들어가요"와도 서로 달라요.
- 근거(실행): `.env.local`에 가짜 값 `PAY_API_KEY=demo-secret-123`을 넣고 build+start 뒤 curl로 확인했어요. (1) use client에서 그리면 HTML에 `demo-secret-123`이 있어요. (2) 서버 컴포넌트가 그려도 있어요. (3) props로만 넘기고 화면에 안 그려도 HTML 안의 RSC 데이터에 `"apiKey":"demo-secret-123"`이 있어요. JS 파일에는 0개예요. 공식 문서도 클라이언트 컴포넌트로 넘기는 데이터를 걸러야 한다고 안내해요(https://nextjs.org/docs/app/guides/data-security , 확인일 2026-12-22).
- 고칠 방법: "안 붙이면 JS 파일에는 안 들어가요. 하지만 화면에 그리거나 'use client' 컴포넌트에 props로 넘기면 손님이 받는 HTML에 들어가요. 비밀 키는 서버에서 fetch할 때만 쓰고 결과만 넘겨요"로 고쳐요. 19쪽 노트, 21쪽 표(20쪽이 아니에요), 퀴즈 v1 해설(quiz.json:126), README:183도 같이 고치고, 가짜 키로 소스 보기를 해 보는 실습을 넣어요.
- 작업 크기: 중
- 재확인: 심각 그대로. 가짜 값으로 build+start 해 보니 'use client'가 그린 값, 서버 컴포넌트가 그린 값, props로만 넘긴 값이 모두 손님이 받는 HTML에 그대로 나왔고 `.next/static`의 JS에는 없었어요. 27쪽 노트와 직접 해 보기가 첫 HTML에 들어간다고 말하지만 Hydration 오류로만 다뤄서, 19쪽 노트의 "비밀 키를 넣어도 새어 나가지 않아요"를 바로잡지 못해요.

### 작음 · 102-3 · `training/102-next-assets-env/README.md:131`

- 원문: `` 3. Elements 탭에서 `img`를 골라 ``
- 문제: 목표에 있는 `remotePatterns`(다른 사이트 사진)와 `preload`(상세 page 큰 사진)가 실습 10단계에 없어요. 28쪽의 메뉴 카드 사진도 `Menu` 타입과 `menus.json`에 `image`를 더해야 하는데 README에 그 단계가 없어요. 슬라이드로만 봐요.
- 근거(원문대조): README:129~147의 실습 단계와 학습 목표(README:15~22), 12쪽, 28쪽, 29쪽을 대조했어요.
- 고칠 방법: 3단계 뒤에 "허락하지 않은 주소로 오류를 보고 remotePatterns를 더하기", "`menus.json`에 `image` 더해 카드에 사진 넣기", "상세 page에 `preload` 붙이기"를 넣어요.
- 작업 크기: 중

### 작음 · 102-4 · `training/102-next-assets-env/practice.json:98`

- 원문: `components/CallButton.tsx:6: const phone = process.env.NEXT_PUBLIC_SHOP_PHONE;`
- 문제: `grep` 출력이 수업 코드와 달라요. 슬라이드의 `CallButton`은 `const phone`을 만들지 않고 화면에서 바로 `process.env.NEXT_PUBLIC_SHOP_PHONE`을 써요. `app/layout.tsx:19`(practice.json:73)도 16쪽에서는 24번째 줄이에요.
- 근거(원문대조): tools가 만든 최종 코드와 20쪽, 16쪽을 practice.json의 출력과 대조했어요.
- 고칠 방법: 최종 코드에서 명령을 다시 돌려 나온 줄로 바꿔요.
- 작업 크기: 소

## 빌드와 배포

`training/103-next-deploy` · 판정 `보강` · 실행 확인 `일부`

실행 메모: Next.js 16.5.1, React 19.3.1, Python 3.13 http.server, macOS. 레포의 tools 복사본에서 포트만 5520~5529로 바꿔 돌렸어요. build, Route 표, start, 다시 build, revalidate, 환경 변수 없는 build, 서버 꺼진 build, build 없는 start, TS2367, git status와 check-ignore를 로컬에서 확인했어요. Vercel 가입, Import, 환경 변수, Redeploy, Preview, gh repo create, push는 계정과 배포가 필요해 돌리지 않고 공식 문서와 대조했어요. `vercel build` 로그도 돌리지 않았어요.

공통 문제 표시: R1, R2, R3, R4, R6, R7

### 심각 · 103-1 · `training/103-next-deploy/quiz.json:164`

- 원문: `링크를 받은 사람만 볼 수 있는 별도의 Preview(미리보기) 주소를 만들어요`
- 문제: Preview 주소를 링크만 받으면 볼 수 있다고 가르치고, 이것이 퀴즈 정답이에요(21쪽 "Preview · 링크를 받은 사람만"도 같아요). Vercel의 새 프로젝트는 기본으로 Vercel Authentication이 켜져 있어서, 운영 도메인이 아닌 주소는 권한이 있는 Vercel 계정으로 로그인해야 열려요. 친구에게 미리보기 링크를 보내면 메뉴 대신 로그인 화면이 떠요. 교안 어디에도 이 보호 설정 설명이 없어요.
- 근거(공식문서): https://vercel.com/docs/deployment-protection/methods-to-protect-deployments/vercel-authentication (2026-12-15 갱신), https://vercel.com/docs/deployment-protection (2026-11-24 갱신), https://vercel.com/docs/deployment-protection/methods-to-bypass-deployment-protection/sharable-links (2026-11-09 갱신)를 2026-12-22에 열어 확인했어요. 팀이 다른 기본값을 정한 경우는 예외예요. 공유 링크는 Hobby에서 계정당 1개예요. 실제 배포로는 확인하지 않았어요.
- 고칠 방법: "Preview 주소는 기본으로 나와 허락한 사람만 봐요. 친구에게 보여 주려면 공유 링크(Shareable Link)를 만들거나 Settings의 Deployment Protection에서 바꿔요"로 고쳐요. 퀴즈 p2의 정답과 21쪽 그림의 글도 같이 고쳐요.
- 작업 크기: 소
- 재확인: 심각 그대로. Vercel 문서는 새 프로젝트가 Standard Protection과 Vercel Authentication으로 시작한다고 해서, Preview 주소만 받은 사람은 Vercel 로그인으로 넘어가고 권한이 없으면 못 봐요. 퀴즈 정답과 21쪽 그림이 이와 달라요.

### 큼 · 103-2 · `training/103-next-deploy/README.md:159`

- 원문: `GitHub에 올린 cafe-server의`
- 문제: 배포가 성공하려면 `cafe-server` 폴더가 GitHub 공개 레포로 올라가 있어야 해요. 그런데 README와 슬라이드 어디에도 올리는 단계가 없어요. React 13강에서는 폴더만 만들었고 git 저장소도 아니에요. 5단계에서 갑자기 "GitHub에 올린 cafe-server"의 주소를 넣으라고 해서, 첫 배포를 끝낼 수 없어요.
- 근거(원문대조): README:140~175와 슬라이드 전체에서 `cafe-server`를 검색했어요. 16쪽 노트(slides/local.html:17)가 "레포로 올리면"이라고만 해요. 92-react-fetch/README.md:65~69는 `mkdir -p ~/cafe-server/api`로 폴더만 만들어요. 환경 변수 없이 build하면 `Failed to parse URL from undefined/api/menus.json`으로 멈추는 것은 실행으로 확인했어요.
- 고칠 방법: Vercel 단계 앞에 `cd ~/cafe-server`, `git init`, `git add api`, `git commit`, `gh repo create cafe-server --public --source=. --remote=origin`, `git push origin main`을 넣어요. 그다음 raw 주소를 브라우저로 열어 JSON이 보이는지 확인하게 해요.
- 작업 크기: 소

### 작음 · 103-5 · `training/103-next-deploy/README.md:155`

- 원문: `1. vercel.com에 GitHub 계정으로 가입해요(Hobby, 무료).`
- 문제: 무료라는 말만 있고 쓸 수 있는 범위가 없어요. Hobby는 개인용, 비상업용으로만 쓸 수 있어요. 강의가 카페 손님에게 여는 상황이라, 실제 가게 사이트를 무료로 올려도 된다고 읽힐 수 있어요.
- 근거(공식문서): https://vercel.com/legal/terms 의 Hobby 조항에서 개인용 또는 비상업용으로만 쓰게 한 것을 확인했어요. https://vercel.com/docs/plans/hobby 에서 무료인 것도 확인했어요(확인일 2026-12-22).
- 고칠 방법: "연습과 개인 용도로만 무료예요. 실제 가게 사이트는 유료 요금제를 확인해요"를 한 줄 더해요.
- 작업 크기: 소

### 작음 · 103-6 · `training/103-next-deploy/README.md:160`

- 원문: `6. Deployments에서 실패한 배포의 점 세 개를 눌러 Redeploy해요.`
- 문제: 배포 뒤 `data/site.ts`의 `siteUrl`을 배포 주소로 바꾸는 일이 29쪽에만 있고 README 실습에는 없어요. README만 따라 하면 공유 카드 그림과 사이트맵 주소가 `http://localhost:3000`으로 남아요.
- 근거(원문대조): README의 siteUrl은 README:25와 README:43(구성 표)에만 나와요. 101강 실행에서 og:image와 sitemap 주소가 siteUrl을 따라가는 것을 확인했어요.
- 고칠 방법: 6단계 뒤에 siteUrl을 고쳐 push하고 `/sitemap.xml`을 열어 보는 단계를 더해요.
- 작업 크기: 소

### 작음 · 103-4 · `training/103-next-deploy/practice.json:83`

- 원문: `"M .gitignore",`
- 문제: `git status --short` 출력이 아직 `git add`를 하지 않은 상황인데 스테이징된 모양(`M  `)이에요. 12쪽은 ` M`으로 맞게 보여 줘요. 브랜치 만들기도 21쪽은 `git switch -c`, practice는 `git checkout -b`라 서로 달라요. s1과 s5의 Route 표도 표시 없이 줄였어요.
- 근거(실행): 로컬 저장소에서 `git status --short`를 치니 ` M .gitignore`가 나왔어요. build 표는 README와 같은 전체 모양이에요.
- 고칠 방법: 실제 출력으로 바꾸고, 브랜치 명령을 `git switch -c`로 맞춰요. 줄인 자리에는 `…`를 넣어요.
- 작업 크기: 소

### 작음 · 103-3 · `training/103-next-deploy/slides/cover.html:10`

- 원문: `오늘은 6강까지 만든 next-cafe를`
- 문제: 표지와 3쪽(slides/why.html:12) 노트는 6강까지 만든 것을 배포한다고 하는데, README와 build 화면은 7~9강까지 만든 모양이에요. 21쪽(slides/preview.html:11)의 글 끝에는 옛 강의 번호로 보이는 "(11)"이 남아 있어요.
- 근거(원문대조): README:3, README:25와 대조했고, 21쪽 그림에서 "(11)"이 보이는 것을 확인했어요.
- 고칠 방법: "9강까지 만든"으로 고치고 "(11)"은 "터미널과 Git 11강"으로 풀어 쓰거나 지워요.
- 작업 크기: 소

## 폼과 Server Action

`training/104-next-server-actions` · 판정 `보강` · 실행 확인 `일부`

실행 메모: 103 끝 모양에서 시작해 README 순서대로 쌓아 dev, build, start로 실행하고 Chromium으로 눌렀어요. Vercel에 올렸을 때 파일 쓰기가 막히는 것은 배포라서 미실행이고 Vercel 문서로 확인했어요. JavaScript 끄기는 개발자 도구 대신 Playwright 설정으로 했어요.

공통 문제 표시: R1, R2, R3, R4, R6, R7, R8

### 심각 · 104-1 · `training/104-next-server-actions/README.md:305`

- 원문: `` 핵심 개념의 세 파일(`data/menus.ts`, `app/admin/actions.ts`, `app/admin/page.tsx`)을 만들고 ``
- 문제: 실습 3에서 세 파일을 만들라고 하지만 data/menus.ts는 핵심 개념(79~88줄)에 addMenu 함수만 나와요. FILE, readMenus, readFile로 바꾼 getMenus는 6쪽 슬라이드에만 있고, 맨 위의 import { readFile, writeFile } from "node:fs/promises"와 import path from "path"에 해당하는 줄은 README, 슬라이드, 노트 어디에도 없어요. 6쪽 노트는 "위쪽 12줄은 줄였어요"라고만 해요. 슬라이드가 말한 '5강의 fs'대로 "fs"에서 가져오면 또 다른 오류가 나요. page.tsx도 import 두 줄이 빠져 있어요(106줄). 혼자 따라 하면 첫 실습에서 멈춰요.
- 근거(실행): 103 끝 모양에 README 코드를 그대로 더해 npx tsc --noEmit: Cannot find name 'readMenus', 'writeFile', 'FILE', 'getMenus', 'createMenu'(종료 코드 2). 6쪽 코드까지 더해도 Cannot find name 'path', 'readFile', 'writeFile'. 5강처럼 from "fs"로 채우면 GET /admin 500, TypeError: The "cb" argument must be of type function. Received type string ('utf8'). tools/start의 원본으로 바꾸면 tsc 0이에요. 96~103강 README에는 fs/promises, path, process.cwd()가 한 번도 안 나와요(grep).
- 고칠 방법: 실습 3을 파일마다 한 단계로 나누고 data/menus.ts와 app/admin/page.tsx를 import부터 끝까지 복사할 수 있게 보여 줘요. node:fs/promises와 98강의 fs가 어떻게 다른지, path.join(process.cwd(), ...)이 무엇인지 한 줄씩 설명해요. 핵심 개념의 같은 코드는 빼서 줄 수를 맞춰요.
- 작업 크기: 중
- 재확인: 심각 그대로. README와 6~7쪽에 보이는 코드만 모아 켜니 /admin은 getMenus is not defined, /menu는 path is not defined로 둘 다 500이에요. 빠진 import를 넣으면 200이고, 5강처럼 "fs"에서 가져오면 cb argument 오류로 다시 500이라 수강생이 혼자 넘어가기 어려워요.

### 심각 · 104-2 · `training/104-next-server-actions/practice.json:11`

- 원문: `폼 제출 시 FormData에서 이름과 가격을 꺼내 모의 Server Action(createMenu)으로 저장하고 목록이 갱신되는 흐름을 확인해요.`
- 문제: '바로 쳐 보기' 다섯 칸 중 네 칸(r104a, r104b, r104c, r104e)이 사이트에서 움직이지 않아요. 바닐라라떼, 5800을 적고 메뉴 추가를 눌러도 목록과 로그가 그대로예요. 오류 문구도 안 떠서 코드를 잘못 읽은 줄 알아요. 폼을 배우는 강의인데 폼 실습이 없는 것과 같아요.
- 근거(실행): 사이트(127.0.0.1:4178)의 '바로 쳐 보기'에서 Chromium으로 실행하고 버튼을 눌렀어요. 화면은 그대로이고 Console에 "Blocked form submission to '' because the form's frame is sandboxed and the 'allow-forms' permission is not set"가 찍혀요. site/components/practice/ReactCell.tsx 213줄이 sandbox="allow-scripts"예요. HTML 표준의 제출 절차는 submit 이벤트보다 먼저 sandbox를 보고 끝나서 onSubmit이 불리지 않아요(https://html.spec.whatwg.org/multipage/form-control-infrastructure.html, 확인 2026-12-22). 같은 칸을 allow-forms만 더해 열면 전부 움직였어요. r104a는 5번 바닐라라떼가 생기고, r104e는 0원과 redirect 순서가 나왔어요.
- 고칠 방법: ReactCell.tsx의 두 iframe에 allow-forms를 더해요. practice-check에 칸마다 버튼을 실제로 눌러 화면이 바뀌는지 보는 검사를 넣어요. 105, 112도 같이 풀려요.
- 작업 크기: 소
- 재확인: 심각 그대로. 미리보기에서 눌러 보니 r104a, r104b, r104c, r104e 네 칸이 그대로였고 화면에는 오류 문구도 없었어요. 폼이 주제인 강의에서 다섯 칸 중 네 칸이 멈춰서 심각이에요. 같은 칸에 allow-forms만 더하니 네 칸이 모두 움직였어요.

### 큼 · 104-4 · `training/104-next-server-actions/README.md:61`

- 원문: `` 폼의 `action`에 넣으면 누를 때 브라우저가 POST를 보내고, Next가 그 함수를 불러 줘요. ``
- 문제: 누르기, POST, 함수 실행, 파일 쓰기, 메모 버리기, 새 화면이 한 응답에 실려 오기가 이 강의의 중심인데 멈춘 그림(49~59줄, 5쪽)과 로그 글로만 보여요. 어느 순간에 파일과 메모와 화면이 서로 다른지 볼 수 없어요. '직접 해 보기'는 updateTag를 지운 장면 네 줄짜리 표예요. 폼 실습은 막혀 있어요(104-2).
- 근거(화면): README 49~137줄, 슬라이드 5, 8, 14, 15, 18쪽과 site/content/experiments.json의 104 항목을 봤어요. 요청이 오가는 차례를 앞뒤로 넘기거나 값을 바꾸는 곳은 없었어요.
- 고칠 방법: 브라우저, 요청, Next 서버, menus.json, 메모(menus 태그) 다섯 칸을 놓고 한 단계씩 넘기는 장면을 만들어요. updateTag 켜고 끄기, redirect 앞뒤 바꾸기, JavaScript 끄기를 고르게 하고 '지금 화면에는 몇 개가 보일까요'를 먼저 물어요.
- 작업 크기: 대

### 큼 · 104-3 · `training/104-next-server-actions/README.md:342`

- 원문: `` `data/menus.json`에서 연습으로 넣은 칸을 지워 처음 네 개로 되돌려요. ``
- 문제: 시킨 대로 파일에서 메뉴를 지워도 /admin에는 지운 메뉴가 그대로 있고 새로고침해도 안 없어져요. getMenus가 메모를 꺼내 쓰기 때문인데 이 강의는 말하지 않아요. 까닭은 세 강의 뒤 107의 32쪽에서야 나와요. 12강(105 README 29, 140줄)도 같은 지시를 해요.
- 근거(실행): 콜드브루를 더하고 actions.ts를 되돌려 저장한 뒤 menus.json을 네 개로 고쳤어요. 파일은 4개인데 화면은 '… 녹차 4800원 콜드브루 5200원', 새로고침 뒤에도 같았어요. 메뉴를 하나 더 추가하니 그때 맞춰졌어요.
- 고칠 방법: 되돌린 뒤 7강의 http://localhost:3000/api/revalidate/menus를 한 번 열라고 적어요. 이 장면을 'updateTag를 뺐을 때와 같은 까닭'으로 묶으면 복습이 돼요.
- 작업 크기: 소

### 작음 · 104-6 · `training/104-next-server-actions/README.md:340`

- 원문: `` `tools/post.sh 바닐라라떼 5800`은 이 두 단계를 한 번에 해요. ``
- 문제: 수강생의 ~/next-cafe에는 tools/post.sh가 없어요. 36쪽 한 장 요약은 이 명령을 'JS 없이 보내기'의 유일한 방법으로 적어서 치면 파일이 없다고 나와요. 197줄의 tools/compare.sh도 같아요.
- 근거(화면): 36쪽 화면에 'bash tools/post.sh 바닐라라떼 5800'이 있어요. 사이트의 /decks/104-next-server-actions/tools/ 아래 주소는 404이고 받는 법 안내가 없어요.
- 고칠 방법: 36쪽은 실습 5의 curl 명령으로 바꿔요. 본문은 강사용 도구라고 밝히거나 문장을 빼요.
- 작업 크기: 소

### 작음 · 104-5 · `training/104-next-server-actions/README.md:395`

- 원문: `출력은 실제 Next.js 16.5.1(Turbopack, Cache Components)`
- 문제: README가 412줄이라 400줄 규칙을 넘어요. 세 파일 코드를 온전히 넣으려면(104-1) 더 덜어 내야 해요.
- 근거(원문대조): wc -l 412줄. 150~155줄 표는 9쪽, 229~234줄 표는 21쪽, 251~256줄 표는 24쪽과 내용이 같아요.
- 고칠 방법: 덜어 낼 곳: 표 세 개(150~155, 229~234, 251~256)는 한 줄 결론만 남겨요. 로그 129~135와 307~313은 하나로 합쳐요. 260~266줄은 문제 해결 표(362~372)와 겹치니 표로 모아요. 395줄 제작 메모는 tools 쪽으로 옮겨요. 3줄 머리말은 세 문장으로 줄여요.
- 작업 크기: 중

### 작음 · R8-104 · `training/104-next-server-actions/README.md:400`

- 원문: `npm run dev # 다른 터미널에서 bash $T/post.sh 바닐라라떼 5800`
- 문제: 접힌 '강사용' 칸의 398, 400, 401행에만 있어요. zsh에 붙이면 T에 값이 안 들어가고 npm run dev가 실패해요. 수강생이 따라 치는 줄에는 이 문제가 없어요.
- 근거(실행): README 398~401행이 `## 강사용` 아래 <details> 안에 있어요. zsh에서 398행 → command not found: # (T는 빈 값), 400행 → Invalid project directory provided, no such directory: …/#
- 고칠 방법: 설명을 코드 칸 밖의 글이나 표로 빼고, 명령 칸에는 칠 글자만 남겨요. 칸 안의 윗줄로 옮기면 그 줄도 zsh에서 `command not found: #`가 나요. check-markdown에 bash 칸의 `# 설명`을 막는 검사를 더하면 다시 생기지 않아요.
- 작업 크기: 소
- 재확인: 심각에서 작음으로 바꿈. 해당 줄은 398, 400, 401행뿐이고 모두 접힌 '강사용' 칸 안이에요. zsh에서 실패하는 것은 맞지만 수강생이 따라 치는 단계가 아니에요.

### 작음 · 104-7 · `training/104-next-server-actions/quiz.json:38`

- 원문: `"use server";\n\nexport async function createMenu(formData: FormData)`
- 문제: m1은 꼭 필요한 두 조건을 묻는데 문제 칸 코드에 "use server"와 async가 그대로 보여요. 읽기만 하면 풀려요.
- 근거(원문대조): quiz.json m1의 code와 정답 1번('"use server"; 지시어와 async 함수')을 견줬어요.
- 고칠 방법: 두 조건이 빠진 코드를 주고 어떤 오류가 날지 고르게 해요.
- 작업 크기: 소

## 폼 결과와 오류 표시 (useActionState)

`training/105-next-action-state` · 판정 `보강` · 실행 확인 `전부`

실행 메모: README 순서대로 쌓아 dev에서 눌렀고 문제 해결 표의 오류도 하나씩 만들어 봤어요. 강사용 제작 명령(demo.js, gen.py)은 대상이 아니라 돌리지 않았어요.

공통 문제 표시: R1, R2, R3, R4, R7

### 심각 · 105-1 · `training/105-next-action-state/README.md:240`

- 원문: `` 칸 아래에 `state.errors?.name[0]`을 빨간 글씨로 그려요. ``
- 문제: 적힌 대로 쓰면 가격만 틀렸을 때 errors.name이 없어서 화면 전체가 오류로 바뀌어요. 실습 5의 네 가지 값(299~302줄)이 모두 여기에 걸려서 칸 아래 문구를 하나도 못 봐요. 18쪽 화면의 코드는 state.errors?.name && (...)로 맞는데 18쪽 노트, 33쪽 화면, README는 틀린 모양이에요. MenuForm의 끝 모양 코드도 README에 없어서 맞춰 볼 곳이 없어요(178줄은 '그대로'라는 주석뿐).
- 근거(실행): README대로 만든 MenuForm을 켜고 (빈칸, 4500), (바닐라라떼, -500), (바닐라라떼, 사천오백), (바닐라라떼, 4500.5)를 보냈어요. 넷 다 Runtime TypeError: Cannot read properties of undefined (reading '0')이고 폼이 사라져요. npx tsc --noEmit은 error TS18048: 'state.errors.name' is possibly 'undefined'. tools/start의 코드로 바꾸면 네 문구가 적힌 대로 나왔어요.
- 고칠 방법: state.errors?.name?.[0]이나 18쪽의 && 모양으로 고치고, 실습 3에 MenuForm.tsx를 처음부터 끝까지 넣어요. 왜 물음표가 두 번 필요한지 '가격만 틀렸을 때' 장면으로 보여 줘요. 18쪽 노트와 33쪽도 같이 고쳐요.
- 작업 크기: 중
- 재확인: 심각 그대로. 적힌 식을 두 칸에 넣고 (빈칸, 4500), (바닐라라떼, -500), (바닐라라떼, 사천오백)을 보내니 셋 다 화면 전체가 This page couldn't load로 바뀌었고 tsc는 TS18048이었어요. 18쪽 화면에는 맞는 코드가 있지만 같은 쪽 노트와 33쪽이 틀린 식을 되풀이해서 바로잡아 주지 못해요.

### 심각 · 105-2 · `training/105-next-action-state/practice.json:10`

- 원문: `useActionState 결과 메시지와 prevState`
- 문제: '바로 쳐 보기' 다섯 칸 중 네 칸(r105a, r105b, r105c, r105d)이 사이트에서 움직이지 않아요. 추가, 검사하고 추가, 메뉴 추가, 제출해 보기를 눌러도 메시지도 오류도 안 떠요. 결과를 화면에 알려 주는 법을 배우는 강의에서 아무 말도 없는 폼을 보게 돼요.
- 근거(실행): 사이트(127.0.0.1:4178)의 '바로 쳐 보기'에서 Chromium으로 실행하고 버튼을 눌렀어요. 화면은 그대로이고 Console에 "Blocked form submission to '' because the form's frame is sandboxed and the 'allow-forms' permission is not set"가 찍혀요. site/components/practice/ReactCell.tsx 213줄이 sandbox="allow-scripts"예요. HTML 표준의 제출 절차는 submit 이벤트보다 먼저 sandbox를 보고 끝나서 onSubmit이 불리지 않아요(https://html.spec.whatwg.org/multipage/form-control-infrastructure.html, 확인 2026-12-22). 같은 칸을 allow-forms만 더해 열면 전부 움직였어요. r105b는 '가격은 숫자로 적어 주세요', r105c는 저장된 메뉴 2개가 나왔어요.
- 고칠 방법: ReactCell.tsx의 두 iframe에 allow-forms를 더하고 네 칸을 직접 눌러 확인해요. 폼이 살아나면 r105b의 다른 어긋남이 보이니 같이 고쳐요. 가격을 비우면 칸은 '가격은 숫자로 적어 주세요'라고 하는데, README 82줄과 실제 Zod 4.6.7은 '가격은 0원보다 커야 해요'예요(r105e의 검사 함수도 같아요). r105a는 제목이 useActionState인데 코드는 useState와 onSubmit이니, React.useActionState로 바꾸거나 제목에 흉내 낸 코드라고 적어요.
- 작업 크기: 소
- 재확인: 심각 그대로. 미리보기에서 r105a, r105b, r105c를 눌러도 아무 일이 없었고, r105d도 같은 까닭으로 멈췄어요. 다섯 칸 중 네 칸이라 심각이고, allow-forms만 더하니 네 칸이 모두 움직였어요.

### 큼 · 105-4 · `training/105-next-action-state/README.md:59`

- 원문: `` 액션이 `return`한 값이 다음 `state`가 되고, 화면이 다시 그려져요. ``
- 문제: 누르면 pending이 true가 되고, 서버가 돌려준 값이 state가 되고, 화면이 다시 그려지고, 칸이 defaultValue로 돌아가요. 이 차례가 이 강의의 중심인데 그림과 글로만 있어요. 오류 뒤에 칸이 왜 비는지, values를 돌려주면 왜 남는지는 순서를 봐야 이해돼요. '직접 해 보기'는 useFormStatus 한 장면만 다뤄요.
- 근거(화면): README 49~63줄, 슬라이드 5, 9, 10, 13, 27쪽과 experiments.json의 105 항목을 봤어요. prevState, state, pending, 칸의 값을 한 화면에서 단계별로 보여 주는 곳은 없었어요.
- 고칠 방법: 칸의 값, pending, 서버의 prevState, 돌려준 객체, 새 state를 한 줄씩 놓고 앞뒤로 넘기는 장면을 만들어요. 이름과 가격을 바꿔 보고 values를 돌려줄지 고르게 해요. 104, 106과 같은 도구를 써요.
- 작업 크기: 대

### 큼 · 105-3 · `training/105-next-action-state/README.md:313`

- 원문: `` 페이지 HTML에서 네 칸의 값을 그대로 옮겨 빈 이름과 `-500`을 보내요. ``
- 문제: 네 칸의 값을 찾는 명령이 없어요. 실습 1의 grep은 이제 아무것도 못 찾아요. curl로 받은 HTML에는 따옴표가 &quot;로 적혀 있어서 '그대로' 옮기면 400이 와요. 이 명령은 오류 문구만 골라 보여 줘서 화면에는 아무것도 안 나오고, 다음 줄의 개수는 4라서 막힌 것인지 잘못 보낸 것인지 모르고 지나가요.
- 근거(실행): HTML의 value를 글자 그대로 넣어 보내니 400, 로그는 Error: Invalid Server Actions request. &quot;를 따옴표로 바꾸니 200과 오류 두 줄이 왔어요. 옛 $ACTION_ID_ curl을 다시 보내면 409 Failed to find Server Action이에요.
- 고칠 방법: 네 칸을 뽑고 &quot;를 되돌리는 명령을 주거나, 개발자 도구 Elements에서 복사하는 순서를 적어요. 명령 끝에 상태 코드도 찍게 해서 200과 400을 구별하게 해요.
- 작업 크기: 소

### 큼 · 105-5 · `training/105-next-action-state/practice.json:44`

- 원문: `if (price.trim() === "" || Number.isNaN(num)) errors.price = "가격은 숫자로 적어 주세요";`
- 문제: 실습 다섯 칸 어디에도 useActionState, useFormStatus, Zod가 없어요. useState와 손으로 쓴 검사로 흉내 내서 배운 함수를 한 번도 쳐 보지 못해요. 흉내도 진짜와 달라요. 가격 빈칸에 이 칸은 '가격은 숫자로 적어 주세요'라고 하는데, 교안(82, 361줄)과 16쪽, z2 해설, 실제 Zod는 '가격은 0원보다 커야 해요'예요. 같은 검사가 r105b(20줄)와 r105e(44줄) 두 곳에 있어요.
- 근거(실행): allow-forms를 넣고 r105b에 이름만 적어 보내니 '가격은 숫자로 적어 주세요'가 나왔어요. README의 MenuSchema를 zod 4.6.7로 돌리니 빈칸은 '가격은 0원보다 커야 해요'였어요. practice.json에서 useActionState는 10줄 제목에만 있어요. 실습 엔진은 React 19라 106의 칸들은 진짜 React.useOptimistic을 써요.
- 고칠 방법: r105a와 r105d는 React.useActionState와 form action으로, r105c는 useFormStatus로 다시 써요(엔진에 useFormStatus를 더해야 하는지 확인해요). 검사 칸은 zod를 엔진에 넣거나, 못 넣으면 빈칸 결과를 진짜와 맞추고 흉내라고 밝혀요.
- 작업 크기: 중

### 작음 · 105-8 · `training/105-next-action-state/README.md:276`

- 원문: `같은 내용을 거의 동시에 두 번 보내면 막지 않은 서버는 둘 다 저장해요.`
- 문제: 어떻게 두 번 보내는지 없고, 방금 만든 버튼은 막혀 있어서 따라 할 수 없어요. 아래 로그의 createMenu({})는 11강 폼으로 보낸 것인데 그 말이 없어서 내 로그의 createMenu({"message":""}, {})와 달라요. 19쪽에는 '11강의 버튼'이라고 적혀 있어요.
- 근거(실행): 막은 버튼을 두 번 누르니 하나만 저장됐어요. disabled를 지우고 두 번 누르니 둘 다 저장됐고, 둘째 요청은 첫 답이 온 뒤 출발했어요(4.0초, 6.2초). 로그는 createMenu({"message":""}, {})였어요.
- 고칠 방법: disabled를 잠깐 지우고 두 번 눌러 보게 하고, 로그를 12강 폼으로 다시 떠요.
- 작업 크기: 소

### 작음 · 105-6 · `training/105-next-action-state/README.md:361`

- 원문: `` `z.string().trim().min(1, "가격을 적어 주세요").pipe(...)`처럼 빈칸 검사를 앞에 둬요 ``
- 문제: 점 세 개 자리에 이 강의의 z.coerce.number({...}).int().positive()를 넣으면 dev에서는 돌지만 타입 오류가 나서 npm run build가 막혀요.
- 근거(실행): zod 4.6.7, TypeScript 5.9.3에서 npx tsc --noEmit: error TS2345: Argument of type 'ZodCoercedNumber<unknown>' is not assignable. z.coerce.number<string>({...})로 적으면 통과해요.
- 고칠 방법: 끝까지 적은 예를 보여 주고 z.coerce.number<string>으로 써요.
- 작업 크기: 소

### 작음 · 105-7 · `training/105-next-action-state/README.md:387`

- 원문: `` 출력은 `tools/demo.js`로 실제 Next.js 16.5.1 ``
- 문제: README가 419줄이라 400줄 규칙을 넘어요. MenuForm 전체 코드를 넣으려면(105-1) 더 줄여야 해요.
- 근거(원문대조): wc -l 419줄. 84~91줄 표는 22쪽, 76~82줄 표는 16쪽과 내용이 같아요.
- 고칠 방법: 덜어 낼 곳: 84~91줄 표, 242~254줄 스키마 출력(76~82줄 표로 충분해요), 304~311줄 HTML 출력, 387줄 제작 메모, 3줄 머리말의 뒤 절반. 65~74줄 스키마는 실습 3으로 옮겨 한 번만 보여 줘요.
- 작업 크기: 중

### 작음 · 105-9 · `training/105-next-action-state/quiz.json:38`

- 원문: `export async function createMenu(\n prevState: MenuFormState,\n formData: FormData,`
- 문제: m1은 매개변수를 어떻게 고칠지 묻는데 문제 칸에 고친 코드가 그대로 있어요.
- 근거(원문대조): quiz.json m1의 code와 정답 2번을 견줬어요.
- 고칠 방법: 11강 모양을 보여 주고 고친 모양을 고르게 해요.
- 작업 크기: 소

## 낙관적 업데이트 (useOptimistic)

`training/106-next-optimistic` · 판정 `보강` · 실행 확인 `전부`

실행 메모: 네 가지 버튼(props만, useTransition, 끝 모양, !soldOut)을 한 번과 두 번 누르고, 실패는 dev와 운영(build, start)에서 모두 봤어요.

공통 문제 표시: R1, R2, R3, R4

### 심각 · 106-1 · `training/106-next-optimistic/README.md:104`

- 원문: `| 실패하면 | 그대로 | 그대로 | 원래 값으로 돌아가요 |`
- 문제: 표는 저장이 실패해도 props 버튼과 useTransition 버튼은 '그대로'라고 해요. 실제로 catch 없는 useTransition 버튼은 관리 화면 전체가 'This page couldn't load'로 바뀌고 목록과 폼이 다 사라져요. useOptimistic도 catch가 없으면 같아요. 이 표를 믿으면 try와 catch를 안내 문장용으로만 여기고 빼먹기 쉬워요. 21쪽 노트와 문제 f2는 오류 화면이 뜬다고 옳게 말해서 서로 달라요.
- 근거(실행): toggleSoldOut에 throw를 넣고 눌렀어요. useTransition만: dev와 운영(next build, start) 모두 2.4초에 화면이 'This page couldn't load. A server error occurred. Reload to try again.' useOptimistic에서 catch만 뺀 것도 운영에서 같았어요. props만: 버튼은 그대로지만 dev 오류 창이 떠요. README의 끝 모양은 적힌 대로 되돌아왔어요. React 문서도 startTransition 안의 오류는 error boundary로 간다고 적어요(https://react.dev/reference/react/useTransition, 확인 2026-12-22).
- 고칠 방법: 세 칸을 '버튼은 그대로, 오류는 Console에만', '화면 전체가 오류 화면으로 바뀌어요', 'catch가 있으면 원래 값으로 돌아가고 안내가 떠요'로 고쳐요. 실습에서 catch를 지우고 눌러 보는 단계를 넣어요. 57줄의 '되돌리는 코드를 따로 쓰지 않아도'에도 catch는 필요하다고 덧붙여요.
- 작업 크기: 소
- 재확인: 심각 그대로. README의 useTransition 버튼에 throw를 넣고 누르니 dev와 운영(next build, next start) 모두 페이지 전체가 This page couldn't load로 바뀌었어요. React 문서도 오류 경계 화면이 뜬다고 적어요(https://react.dev/reference/react/useTransition, 확인 2026-12-22). 21쪽 노트와 문제 f2가 맞게 말하지만 이 표를 고쳐 주는 말은 아니에요.

### 큼 · 106-2 · `training/106-next-optimistic/README.md:56`

- 원문: `이 값은 transition이 끝나면 사라지고 그때의 props로 돌아가요.`
- 문제: 보여 주는 값, props, 서버 파일이 시간에 따라 갈라졌다 다시 만나는 것이 이 강의 전부인데 멈춘 그림(47~52줄, 16쪽, 21쪽)으로만 설명해요. r106c와 r106d는 진짜로 움직여서 좋지만 1초 만에 지나가고 props 값은 안 보여요. 되돌아가는 순간 무엇이 바뀐 것인지 멈춰서 볼 수 없어요.
- 근거(화면): 사이트에서 네 칸을 눌러 봤어요. r106d는 안내와 서버 값만 보여 줘요. '직접 해 보기'는 두 번 누르는 장면이고 실패 장면은 없어요. 슬라이드 5, 12, 16, 21쪽은 그림이에요.
- 고칠 방법: 누름, 요청 출발, 서버 답(성공이나 실패), transition 끝을 한 단계씩 넘기는 장면을 만들어요. '화면에 그린 값', 'props', 'menus.json' 세 줄을 나란히 두고 성공과 실패, catch 있고 없음을 고르게 해요. 넘기기 전에 버튼 글자를 예상하게 해요.
- 작업 크기: 대

### 작음 · 106-6 · `training/106-next-optimistic/README.md:81`

- 원문: `하늘이 판매 중으로 바꾸려던 라떼가 끝까지 품절인 거예요.`
- 문제: 하늘이 누구인지 이 강의에도 앞의 두 강의에도 나오지 않아요. 색 이름으로 읽혀 한 번 멈추게 돼요.
- 근거(원문대조): 104, 105, 106 README에서 '하늘'을 찾으니 이 한 줄뿐이에요.
- 고칠 방법: '점장이'나 '우리가'로 바꿔요.
- 작업 크기: 소

### 작음 · 106-3 · `training/106-next-optimistic/README.md:204`

- 원문: `// return 안 <button onClick={toggle}>...</button>`
- 문제: return 안에 그대로 넣으면 button과 글자가 나란히 있어 감싸는 태그가 없다는 오류가 나요. 11쪽 슬라이드에는 span이 있는데 README에는 없어요.
- 근거(실행): 붙여 넣고 npx tsc --noEmit: error TS1005: ')' expected. span으로 감싸니 tsc 0이고 적힌 대로 움직였어요.
- 고칠 방법: <span className="flex items-center gap-2">로 감싼 return 전체를 보여 줘요.
- 작업 크기: 소

### 작음 · 106-5 · `training/106-next-optimistic/README.md:335`

- 원문: `버튼이 되돌아가요. 새로고침하면 지금 목록이 보여요`
- 문제: 지우기 기능이 없는 앱이라 이 장면은 파일을 손으로 고쳐야 만들 수 있어요. 그러면 새로고침해도 지운 메뉴가 그대로 보이고 누를 때마다 또 실패해요. 28쪽도 같은 말을 해요.
- 근거(실행): menus.json에서 라떼를 지우고 버튼을 눌러 안내가 뜨는 것을 본 뒤 새로고침했더니 라떼가 그대로 있었어요.
- 고칠 방법: 다른 창에서 액션으로 지웠을 때의 이야기라고 밝히고, 손으로 지웠다면 /api/revalidate/menus를 먼저 열라고 적어요.
- 작업 크기: 소

### 작음 · 106-4 · `training/106-next-optimistic/practice.json:11`

- 원문: `두 번 누르면 결국 원래 값으로 돌아가는 문제를 체험해요.`
- 문제: r106a를 두 번 누르면 중간에 '판매 중'이 1.5초쯤 보였다가 품절로 돌아가요. 교안(81줄)과 5쪽은 '판매 중은 한 번도 그려지지 않아요'라고 해서 같은 장면이 다르게 보여요.
- 근거(실행): 사이트에서 0초와 0.6초에 눌렀더니 1.57초 '판매 중', 3.08초 '품절'이었어요. 진짜 next-cafe에서는 4.1초까지 내내 품절이었어요.
- 고칠 방법: 줄에 남은 요청이 없을 때만 화면 값을 바꾸도록 흉내를 고쳐요.
- 작업 크기: 소

### 작음 · 106-7 · `training/106-next-optimistic/slides/op2.html:14`

- 원문: `transition 밖에서 set하면 React가 경고하고 값이 바로 돌아가요`
- 문제: 15쪽과 문제 o1의 정답은 값이 '곧바로' 원래대로 돌아간다고 해요. 이 강의 코드로 해 보면 Console 경고는 뜨지만 버튼은 '판매 중'인 채로 서버 답을 기다려요. 직접 해 본 사람은 '밖에서 불러도 되네'라고 생각하기 쉬워요. startTransition 안에 두라는 조언은 맞아요.
- 근거(실행): set을 startTransition 바로 위로 옮긴 것을 세 번, startTransition을 뺀 것을 두 번 눌렀어요. 다섯 번 모두 0.1초에 '판매 중'이 되고 2초 응답 뒤까지 '품절'로 돌아가지 않았어요. 경고는 'An optimistic state update occurred outside a transition or action'이에요. React 문서는 잠깐 보였다가 바로 돌아간다고 일반적으로 설명해요(https://react.dev/reference/react/useOptimistic, 확인 2026-12-22).
- 고칠 방법: 'React가 경고해요. 값이 언제 돌아갈지 보장되지 않아요'로 바꾸고, 문제 o1의 정답 문장도 경고와 '보장되지 않는다'로 고쳐요.
- 작업 크기: 소

## HTTP 요청과 API 만들기

`training/107-next-http` · 판정 `보강` · 실행 확인 `일부`

실행 메모: README의 Console 코드와 curl을 차례대로 돌리고 오류 장면과 build의 Route 표도 확인했어요. 26쪽 axios 코드는 설치해 돌리지 않고 npm에 1.22.0이 있는 것만 확인했어요.

공통 문제 표시: R1, R2, R3, R4, R6

### 심각 · 107-1 · `training/107-next-http/README.md:91`

- 원문: `` 끝 모양은 이 폴더의 `tools/start`와 같아요. ``
- 문제: data/orders.ts를 만들라고 하는데 README가 보여 주는 것은 '줄임'이라고 적은 조각이고, 18쪽도 40~50번 줄뿐이에요. getOrders의 몸통은 33쪽 오류 화면 안에 한 번 나오지만, updateOrderStatus, deleteOrder, saveOrders의 몸통과 addOrder에서 번호, 합계, 시각을 만드는 부분, Order 타입, import는 README에도 슬라이드에도 없어요. PATCH도 README에는 글뿐이고 20쪽 코드에는 import가 없어요. README는 끝 모양이 '이 폴더의 tools/start'에 있다고 하지만 사이트에서 읽는 사람에게는 링크가 없어요. 여기서 멈추면 뒤의 실습을 하나도 못 해요.
- 근거(실행): README의 조각으로 orders.ts를 만들고 npx tsc --noEmit: '@/data/orders' has no exported member 'addOrder', 'getOrders', 'deleteOrder', 'updateOrderStatus', error TS1108. 슬라이드 글자를 전부 찾아도 이 함수들의 정의가 없어요. 사이트의 tools/start는 링크가 아니고 /decks/107-next-http/tools/start/ 아래 주소는 404예요.
- 고칠 방법: data/orders.ts를 타입, 읽고 쓰기, 더하기, 바꾸기와 지우기 네 토막으로 나눠 전부 보여 주고 [id]/route.ts도 온전히 넣어요. 표(65~79줄)와 겹치는 57~60줄 설명을 줄여 자리를 만들어요.
- 작업 크기: 중
- 재확인: 심각 그대로. README의 조각을 그대로 data/orders.ts에 두니 파싱 오류로 /api/orders가 500이었어요. 바꾸기, 지우기, 저장 함수의 몸통은 README와 슬라이드 어디에도 없고, 사이트 107강에는 tools/start로 가는 링크가 없어서 이 강의의 실습 전체가 막혀요.

### 심각 · 107-2 · `training/107-next-http/README.md:284`

- 원문: `curl -i -X DELETE http://localhost:3000/api/orders/2`
- 문제: 앞의 Console 실습에서 1번 주문을 지웠으니 바로 뒤의 curl로 넣는 주문은 다시 1번이에요. 교안은 id가 2라고 적고(278줄) 2번을 지우라고 해요. 따라 하면 204가 나와야 할 자리에서 404가 두 번 나와요. 18쪽과 21쪽도 2번이에요. 같은 실습의 앞부분도 앞 강의에서 이어 오면 어긋나요. 106강 실습은 모카를 품절로 바꾼 채 끝나고 되돌리라는 말이 없어서, 107강 첫 Console 코드가 201이 아니라 400 '모카는 지금 품절이에요'로 시작하고 PATCH와 DELETE도 404예요.
- 근거(실행): tools/start의 orders.ts로 README의 Console 코드와 curl을 차례대로 실행했어요. 201 응답은 {"id":1,"customer":"바다",...}이고 DELETE /api/orders/2는 404, 404였어요. 번호는 남은 주문의 가장 큰 번호에 1을 더해요.
- 고칠 방법: curl의 번호를 1번으로 바꾸거나 '방금 받은 id를 넣어요'라고 적고, 18쪽과 21쪽의 번호도 맞춰요. 실습 첫머리에 '관리 화면에서 모카가 품절이면 눌러서 판매 중으로 돌려놓아요'를 넣어요(106강 끝에 넣어도 돼요).
- 작업 크기: 소
- 재확인: 심각 그대로. README 순서대로 Console 코드와 curl을 돌리니 새 주문은 id 1이었고 DELETE /api/orders/2는 두 번 다 404였어요. 앞에서 만들지 않은 주문을 지우라는 명령이라 보려던 204가 나오지 않아요.

### 심각 · 107-4 · `training/107-next-http/practice.json:19`

- 원문: `GET, POST, PATCH, DELETE, PUT 요청을 보내 200, 201, 204, 400, 404, 405 상태 코드와 res.ok를 직접 확인해요.`
- 문제: 상태 코드를 익히는 r107b가 진짜 API와 다르게 답해요. 메서드만 PATCH나 DELETE로 바꾸고 보내면 /api/orders에 '404 없는 주소예요'가 떠요. 진짜는 405예요. 없는 주소에 PUT을 보내면 이 칸은 405인데 진짜는 404예요. 같은 강의 15쪽은 GET /api/orders/1이 405라고 보여 줘요. POST 본문도 거꾸로예요. 처음부터 적혀 있는 {"customer":"바다","total":5500}은 이 칸에서 201이지만 진짜는 400이고, 수업에서 쓰는 items 본문은 이 칸에서 400이에요. total을 1로 적어도 1원 주문이 만들어져서, 합계는 서버가 정한다는 18쪽 내용과도 어긋나요.
- 근거(실행): 사이트의 r107b: PATCH /api/orders 404, DELETE /api/orders 404, PUT /api/none 405. 실제 next-cafe에 curl: PATCH, DELETE /api/orders 405, GET과 POST /api/orders/1 405, PUT /api/none 404.
- 고칠 방법: 주소를 먼저 보고 그 주소에 있는 메서드인지 확인하게 고쳐요. 없는 주소는 404, 주소는 있는데 함수가 없으면 405예요. POST 본문은 수업과 같은 items 모양으로 바꾸고 이름, 가격, 합계는 칸 안의 메뉴 표에서 채워요. practice-check에 이 기대값들을 넣어요.
- 작업 크기: 소
- 재확인: 심각 그대로. 미리보기의 r107b에서 /api/orders에 PATCH와 DELETE를 보내면 404인데, 실제 API에 curl로 보내면 405예요. 주문 본문의 성공과 실패도 실제 API와 반대라서, 상태 코드를 익히는 칸이 틀린 예측을 가르쳐요.

### 심각 · 107-3 · `training/107-next-http/slides/why2.html:3`

- 원문: `Server Action은 우리 앱의 폼과 버튼만 부를 수 있어요`
- 문제: 사실과 반대예요. 11강은 '누구나 부를 수 있는 POST 주소'라고 가르쳤고, 이 강의 23쪽과 실습 끝(300~318줄)은 curl로 toggleSoldOut을 불러요. 이 제목을 믿으면 액션 안에서 값이나 사람을 확인하지 않아도 된다고 생각해요. 노트는 '밖에서는 부를 이름이 없어요'라고 하고, README 37, 83줄과 문제 w2의 정답도 '우리 앱 전용'이라고 해요.
- 근거(실행): manifest에서 찾은 번호로 curl -X POST /admin, 본문 [3]을 보내니 200과 toggleSoldOut(3) 로그가 찍히고 모카가 품절이 됐어요. Next.js 문서는 Server Action이 화면을 거치지 않은 직접 POST로도 닿으니 안에서 인증과 권한을 확인하라고 적어요(https://nextjs.org/docs/app/guides/data-security, 확인 2026-12-22).
- 고칠 방법: 제목을 'Server Action의 주소와 번호는 Next가 정해요'로 바꿔요. '번호가 바뀌어 다른 앱이 쓰기에 불편할 뿐, 막힌 것은 아니에요'를 붙이고 104의 22~23쪽을 가리켜요. README 표와 w2의 보기, 해설도 같이 고쳐요.
- 작업 크기: 소
- 재확인: 심각 그대로. 앱 밖에서 curl로 부르니 200이 오고 모카의 품절이 바뀌었어요. Origin 머리말을 빼도 됐고, 함수 번호는 /admin이 브라우저로 보내는 JS 파일 안에 그대로 있었어요. Next.js 문서도 직접 POST로 닿으니 액션 안에서 인증과 권한을 확인하라고 적어요(https://nextjs.org/docs/app/guides/data-security, 확인 2026-12-22).

### 작음 · 107-5 · `training/107-next-http/README.md:95`

- 원문: `export class OrderError extends Error {}`
- 문제: 자바스크립트의 class, extends, instanceof가 처음 나오는데 README에는 설명이 없고 '시작하기 전에'에도 없어요. 18쪽과 19쪽 노트에 한 문장씩만 있어요.
- 근거(원문대조): 66~103강 README와 자바스크립트, React 슬라이드에서 instanceof와 extends Error를 찾으니 107이 처음이에요.
- 고칠 방법: 코드 아래에 'Error에 우리 이름표를 붙인 것'과 'instanceof로 그 이름표인지 확인'을 두 줄로 적고, 파이썬 클래스 강의를 가리켜요.
- 작업 크기: 소

### 작음 · 107-6 · `training/107-next-http/practice.json:42`

- 원문: `fetch 함정 3가지(stringify·method·204 json)`
- 문제: r107e는 버튼을 누르면 정해 둔 글이 바뀌는 카드예요. 요청도 오류도 실제로 일어나지 않아 바꿔 볼 것이 없어요.
- 근거(화면): 사이트에서 눌러 보고 코드를 읽었어요. TRAPS 배열의 글자만 보여 줘요.
- 고칠 방법: new Request(...)와 new Response(null, { status: 204 }).json()은 브라우저에서 진짜 오류를 내요. 수강생이 코드를 고쳐 오류를 없애게 바꿔요.
- 작업 크기: 중

## URL로 검색 상태 관리하기

`training/108-next-url-state` · 판정 `보강` · 실행 확인 `전부`

실행 메모: README의 명령, 코드, 오류를 dev와 build+start에서 모두 돌렸어요. 실습 칸(practice.json) 4개는 코드를 읽기만 했어요.

공통 문제 표시: R1, R2, R3, R4, R7

### 큼 · 108-2 · `training/108-next-url-state/README.md:346`

- 원문: `timer = window.setTimeout(() => update("q", value), 300);`
- 문제: 7단계의 300ms 기다리기를 넣은 뒤 카를 치고 바로 '높은 가격순'을 고르면 주소가 /menu?q=카로 끝나 정렬이 사라져요. 정렬 상자는 높은 가격순을 보여 주는데 목록은 아니에요. 라를 치고 0.3초 안에 '소개'를 누르면 소개로 가지 못하고 /menu?q=라로 끌려와요. 예약해 둔 update가 글자를 친 순간의 searchParams를 들고 있고, 페이지를 떠나도 예약이 안 지워지기 때문이에요. 29쪽(slides/er5.html:9)도 같은 코드예요.
- 근거(실행): Next.js 16.5.1, React 19.3.1, Chromium: 카 입력 100ms 뒤 정렬 선택 → 마지막 주소 /menu?q=카. 라 입력 100ms 뒤 소개 클릭 → build+start에서는 주소가 /menu?q=라로 남고 dev에서는 약 1.2초에 되돌아와요.
- 고칠 방법: 예약이 실행될 때 new URLSearchParams(window.location.search)로 지금 주소를 다시 읽고, 정렬을 바꾸거나 페이지를 떠날 때 clearTimeout을 불러요. 한 가지 바꿔 보기로 '치자마자 정렬을 고르면?'을 넣으면 이 까닭까지 배울 수 있어요.
- 작업 크기: 중

### 큼 · 108-1 · `training/108-next-url-state/slides/default.html:4`

- 원문: `defaultValue={searchParams.get("q")&#160;??&#160;""}`
- 문제: 검색칸에 라를 친 뒤 메뉴 줄의 '메뉴'를 누르면 주소는 /menu로 돌아가고 메뉴 넷이 보이는데 검색칸에는 '라'가 그대로 남아요. 뒤로 가기도 같아요. 5단계에서 만든 링크로도 겪어요. '모카 보러 가기'로 갔다가 홈에서 '싼 메뉴부터 보기'를 누르면 주소는 ?sort=price-asc인데 검색칸은 '모카', 정렬 상자는 '기본 순서'예요. 여기서 라를 치면 q=모카라가 되어 메뉴가 0개예요. 주소가 곧 상태라고 가르치는 강의인데 입력칸만 주소를 따라오지 않는 까닭을 어디서도 말하지 않아요. 먼저 고칠 곳은 README:177과 README:183이고, 18쪽(slides/default.html:4)과 요약(slides/cheatsheet.html:19)에도 같은 코드가 있어요.
- 근거(실행): README 코드 그대로 Next.js 16.5.1, React 19.3.1, Chromium에서 dev와 build+start 둘 다 재현했어요. 공식 문서(https://github.com/vercel/next.js/blob/canary/docs/01-app/02-guides/preserving-ui-state.mdx, 2026-12-22 확인)는 Cache Components에서 페이지를 떠나도 숨겨 둘 뿐이라 입력 값이 남는다고 설명해요.
- 고칠 방법: 정렬 상자는 value={searchParams.get("sort") ?? ""}로 주소에 묶어요. 검색칸은 주소의 q가 밖에서 바뀌면 맞춰 주거나, 이 장면을 '막히는 장면'으로 넣고 defaultValue는 처음 한 번만 쓰인다는 것과 페이지가 숨겨진 채 남는다는 것을 가르쳐요.
- 작업 크기: 중

### 작음 · 108-3 · `training/108-next-url-state/README.md:225`

- 원문: `` 두 값을 다 지운 뒤 `router.replace`에 넘기는 주소를 Node로 비교해 봐요. ``
- 문제: README가 440줄이라 400줄 규칙을 넘어요. 덜어 낼 곳은 넷이에요. 225~244줄의 두 번째 Node 비교(본문이 화면은 똑같다고 적은 내용), 277~283줄의 dev 로그, 350~360줄의 Node 시간표(바로 아래 362~366줄의 실제 dev 로그와 같은 말), 416줄의 긴 강사용 문단이에요. 앞의 셋만 빼도 400줄 아래로 내려가요.
- 근거(원문대조): wc -l 440. training/CLAUDE.md의 'README는 400줄 아래' 규칙과 대조했어요.
- 고칠 방법: 위 네 곳을 빼고, 빈 물음표가 남지 않게 하는 까닭은 update 함수 설명 한 문장에 합쳐요.
- 작업 크기: 소

### 작음 · rvn4-108-1 · `training/108-next-url-state/practice.json:19`

- 원문: `?q=카&sort=price-asc처럼 두 파라미터를 함께 적용하고`
- 문제: r108b의 안내는 ?q=카&sort=price-asc를 적용해 보라고 하는데 버튼에는 그 조합이 없어요. 있는 것은 ?q=카&sort=price-desc와 ?sort=price-asc이고, 주소를 적는 칸도 없어서 코드를 고쳐야만 볼 수 있어요.
- 근거(실행): 사이트에서 센 버튼은 ?q=카&sort=price-desc, ?sort=price-asc, ?q=라&q=모 세 개이고 입력 칸은 0개예요. 세 버튼의 결과와 배열이 올 때 빈 글자로 막는 동작은 맞아요.
- 고칠 방법: 안내를 ?q=카&sort=price-desc로 고쳐요. 이 조합은 모카가 먼저 나와서 정렬이 눈에 보여요.
- 작업 크기: 소
- 재확인에서 새로 찾은 결함이에요.

### 작음 · 108-4 · `training/108-next-url-state/slides/min2.html:10`

- 원문: `page를 저장하고 1장과 같은 명령으로 받아 봐요.`
- 문제: 7쪽 노트가 '1장과 같은 명령'이라고 하는데 1쪽은 표지예요. 그 curl 명령은 4쪽에 있어요. 노트를 듣고 따라 하려는 사람이 명령을 못 찾아요.
- 근거(원문대조): slides/send.html(4쪽)에 curl 명령이 있고 slides/cover.html(1쪽)에는 없어요.
- 고칠 방법: '4쪽과 같은 명령'으로 고쳐요.
- 작업 크기: 소

## 전역 상태 관리 (Context, Zustand)

`training/109-next-zustand` · 판정 `보강` · 실행 확인 `전부`

실행 메모: README 코드 칸만으로는 완성되지 않아 빠진 부분은 tools/start로 채워 돌렸어요. 실습 칸 5개는 코드를 읽기만 했어요.

공통 문제 표시: R1, R2, R3, R4, R7

### 큼 · 109-1 · `training/109-next-zustand/README.md:124`

- 원문: `` `stores/cart-store.ts`를 만들어요. 맨 위에는 `CartItem`(`menuId`, `name`, `price`, `qty`)과 `CartStore` ``
- 문제: 혼자 따라 치면 파일이 완성되지 않아요. CartItem과 CartStore 타입은 글로만 있고 코드 칸에는 없어서 첫 store부터 오류가 나요. CartContext(91줄), CartCount를 /cart 링크로 두는 것(335줄이 누르라고 하지만 만들라고 한 적은 없어요), layout 감싸기(278줄), 서버 섞임을 보여 주는 ServerPeek(210줄), 학습 목표에 있는 CartList와 app/cart/page.tsx(331줄)도 글뿐이에요. 슬라이드 6쪽과 32쪽은 가운데를 …로 줄였어요. 완성 코드는 강사용 tools/start에만 있고, 사이트는 강사용 절부터 잘라 내서 수강생에게 안 보여요.
- 근거(실행): README 코드 칸만 이어 붙여 tsc를 돌렸어요. 126줄 칸: error TS2304: Cannot find name 'CartStore' 외 TS7006 8건. 186줄 칸: Cannot find name 'create'. 224, 241줄 칸: TS2305 … no exported member 'CartStore'. 사이트가 자르는 곳은 training/site/lib/markdown.ts의 split(/^## 강사용/)이에요.
- 고칠 방법: cart-store.ts, CartContext.tsx, CartCount.tsx, CartList.tsx, app/cart/page.tsx, ServerPeek.tsx의 전체 코드를 접는 칸으로 넣어요. 400줄이 걱정이면 사이트에 '이 강의 끝 모양 내려받기'를 붙이고 본문에서 가리켜요.
- 작업 크기: 중

### 큼 · rvn4-109-1 · `training/109-next-zustand/practice.json:44`

- 원문: `bg-gray-900 text-white px-3 py-2 rounded text-sm`
- 문제: r109e는 /menu와 /cart를 오가도 장바구니가 남는지 보는 칸인데, 지금 있지 않은 쪽의 버튼이 안 보여요. 처음에는 '/cart'가, 장바구니로 가면 '/menu'가 흰 바탕에 흰 글자예요. 파란 '장바구니 0잔' 버튼으로 가는 길은 있지만 메뉴로 돌아오는 버튼을 찾을 수 없어서, 오가며 확인하는 단계를 할 수 없어요.
- 근거(화면): 사이트에서 찍은 화면에 글자가 하나만 보이고, Chromium에서 잰 색도 글자 rgb(255, 255, 255)에 메뉴 줄 바탕이 투명이에요. 칸이 쓰는 bg-gray-900이 site/components/practice/ReactCell.tsx의 MINI_UTILS에 없어요. 안 보이는 버튼을 눌러 보면 아메리카노 2잔, 모카 1잔, 합계 14,500원은 안내대로 남아요.
- 고칠 방법: MINI_UTILS에 bg-gray-900을 더하거나, 칸의 메뉴 줄 바탕을 이미 있는 bg-blue-600으로 바꾸고 고른 글자색도 맞춰요.
- 작업 크기: 소
- 재확인에서 새로 찾은 결함이에요.

### 작음 · 109-5 · `training/109-next-zustand/README.md:115`

- 원문: `` ``` ``
- 문제: README가 405줄이에요. 115~122줄의 npm 설치 출력, 되풀이되는 '0잔, 3잔' 로그, 384~386줄의 강사용 문단을 줄이면 400줄 아래로 내려가요. 다만 109-1에서 빠진 코드를 넣으면 다시 넘으니 접는 칸이나 내려받기로 두는 편이 나아요.
- 근거(원문대조): wc -l 405. training/CLAUDE.md의 400줄 규칙과 대조했어요.
- 고칠 방법: 위 세 곳을 줄여요.
- 작업 크기: 소

### 작음 · 109-4 · `training/109-next-zustand/practice.json:20`

- 원문: `useSyncExternalStore`
- 문제: 실습 r109b와 r109c는 zustand 대신 useSyncExternalStore로 만든 흉내 store를 보여 줘요. README:28은 이 훅을 다루지 않는다고 했고, 109a와 109c에 쓴 useRef도 React 강의에서 배운 적이 없어요. 수강생이 고칠 칸 옆에 모르는 코드가 길게 있어 무엇을 봐야 할지 헷갈려요.
- 근거(원문대조): 109-next-zustand/practice.json의 r109b, r109c 코드와 README:28, scope/88-react-state-effect.md의 '다루지 않아요' 목록을 대조했어요.
- 고칠 방법: 흉내 store를 접거나 '이 부분은 zustand가 해 주는 일이라 안 봐도 돼요'라고 한 줄 적어요. 되도록 create와 selector 줄만 고치게 해요.
- 작업 크기: 소

### 작음 · rvn4-109-2 · `training/109-next-zustand/practice.json:43`

- 원문: `Provider 안의 같은 store를 공유하는 /menu와 /cart 화면을`
- 문제: r109e의 안내는 Provider 안의 같은 store를 나눠 쓴다고 하는데, 코드에는 Provider도 store도 없어요. App의 useState 하나를 탭 두 개가 같이 볼 뿐이라, 이 강의가 가르친 Zustand 구조를 확인하지 못해요.
- 근거(원문대조): practice.json 44줄의 코드에 createContext, useContext, useSyncExternalStore, store가 한 번도 나오지 않아요. 상태는 const [items, setItems] = useState<Item[]>([])예요.
- 고칠 방법: r109b의 작은 store를 가져와 메뉴 화면과 장바구니 화면을 따로 컴포넌트로 나누고 둘 다 useCartStore로 읽게 해요. 코드를 그대로 둔다면 안내를 '부모 하나의 state를 두 화면이 같이 써요'로 고쳐요.
- 작업 크기: 중
- 재확인에서 새로 찾은 결함이에요.

### 작음 · 109-2 · `training/109-next-zustand/slides/cheatsheet.html:12`

- 원문: `useEffect(() => store.persist.rehydrate()`
- 문제: 36쪽 한 장 요약의 한 줄을 그대로 옮겨 치면 타입 오류가 나요. 의존 배열도 없어서 그릴 때마다 다시 불러와요. 본문(README:256)과 22쪽은 중괄호와 [store]가 있는 바른 모양이에요.
- 근거(실행): tsc: error TS2322: Type 'Promise<void>' is not assignable to type 'void | Destructor'.
- 고칠 방법: useEffect(() => { store.persist.rehydrate(); }, [store])로 고쳐요.
- 작업 크기: 소

### 작음 · 109-3 · `training/109-next-zustand/slides/er2.html:11`

- 원문: `메뉴 page는 15강의 error.tsx 화면이 돼요.`
- 문제: 30쪽 노트가 error.tsx를 15강에서 만들었다고 하는데, error.tsx는 4강(97)에서 만들었어요. 다시 찾아보려고 15강을 열면 없어요.
- 근거(원문대조): 97-next-special-files/README.md:96이 app/menu/error.tsx를 만들고, 108(15강) README와 슬라이드에는 error.tsx가 없어요(grep 0건).
- 고칠 방법: '4강의 error.tsx'로 고쳐요.
- 작업 크기: 소

## TanStack Query: 조회와 캐시

`training/110-next-tanstack-query` · 판정 `보강` · 실행 확인 `전부`

실행 메모: README 코드를 그대로 한 번, 빠진 목록 코드를 tools/start로 채워 한 번 돌렸어요. 실습 칸 4개는 코드를 읽기만 했어요.

공통 문제 표시: R1, R2, R3, R4, R7

### 심각 · 110-1 · `training/110-next-tanstack-query/README.md:213`

- 원문: `{/* data.map으로 주문 번호, 손님, 메뉴와 잔 수, 상태를 한 줄씩 그려요 */}`
- 문제: OrderBoard.tsx를 README대로 치면 주문이 한 줄도 안 보여요. 주문을 그리는 자리에 '한 줄씩 그려요'라는 주석 한 줄뿐이고, 직접 써 보라는 말은 없어요. 완성 코드는 README, 슬라이드, 노트, 실습 칸 어디에도 없어요(8쪽 실습 칸의 비슷한 코드는 자료 모양이 달라요). 주문을 넣으면 '아직 주문이 없어요'까지 사라져서 빈 화면이 되고 오류도 없어요. 303줄의 완료 표시와 18강, 19강의 /orders 확인이 모두 이 목록을 써요.
- 근거(실행): 목록 코드를 찾은 곳: README 전체, 슬라이드 35장의 화면과 노트, 실습 칸 4개, 111강과 112강의 README와 슬라이드, 사이트 페이지의 링크. 슬라이드에는 35쪽의 'data.map(…)' 글자뿐이고 111강도 이 목록을 다시 싣지 않아요. 8쪽 실습 칸 r110a에 비슷한 data.map이 있지만 주문 모양이 summary 한 칸이라 items 배열을 그리는 코드로 옮길 수 없어요. 완성 코드는 GitHub 레포의 tools/start에만 있고, 그 안내가 있는 강사용 칸은 사이트에 나오지 않아요.
- 고칠 방법: tools/start/components/OrderBoard.tsx의 <ul>…</ul> 약 25줄을 README 코드 칸에 그대로 넣어요. 9쪽 화면 캡처 옆에도 data.map 줄을 보여 줘요.
- 작업 크기: 소
- 재확인: 심각 그대로. README 코드 칸 다섯 개를 그대로 넣고 Next.js 16.5.1에서 켰어요. 주문을 넣고 7초 뒤 화면에는 '오후 7:00:26에 받아 왔어요' 한 줄만 있고, 281줄의 '1번 하늘 님 · 아메리카노 2잔 준비 중'도 303줄의 초록 '완료'도 나오지 않았어요.

### 작음 · 110-2 · `training/110-next-tanstack-query/README.md:83`

- 원문: `` 캐시를 바로 보여 주고 `staleTime`이 지났으면 다시 받기 ``
- 문제: 다른 화면에 갔다 오면 캐시를 바로 보여 준다고만 적었는데, 5분 넘게 떠나 있으면 캐시가 지워져 다시 '주문을 불러오는 중이에요'부터 시작해요. 이 시간을 정하는 gcTime은 강의에 한 번도 안 나와서, staleTime이 캐시를 언제까지 두는지도 정한다고 오해하기 쉬워요.
- 근거(실행): build+start에서 API를 1.5초 늦추고 쟀어요. 65초 뒤 돌아오면 옛 목록이 바로 보이고 새 요청 1번, 325초 뒤 돌아오면 0.5초 시점에 '주문을 불러오는 중이에요'. 공식 문서(https://raw.githubusercontent.com/TanStack/query/main/docs/framework/react/guides/important-defaults.md, 2026-12-22 확인)도 안 쓰는 캐시는 5분 뒤 지운다고 해요.
- 고칠 방법: 표에 '(떠난 지 5분 안이면)'을 넣고, staleTime 설명 뒤에 'staleTime은 낡음, gcTime은 지우는 때' 한 문장을 더해요. 16쪽 실습 r110b에 5분 뒤 칸을 하나 넣으면 눈으로 구별돼요.
- 작업 크기: 소

### 작음 · 110-3 · `training/110-next-tanstack-query/README.md:199`

- 원문: `if (isError) {`
- 문제: 31쪽의 계산대 태블릿처럼 계속 켜 두는 화면에서 서버가 7초쯤 끊기면, 잘 보이던 주문 목록이 통째로 사라지고 '주문을 불러오지 못했어요' 한 줄만 남아요. data는 그대로 있는데 isError를 먼저 보고 돌아가기 때문이에요.
- 근거(실행): 첫 성공 뒤 /api/orders를 실패하게 막았더니 12.5초에 목록이 오류 문구로 바뀌고, 서버를 살리자 20.3초에 돌아왔어요.
- 고칠 방법: data가 있으면 목록을 두고 위에 '새 주문을 못 받고 있어요'를 보여 주는 모양을 실제 상황 파트에 한 번 보여 줘요.
- 작업 크기: 소

### 작음 · 110-6 · `training/110-next-tanstack-query/README.md:242`

- 원문: `` ``` ``
- 문제: README가 405줄이에요. 242~253줄의 dev 시작 로그, 277~301줄에 되풀이되는 curl JSON, 77~83줄 표 가운데 슬라이드 24쪽과 겹치는 줄, 380줄 강사용 문단을 줄이면 110-1의 목록 코드를 넣고도 400줄 아래로 내려가요.
- 근거(원문대조): wc -l 405. training/CLAUDE.md의 400줄 규칙과 대조했어요.
- 고칠 방법: 위 네 곳을 줄이고 그 자리에 data.map 코드를 넣어요.
- 작업 크기: 소

### 작음 · 110-5 · `training/110-next-tanstack-query/practice.json:12`

- 원문: `useCallback`
- 문제: 실습 r110a~r110c가 useCallback을, r110c가 useRef까지 써요. 둘 다 scope/88과 scope/89에서 일부러 뺀 훅이고 이 강의도 설명하지 않아요. useQuery 흉내를 내려고 넣은 코드라 수강생이 배울 줄은 아니에요.
- 근거(원문대조): practice.json의 r110a, r110b, r110c 코드와 scope/88-react-state-effect.md, scope/89-react-function-props.md를 대조했어요.
- 고칠 방법: 흉내 코드를 useCallback 없이 쓰거나, '여기는 useQuery가 대신 해 주는 부분'이라고 표시해요.
- 작업 크기: 소

### 작음 · 110-4 · `training/110-next-tanstack-query/slides/client.html:19`

- 원문: `그래서 TanStack Query 공식 문서도 이 모양을 권해요.`
- 문제: 10쪽 노트가 useState로 QueryClient를 만드는 모양을 공식 문서가 권한다고 하는데, App Router 안내는 getQueryClient() 함수를 쓰고 '사이에 Suspense 경계가 없으면 useState로 만드는 것을 피하라'고 적어요. 수강생이 문서를 열면 다른 코드가 나와 헷갈려요. 이 강의 코드는 잘 돌아가요.
- 근거(공식문서): https://raw.githubusercontent.com/TanStack/query/main/docs/framework/react/guides/advanced-ssr.md 68~72줄(2026-12-22 확인): NOTE: Avoid useState when initializing the query client if you don't have a suspense boundary …
- 고칠 방법: '공식 문서의 Pages Router 예제가 쓰는 모양이에요. App Router 안내는 getQueryClient 함수를 써요'로 고쳐요.
- 작업 크기: 소

## TanStack Query: 변경과 미리 불러오기

`training/111-next-query-mutation` · 판정 `보강` · 실행 확인 `전부`

실행 메모: README 코드 칸만으로 한 번, tools/start로 채워 한 번 돌렸어요. 밀리초 기록은 기록 코드가 없어 순서만 확인했어요. 실습 칸 4개는 코드를 읽기만 했어요.

공통 문제 표시: R1, R2, R3, R4, R7

### 큼 · 111-1 · `training/111-next-query-mutation/README.md:164`

- 원문: `` 그다음 `components/OrderAdmin.tsx`를 만들어요(`'use client'`, `useQuery`와 `useMutation`, 위 핵심 개념의 버튼). ``
- 문제: OrderAdmin.tsx의 전체 코드가 없어요. 핵심 개념의 조각에는 import, queryClient를 꺼내는 줄, useQuery, 목록을 도는 map, 주문 한 줄의 모양이 빠져 있어요. 그런데 176줄은 HTML이 정확히 <ul class="mt-6 space-y-3"></ul>이라 하고, 181줄은 <span class="flex-1">을 grep해요. 그 클래스 이름은 만들라고 한 적이 없으니 스스로 만든 화면에서는 빈 결과가 나와요. page 조각도 import와 제목이 없고, 관리 화면으로 가는 링크는 강사용(302줄)에만 있어요. README만 보면 QueryClient를 어디서 꺼내는지 몰라 new QueryClient()로 채우기 쉬운데, 그러면 오류 없이 화면이 안 바뀌어요.
- 근거(실행): README 60, 77줄 코드 칸을 그대로 넣고 tsc: OrderAdmin.tsx와 page.tsx에서 오류 13건(Cannot find name 'queryClient', 'o', 'connection' …). README에는 useQueryClient가 0번 나와요(7쪽 화면 글자와 quiz에만 있어요). new QueryClient()로 채우면 tsc 통과, PATCH만 나가고 1번은 '완료로 바꾸기' 그대로였어요. tools/start 코드로는 적힌 출력이 모두 나왔어요.
- 고칠 방법: OrderAdmin.tsx(46줄)와 page.tsx(35줄) 전체를 실습에 넣고, 핵심 개념의 조각은 그 코드의 줄 번호를 가리키게 해요. README가 344줄이라 넣을 자리가 있어요. /admin의 링크 만들기도 할 일로 적어요.
- 작업 크기: 소

### 작음 · rvn4-111-2 · `training/111-next-query-mutation/practice.json:27`

- 원문: `staleTime 동안 추가 GET이 나가지 않는 것을 확인해요.`
- 문제: 안내가 말하는 것 가운데 칸에서 볼 수 없는 것이 있어요. r111c는 staleTime 동안 GET이 안 나가는지 확인하라고 하지만 칸에 staleTime도 시간도 없고, 요청 수는 버튼에 따라 0이나 1로 정해 둔 숫자예요. r111a는 /admin/orders와 /orders의 캐시를 비교하라고 하지만 화면에는 '화면 캐시'와 '서버 DB'가 있어요(11줄).
- 근거(실행): r111c에서 'prefetch 있음'을 누르고 3초를 기다려도 0회 그대로였고, 코드에서 GET 수를 바꾸는 곳은 setClientGets(0)과 setClientGets(1)뿐이에요. r111a의 두 칸 제목은 '화면 캐시 (["orders"])'와 '서버 DB (orders.json)'예요.
- 고칠 방법: r111c는 안내에서 staleTime 부분을 빼거나, r110b처럼 남은 시간을 보여 주고 다시 열기 버튼을 넣어요. r111a의 안내는 '화면 캐시와 서버 값이 어떻게 달라지는지'로 고쳐요.
- 작업 크기: 소
- 재확인에서 새로 찾은 결함이에요.

### 작음 · rvn4-111-1 · `training/111-next-query-mutation/practice.json:35`

- 원문: `실패 시 onError에서 저장해 둔 이전 스냅샷(before)으로 되돌리는 패턴을 체험해요.`
- 문제: 앞 줄이 끝나기 전에 다음 줄을 누르면 실제 TanStack Query와 다른 결과가 나와요. r111d는 처음부터 실패로 켜져 있는데, 0.8초 안에 두 줄을 이어 누르면 둘 다 실패했는데도 1번이 '완료'로 남아요. r111b는 1번이 끝나는 순간 아직 바꾸는 중인 2번 버튼이 '완료로 바꾸기'로 풀려요. r111a는 0.25초 안에 두 줄을 누르면 PATCH 두 번이 성공했다고 찍히고도 1번이 서버에서 '준비 중'으로 돌아가요.
- 근거(실행): r111d는 0.4초, r111b는 0.5초, r111a는 0.12초 간격으로 눌러 확인했어요(r111a는 스크립트로만 재현했고 0.2초 간격을 준 실제 클릭에서는 정상이에요). README 117줄의 진짜 코드는 onSettled에서 다시 받아 바로잡는데 r111d의 실패 쪽에는 이 단계가 없어요. @tanstack/query-core 5.108.7의 MutationObserver로 같은 간격을 재면 1번이 끝난 뒤에도 isPending은 true, variables는 2예요. 한 줄씩 기다리며 누르면 세 칸 모두 안내대로 돼요.
- 고칠 방법: r111d의 실패 쪽에도 onSettled를 넣어 서버 값으로 다시 맞추고 로그 한 줄을 찍어요. r111b는 마지막에 누른 번호가 끝났을 때만 isPending을 꺼요. r111a는 setServerDb와 setQueryCache를 앞의 값을 받는 함수 모양으로 바꿔요.
- 작업 크기: 소
- 재확인에서 새로 찾은 결함이에요.

### 작음 · 111-3 · `training/111-next-query-mutation/quiz.json:234`

- 원문: `` `await connection()` 덕분에 ``
- 문제: 실제 상황 s2 문제의 정답과 해설은 ◐와 새 주문이 보이는 까닭을 connection()으로 돌려요. 그런데 connection()을 빼고 build해도 표는 ◐이고 새 주문도 첫 HTML에 있어요. 19쪽 노트도 빼도 같은 표가 나왔다고 말해서 강의 안에서 서로 달라요.
- 근거(실행): app/admin/orders/page.tsx에서 connection 두 줄을 지우고 npm run build: '├ ◐ /admin/orders'. npm start 뒤 4번 주문을 넣고 curl하면 4번이 바로 들어 있었어요.
- 고칠 방법: 정답을 '주문 읽기가 요청 때까지 미뤄져 틀만 build 때 만들기 때문'으로 고치고, connection()은 그 뜻을 분명히 적어 두는 줄이라고 해설에 적어요.
- 작업 크기: 소

### 작음 · 111-2 · `training/111-next-query-mutation/slides/pending.html:15`

- 원문: `disabled 덕분에 바꾸는 중에 1번을 또 눌러 PATCH를 두 번 보내는 일도 막아요.`
- 문제: 1번을 바꾸는 중에 2번을 누르면 1번 버튼이 다시 '완료로 바꾸기'로 돌아와 또 눌려요. mutation 하나를 세 줄이 같이 써서 variables가 마지막에 누른 번호만 기억하기 때문이에요. 이 쪽은 2번과 3번은 그대로 누를 수 있다고 알려 주니, 느린 네트워크에서는 막는다는 설명과 다른 화면을 봐요. 두 PATCH가 겹치면 파일 저장 하나가 사라지기도 해요.
- 근거(실행): PATCH를 800ms 늦추고 1번, 2번을 차례로 눌렀어요. 2번을 누른 직후 1번은 '완료로 바꾸기'이고 막히지 않아 PATCH /api/orders/1이 두 번 나갔어요. curl로 1번과 2번을 동시에 PATCH하면 10번 가운데 5번은 하나가 '준비 중'으로 남았어요.
- 고칠 방법: 노트의 문장을 '한 번에 한 줄만 누를 때'로 좁혀요. 주문 한 줄을 OrderRow 컴포넌트로 나눠 useMutation을 줄마다 두면 풀린다는 것을 '한 가지 바꿔 보기'로 넣어요.
- 작업 크기: 소

## 미니 프로젝트: 카페 주문 앱

`training/112-next-cafe-order` · 판정 `보강` · 실행 확인 `전부`

실행 메모: 18강 완성본(tools/start) 위에 README 코드 칸을 얹어 dev와 build+start에서 돌렸어요. Vercel 배포는 안내만 있어 하지 않았어요. 실습 칸 5개는 코드를 읽기만 했어요.

공통 문제 표시: R1, R3, R4, R7

### 심각 · 112-1 · `training/112-next-cafe-order/README.md:194`

- 원문: `}, [state.orderId, clear]);`
- 문제: 주문을 한 번 마친 손님은 이 앱에서 다시 주문하지 못해요. 1번 주문 뒤 메뉴 줄로 /menu에 가서 모카를 담으면 '장바구니 1잔'이 되는데, '장바구니'를 누르는 순간 0잔이 되고 화면은 여전히 '1번 주문을 받았어요'예요. 주문 폼도 안 나와요. 담은 것은 localStorage에서도 지워져요. F5를 눌러야 풀려요. 바로 다음 실습인 306줄(가격을 바꿔 2번 주문 보내기)과 품절 장면(모카를 담아 둔 채 주문하기)이 모두 두 번째 주문이라, 메뉴 줄로 옮겨 다니면 여기서 막혀요. 11~18강을 모두 모은 마지막 결과물이 두 번째 손님을 받지 못하는 셈이에요. Next.js가 떠난 페이지를 숨겨 두기만 해서 useActionState의 orderId가 남고, 다시 보일 때 useEffect가 또 돌아 clear()를 부르기 때문이에요.
- 근거(실행): README 순서대로 손님 탭은 '주문 현황 보기' 링크로, 가게는 다른 탭으로 옮겨 다녀도 같았어요. 이름 칸은 0개, localStorage의 cart는 빈 배열이었고 새로 고침해야 풀렸어요. https://nextjs.org/docs/app/api-reference/config/next-config-js/cacheComponents (2026-12-22 확인)는 cacheComponents가 켜져 있으면 떠난 페이지의 state가 남고, 다시 보일 때 effect를 새로 만든다고 적어요.
- 고칠 방법: useEffect를 지우고 액션을 감싸요: useActionState(async (prev, formData) => { const next = await placeOrder(prev, formData); if (next.orderId) clear(); return next; }, initialState). 완료 화면은 state.orderId && items.length === 0일 때만 보여 줘요. 여기까지만 고치면 두 번째 주문 폼 아래에 빨간 글자로 '1번 주문을 받았어요'가 남아요. 그래서 아래쪽 문구 조건도 state.message && !state.errors && !state.orderId로 바꿔요. 세 곳을 다 고쳐 돌려 보니 두 번째 장바구니가 남고 다음 번호로 주문됐어요. '한 번 더 주문하기'를 실습 단계로 넣고 14쪽, 확인 문제 d3, 문제 해결 표의 useEffect 설명도 같이 고쳐요.
- 작업 크기: 중
- 재확인: 심각 그대로. dev와 build 뒤 start에서 모두 재현했어요. 첫 주문 뒤 메뉴에서 녹차 2잔을 담고 위쪽 메뉴의 장바구니를 누르면 0잔으로 지워지고 '1번 주문을 받았어요'만 남아서, 바로 다음 실험인 바다의 2번 주문과 모카 품절 주문을 할 수 없어요.

### 심각 · rvn4-112-1 · `training/112-next-cafe-order/practice.json:12`

- 원문: `<form onSubmit={handleSubmit}`
- 문제: 실습 칸 다섯 개 가운데 세 개(r112a, r112c, r112d)가 폼을 보내는 데서 멈춰요. 'placeOrder 실행'이나 '주문하기'를 눌러도 화면이 그대로이고 콘솔 칸에도 아무 말이 없어요. r112a는 검사 결과 네 가지를 하나도 볼 수 없어요. r112c는 이름을 비워도 오류가 없고 적어도 장바구니가 2잔 그대로예요. r112d는 주문이 0건이라 주문 현황과 주방 완료까지 갈 수 없어요.
- 근거(실행): tools/form112.cjs, headless Chromium, 2026-12-22
- 고칠 방법: ReactCell.tsx 213줄과 214줄의 sandbox를 "allow-scripts allow-forms"로 바꿔요. 문서의 CSP에 form-action 'none'이 있어서 밖으로 보내는 폼은 계속 막혀요. 칸 쪽만 고친다면 form을 없애고 버튼의 onClick으로 바꿔요.
- 작업 크기: 소
- 재확인: 심각 그대로. 주 세션이 사이트에서 다시 눌러 봤어요. r112a와 r112c는 폼을 보내는 순간 "Blocked form submission"이 찍히고 화면은 그대로예요. 같은 원인인 104, 105강 칸도 다른 쪽이 따로 확인했어요. r112d는 이번에 누르지 못했어요.
- 재확인에서 새로 찾은 결함이에요.

### 심각 · 112-2 · `training/112-next-cafe-order/slides/cmp1.html:13`

- 원문: `placeOrder는 우리 앱의 form만 부를 수 있고`
- 문제: Server Action은 우리 앱의 폼만 부를 수 있다고 가르쳐요. 사실은 주소와 액션 번호만 알면 누구나 POST로 부를 수 있어요. 이 말을 믿으면 'Server Action에는 검사나 로그인 확인을 안 넣어도 된다'고 판단해요. 11강과 12강에서 누구나 부를 수 있다고 가르친 것과 반대이고, 같은 README의 66줄과도 어긋나요. 화면(cmp1.html:6 '우리 앱의 폼만 불러요'), README:82 표, quiz c1의 정답 '우리 앱 폼 전용으로'까지 세 곳이 같아요.
- 근거(실행): curl로 /cart에 Next-Action 머리글을 붙여 POST하니 브라우저 없이 {"message":"1번 주문을 받았어요","orderId":1}이 왔고, Origin 머리글이 없어도 200으로 주문이 저장됐어요. 이 강의의 tools/action.sh가 하는 일이기도 해요. 공식 문서(https://github.com/vercel/next.js/blob/canary/docs/01-app/02-guides/data-security.mdx 281줄, 2026-12-22 확인): it is reachable via a direct POST request, not just through your application's UI. 104-next-server-actions/README.md:238과 105-next-action-state/README.md:58도 누구나 부를 수 있다고 적어요.
- 고칠 방법: '우리 앱의 폼이 부르라고 만든 입구예요. 막힌 것은 아니라서 서버 검사는 똑같이 해요(11강)'로 고쳐요. README:82, cmp1 화면과 노트, quiz c1의 보기 3을 같이 고쳐요.
- 작업 크기: 소
- 재확인: 심각 그대로. 재판정(rv-next4)은 같은 강의 다른 쪽이 바르게 가르친다고 큼으로 봤어요. 주 세션은 심각으로 정했어요. 확인 문제 c1이 'placeOrder는 우리 앱 폼 전용'을 정답으로 채점하고, 같은 말을 적은 107-3이 재판정에서 심각으로 확정됐어요. 서버 함수에 로그인 확인을 빼도 된다고 판단하게 하는 설명이에요.

### 큼 · 112-5 · `training/112-next-cafe-order/README.md:24`

- 원문: `` 18강의 끝 모양 `~/next-cafe`(Next.js 16.5.1, `npm run dev`의 `http://localhost:3000`)를 이어서 고쳐요. ``
- 문제: 앞 강의를 모두 모으는 강의인데 시작할 파일을 받을 곳이 없어요. 16, 17, 18강은 완성 코드를 본문에 다 싣지 않아서(109-1, 110-1, 111-1) README만 따라온 사람은 18강 끝 모양을 만들지 못해요. 하나라도 비어 있으면 /orders에 주문이 안 보이거나 /admin/orders가 없어 4파트의 흐름을 끝까지 볼 수 없어요. 완성본(tools/start)은 강사용 절에만 나오고, 사이트는 그 절을 잘라 내요. 이 강의에서 새로 쓰는 actions.ts와 OrderForm.tsx는 전체 코드가 있어서 시작점만 있으면 혼자 끝낼 수 있어요.
- 근거(실행): README의 '강사용' 앞에서 tools/start를 찾으면 0건이에요. training/site/lib/markdown.ts의 split(/^## 강사용/)이 그 뒤를 자르고, 내려받기 버튼은 미니 프로젝트에만 있어요. 앞 세 강의의 코드 칸만으로는 109, 111은 tsc 오류, 110은 주문 줄 0개였어요. 18강의 완성본에 이 강의 코드 칸 셋을 얹으면 tsc 0건, 화면도 적힌 대로 나왔어요.
- 고칠 방법: 사이트에 '시작 파일(18강 끝 모양)'과 '끝 모양' 내려받기를 붙이고 '시작하기 전에' 첫 줄에서 가리켜요. 미니 프로젝트의 starter, solution 틀을 그대로 쓰면 돼요.
- 작업 크기: 중

### 큼 · 112-4 · `training/112-next-cafe-order/README.md:78`

- 원문: `서버의 파일이나 데이터베이스에 있어야 하는 값이면 서버 컴포넌트에서 읽어요.`
- 문제: 새 상태를 둘 곳을 고르는 질문 순서대로 하면 이 앱의 주문 목록이 서버 컴포넌트로 가요. 주문은 서버 파일에 있으니 1번 질문에서 '예'이고, 22쪽은 처음 '예'가 나오는 곳에 두라고 해요. 5번 질문(서버 목록을 계속 새로 받기)은 1번이 '예'인 값에만 해당해서 TanStack Query에는 절대 닿지 못해요. 바로 위 76줄 표와 21쪽은 주문 목록을 TanStack Query에 두었다고 하니 서로 어긋나요. 이 과목을 마무리하는 판단 기준이라 다른 앱에서 그대로 쓰면 5초마다 바뀌는 목록을 서버 컴포넌트에 둬요.
- 근거(원문대조): slides/where.html(22쪽)의 다섯 질문과 '처음 예가 나오는 곳에 둬요' 노트를 README:76, slides/states.html(21쪽)의 표와 대조했어요.
- 고칠 방법: 1번을 둘로 갈라요. '서버에 있어야 하나요?'가 예면 '열어 둔 채로 계속 새로 받아야 하나요?'를 물어 예는 TanStack Query, 아니오는 서버 컴포넌트로 보내요. 21쪽의 다섯 상태를 이 순서에 하나씩 넣어 보는 장면을 두면 확인까지 돼요.
- 작업 크기: 소

### 큼 · 112-3 · `training/112-next-cafe-order/README.md:323`

- 원문: `손님이 모카만 빼고 다시 주문하면 돼요.`
- 문제: 담아 둔 모카가 품절되면 모카만 빼라고 하는데, 그렇게 할 버튼이 앱에 없어요. /cart에는 '비우기'뿐이고, /menu의 모카 카드는 품절이 되면 − 단추 대신 '오늘은 품절이에요'만 보여요. 아메리카노까지 모두 비우고 다시 담아야 해요. 이 강의가 실제 상황으로 고른 장면이라 따라 하면 바로 겪어요. 28쪽 화면과 노트, 31쪽 표, 문제 해결표(라떼 줄)도 같은 말을 해요.
- 근거(실행): 모카 1잔과 아메리카노 1잔을 담고 품절로 바꾼 뒤 주문했어요. '모카는 지금 품절이에요'가 뜬 뒤 /cart의 버튼은 비우기, 주문하기 둘이고, /menu 모카 카드의 버튼은 0개였어요(F5 뒤에도 같아요).
- 고칠 방법: CartList의 줄마다 useCartStore의 remove를 부르는 '빼기' 버튼을 달아요. store에 remove가 이미 있어서 몇 줄이면 되고, 손으로 고쳐 볼 실습으로도 좋아요.
- 작업 크기: 소

### 작음 · 112-6 · `training/112-next-cafe-order/README.md:280`

- 원문: `(만든 방법은 강사용 칸에 있어요)`
- 문제: README가 428줄이에요. 280~292줄의 다섯 결과는 '만든 방법은 강사용 칸에 있어요'라고 하는데 사이트에는 강사용이 없어서 따라 할 수 없고, 문제 해결표와 '직접 해 보기'에 같은 문구가 또 나와요. 이 묶음과 296~302줄의 dev 로그, 80~86줄 비교표 가운데 24쪽과 겹치는 셋째 칸, 388줄 강사용 문단을 줄이면 400줄 아래로 내려가요.
- 근거(원문대조): wc -l 428. training/site/lib/markdown.ts가 강사용 절을 자르는 것을 확인했고, 다섯 결과는 tools/action.sh로 돌려 글자까지 같게 나왔어요.
- 고칠 방법: 다섯 결과 묶음은 빼고, 이름 빈칸과 품절처럼 브라우저에서 직접 볼 수 있는 둘만 단계로 남겨요.
- 작업 크기: 소

### 작음 · rvn4-112-2 · `training/112-next-cafe-order/practice.json:36`

- 원문: `bg-gray-900 text-white px-3 py-2 rounded text-xs gap-2`
- 문제: r112d의 위쪽 메뉴에서 고르지 않은 버튼 세 개의 글자가 거의 안 보여요. 흰 글자가 옅은 회색 버튼 위에 있어서 '장바구니', '주문 현황', '주방 관리'를 읽기 어려워요. 버튼 모양은 보여서 차례로 눌러 볼 수는 있어요.
- 근거(화면): Chromium에서 잰 색이 글자 rgb(255, 255, 255), 바탕 rgb(239, 239, 239)예요(명암비 약 1.15:1). 칸이 쓰는 bg-gray-900과 bg-gray-700이 ReactCell.tsx의 MINI_UTILS에 없어서 바탕색이 빠져요. 폼 문제를 고친 뒤에도 남아요.
- 고칠 방법: MINI_UTILS에 bg-gray-900, bg-gray-700, border-t, pt-2를 더해요. 109강 r109e도 같이 나아져요.
- 작업 크기: 소
- 재확인에서 새로 찾은 결함이에요.
