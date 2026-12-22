# Supabase 결함 기록

교안 전체 조사 1단계 기록이에요. 등급과 판정 기준은 [판정 기준](../RUBRIC.md)에 있어요. 줄 번호는 조사를 시작한 커밋(fc011d4a) 기준이에요.

| 교안 | 실행 확인 | 심각 | 큼 | 작음 | 판정 |
| --- | --- | ---: | ---: | ---: | --- |
| Supabase 소개 (`training/113-supabase-intro`) | 일부 | 0 | 1 | 3 | 보강 |
| 데이터베이스 사용하기 (`training/114-supabase-database`) | 일부 | 1 | 1 | 6 | 보강 |
| 로그인과 사용자별 데이터 (`training/115-supabase-auth`) | 일부 | 1 | 2 | 2 | 보강 |
| 파일 저장소 (Storage) (`training/116-supabase-storage`) | 일부 | 2 | 2 | 6 | 보강 |

## Supabase 소개

`training/113-supabase-intro` · 판정 `보강` · 실행 확인 `일부`

실행 메모: PGlite(PostgreSQL 19)에 anon 역할을 흉내 내 키마다 다른 결과를 확인했고, 요금과 한도, 연결 문자열, 키 이름을 supabase.com 문서와 대조했어요. 프로젝트 만들기, 대시보드, 실제 curl은 계정이 필요해서, 로컬 스택은 Docker가 필요해서 돌리지 않았어요.

공통 문제 표시: R1, R2, R4, R6, R8

### 큼 · 113-1 · `training/113-supabase-intro/README.md:56`

- 원문: `` 표마다 RLS를 켜고 정책을 두지 않아요. 그래서 publishable 키로 Data API에 물으면 빈 목록 `[]`이 와요. ``
- 문제: publishable 키 요청이 `[]`로 오는 까닭을 RLS와 정책만으로 설명해요. 실제로는 표 권한(GRANT)을 먼저 보고, 권한이 없으면 `[]`가 아니라 `42501 permission denied`가 와요. Supabase는 2026년에 새 표의 자동 GRANT를 끄는 쪽으로 기본값을 바꾸고 있어서, 프로젝트에 따라 수강생이 교안과 다른 오류를 봐요. 6쪽 화면에도 그 칸(Grant API access to new tables automatically)과 끄라는 권고가 보이는데, 노트는 "Data access 칸은 기본값 그대로 둬요"라고만 해요. "직접 해 보기"는 "권한이 없다는 오류가 와요"를 틀린 답으로 처리해요. 같은 설명이 README 229~239줄과 279줄, 12쪽, 19쪽, 문제 d2와 c2, experiments.json 4728줄 묶음에도 있어요.
- 근거(공식문서): PGlite에 anon 역할을 흉내 내 menus.sql을 돌렸어요. 자동 GRANT가 있으면 0줄, 없으면 `ERROR: permission denied for table menus`가 나왔어요. 공식 문서 supabase.com/docs/guides/api/securing-your-api(2026-12-22 확인)는 GRANT가 없으면 42501이 온다고 적었고, 변경 공지 github.com/orgs/supabase/discussions/45329는 새 프로젝트 2026-05-30, 기존 프로젝트 2026-10-30 적용이라고 적었어요. 반대로 교안의 6쪽 화면(2026-12-15 강사 계정)은 그 칸이 켜져 있어요. 지금 새 프로젝트의 기본값이 무엇인지는 계정이 없어 확인하지 못해서 심각으로 올리지 않았어요.
- 고칠 방법: 6쪽 노트와 README 실습에 "Grant API access to new tables automatically" 칸을 끄고 만들지 켜고 만들지 하나로 정해 적어요. 핵심 개념에 "GRANT가 먼저, RLS가 그다음"을 한 줄 더하고, 권한이 없을 때의 42501과 정책이 없을 때의 `[]`를 나란히 보여 줘요. d2, c2, "직접 해 보기"의 전제에 "표 권한이 있는 프로젝트"를 적어요.
- 작업 크기: 중

### 작음 · 113-2 · `training/113-supabase-intro/README.md:3`

- 원문: `손님과 사장님을 구분하고`
- 문제: 첫 문단과 4쪽이 "손님과 사장님 구분 · 3강"을 약속해요. 3강은 로그인만 다루고 관리자 구분은 다루지 않아서, 수강생은 과목이 끝날 때까지 `/admin`이 열린 채인 까닭을 몰라요.
- 근거(원문대조): 113 4쪽(why2.html 11줄) "로그인 / 손님과 사장님 구분 · 3강"과 115 README 31줄 "관리자 권한은 이번 챕터에서 다루지 않아요"를 대조했어요.
- 고칠 방법: 약속을 "누가 주문했는지 구분 · 3강"으로 바꾸고, 관리자 구분은 이 과목에서 하지 않는다고 4쪽에 적어요.
- 작업 크기: 소

### 작음 · 113-3 · `training/113-supabase-intro/README.md:54`

- 원문: `늘 켜져 있어서`
- 문제: 늘 켜져 있다고 적었는데 같은 글 84줄은 무료 프로젝트가 1주일 쉬면 멈춘다고 해요.
- 근거(원문대조): README 54줄과 84줄을 대조했어요. supabase.com/pricing(2026-12-22 확인)도 무료 프로젝트는 1주일 동안 쓰지 않으면 멈춘다고 적었어요.
- 고칠 방법: "내 노트북을 꺼도 켜져 있어요. 무료 플랜은 1주일 쉬면 멈춰요"로 고쳐요.
- 작업 크기: 소

### 작음 · 113-4 · `training/113-supabase-intro/README.md:256`

- 원문: `Name or service not known`
- 문제: 리눅스 메시지예요. 맥에서 같은 실수를 하면 다른 문장이 나와서 검색하거나 견줄 때 헷갈려요. 22쪽도 같아요.
- 근거(실행): 맥(Darwin 25.6)에서 같은 주소 `cd@127.0.0.1`을 찾게 했더니 `nodename nor servname provided, or not known`이 나왔어요. 이 맥에는 psql이 없어서 psql 화면 자체는 돌리지 못했어요.
- 고칠 방법: 맥에서 나오는 문장을 옆에 한 줄 더해요.
- 작업 크기: 소

## 데이터베이스 사용하기

`training/114-supabase-database` · 판정 `보강` · 실행 확인 `일부`

실행 메모: 112 끝 모양 next-cafe에 114 코드를 넣고 PGlite 소켓 서버(5420번)에 pg 8.23.1로 붙였어요. try.mjs 세 개, menus.sql, 타입 검사, 운영 빌드, 메뉴 추가와 삭제, server-only 빌드 오류를 돌렸고 적힌 결과와 같았어요(33쪽 문장만 달라요). 27쪽의 접속 문자열 빠뜨리기를 보려고 `node try.mjs`를 `--env-file` 없이 한 번 돌렸는데, pg 기본값이 localhost:5432라서 사용자의 PostgreSQL에 닿았어요. `database "woogi" does not exist`로 끝나 SQL은 실행되지 않았어요(notes 9). 품절 함정, Pool 개수, NEXT_PUBLIC 유출, 28P01은 강사 로그만 대조했어요. 클라우드 연결과 Vercel 배포는 계정이, 로컬 스택은 Docker가 필요해서 돌리지 않았어요.

공통 문제 표시: R1, R2, R4, R8

### 심각 · 114-1 · `training/114-supabase-database/README.md:401`

- 원문: `Next.js 10강에서 본 Vercel 프로젝트의 Settings, Environment Variables`
- 문제: 실습 7에서 로그인 확인이 없는 `/admin`에 삭제 버튼과 `removeMenu`를 넣고, 실습 8과 31쪽은 그 앱에 공용 데이터베이스 주소를 넣어 다시 배포하는 법을 알려 줘요. 배포하면 주소를 아는 누구나 메뉴를 지우고 넣을 수 있어요. 실습 8은 제목에 "따라 치지 않아도 돼요"라고 적힌 절이지만, 이 위험은 말하지 않아요. `/admin`을 누구나 연다는 말은 앞 강의 113의 4쪽과 뒤 강의 115 README 31줄에 있고, 114에는 없으며 배포와 이어서 말하는 곳도 없어요. 관련 위치는 README 334~369줄, 401줄, 17쪽, 31쪽이에요.
- 근거(실행): 114 끝 모양 코드를 PGlite에 붙여 `next build && next start -p 5421`로 켰어요. 로그인 쿠키가 0개인 브라우저로 `/admin`에서 첫 줄의 삭제를 누르니 목록에서 아메리카노가 사라졌고, `select id,name from menus`도 2, 3, 4, 5번만 돌려줬어요. 114 README에서 "누구나"와 "로그인"을 찾으면 이동 링크 말고는 나오지 않아요.
- 고칠 방법: 실습 8 맨 앞에 "지금 배포하면 누구나 메뉴를 지울 수 있어요. 로그인 확인을 넣기 전에는 배포하지 말거나 삭제 버튼을 빼요"를 적어요. 더 낫게는 배포를 3강 뒤로 옮기고, 3강에서 관리자 이메일을 서버 액션마다 확인하는 몇 줄을 더해요.
- 작업 크기: 중
- 재확인: 심각 그대로. 114 끝 모양을 운영 빌드로 켜고 쿠키 없이 `/admin` 폼을 보내니 1번 메뉴가 표에서 지워지고 1원짜리 메뉴가 들어갔어요. 그대로 배포하면 권한이 열리고 데이터가 지워지는데 114에는 경고가 없고, 116 끝까지 고치지 않아요.

### 큼 · 114-2 · `training/114-supabase-database/README.md:198`

- 원문: `클라우드 프로젝트로 할 때는 실습 7의 Transaction pooler 문자열을 넣어요.`
- 문제: 1강은 클라우드 프로젝트를 만들게 했는데 실습 4는 로컬 스택 명령(`npx supabase status -o env`)으로 시작해요. 로컬 스택을 만드는 법(`supabase init`, Docker)은 과목 어디에도 없어요. 클라우드 수강생이 가리키는 대로 실습 7로 가면 메뉴 지우기가 나와요. 필요한 문자열은 실습 8에 있고, 그 제목에는 "따라 치지 않아도 돼요"가 붙어 있어요. 비밀번호 자리 바꾸기와 퍼센트 인코딩도 거기에만 있어서 `DATABASE_URL`을 채우지 못하고 멈춰요. 29줄도 "실습 7"이라고 적었어요.
- 근거(원문대조): README 29줄, 185~198줄, 334줄(### 7. 메뉴 지우기 더하기), 381줄(### 8. 클라우드 값과 배포 (따라 치지 않아도 돼요))을 대조했어요. 113~116 README와 scope에서 `supabase init`을 찾으면 한 건도 없어요.
- 고칠 방법: 실습 4를 클라우드 기준으로 다시 써요. Connect > Transaction pooler 복사, 비밀번호 바꾸기, `try.mjs`로 확인하는 순서예요. 로컬 스택은 "강사 화면은 로컬이에요"로만 남기거나, Docker와 `supabase init`부터 적은 접힌 절로 옮겨요. 실습 8에는 배포만 남겨요.
- 작업 크기: 중

### 작음 · 114-4 · `training/114-supabase-database/README.md:61`

- 원문: `` publishable 키로 Data API에 물으면 오류 없이 빈 배열 `[]`이 와요. ``
- 문제: 113-1과 같은 원인이에요. 표 권한(GRANT)이 없는 프로젝트에서는 `[]`가 아니라 42501이 와요. 이 강의는 표를 pg로 읽어서 실습은 막히지 않아요. README 323~332줄과 431줄, 19쪽, 33쪽, 문제 d3에도 있어요.
- 근거(공식문서): 113-1의 PGlite 실행과 supabase.com/docs/guides/api/securing-your-api(2026-12-22 확인)를 근거로 했어요.
- 고칠 방법: 431줄 표에 `permission denied for table menus`(42501) 줄을 더하고, 둘 다 "표는 pg로 읽어요"로 끝난다고 적어요.
- 작업 크기: 소

### 작음 · 114-5 · `training/114-supabase-database/README.md:107`

- 원문: `git checkout data/menus.json`
- 문제: 바로 앞 113 실습은 같은 일을 `git restore data/orders.json`으로 했어요. 같은 과목에서 명령이 갈려요.
- 근거(원문대조): 113 README 267줄과 114 README 107줄을 대조했어요.
- 고칠 방법: `git restore data/menus.json`으로 맞춰요.
- 작업 크기: 소

### 작음 · 114-7 · `training/114-supabase-database/README.md:496`

- 원문: `[← 이전: Supabase 1강 · Supabase 소개](../113-supabase-intro)`
- 문제: README가 498줄이라 400줄 규칙을 넘어요.
- 근거(실행): `wc -l`로 세었어요.
- 고칠 방법: 실습 5의 `data/menus.ts` 전체 코드와 핵심 개념에 겹치는 `lib/db.ts` 설명을 한 곳으로 모아요.
- 작업 크기: 소

### 작음 · R11-114 · `training/114-supabase-database/practice.json:220`

- 원문: `"id": "p3rls-1"`
- 문제: 19쪽 실습 칸의 정답이 `apikey: sb_publishable_…`로 줄인 키예요. 자기 키를 넣어 치면 틀렸다고 나와요.
- 근거(원문대조): practice.json의 정답 명령 3,083개를 README의 명령과 기계로 견줬어요(2026-12-22). 이 칸은 정답 명령 안에 줄임표가 들어 있고, ReplayCell.tsx는 글자가 같아야 통과시켜서 진짜 명령을 치면 "수업에서 친 명령과 달라요"가 나와요.
- 고칠 방법: 정답을 실제로 친 명령 전체로 바꾸거나, 칠 수 없는 줄이면 재생 칸에서 빼고 화면만 보여 줘요. practice-check에 명령 속 줄임표를 막는 검사를 더하면 다시 생기지 않아요.
- 작업 크기: 소

### 작음 · 114-6 · `training/114-supabase-database/slides/p3global.html:12`

- 원문: `처음의 2번 뒤로 늘지 않았어요`
- 문제: `globalThis`를 써도 Pool이 두 번 생겨요. 노트는 "처음의 2번 뒤로 늘지 않았어요"라고만 해서, 하나만 만든다는 목표와 화면의 2가 왜 다른지 알 수 없어요.
- 근거(원문대조): 18쪽 화면의 `2 번 새로 만들었어요`와 목표(README 19줄 "연결 묶음을 하나만 만들고")를 대조했어요. README 466줄은 까닭을 확인하지 않았다고 강사용으로만 적었어요.
- 고칠 방법: "dev 서버는 두 곳에서 이 파일을 따로 읽어서 처음에 2번 찍혀요" 같은 까닭을 확인해서 한 줄 적거나, 확인하지 못했다고 수강생에게도 적어요.
- 작업 크기: 소

### 작음 · 114-3 · `training/114-supabase-database/slides/trouble.html:4`

- 원문: `'server-only' cannot be imported from a Client Component`
- 문제: 33쪽 표의 오류 문장이 실제 문장과 달라요. 같은 강의의 24쪽과 README 429줄은 실제 문장을 적어 두었어요. 표에서 오류를 찾는 수강생이 못 찾아요.
- 근거(실행): KioskBoard에서 lib/db를 부르게 하고 `npm run build`를 돌리니 `You're importing a module that depends on "server-only" into a React Client Component module.`이 나왔어요(Next.js 16.5.1).
- 고칠 방법: 33쪽 문장을 README 429줄과 같은 문장으로 바꿔요.
- 작업 크기: 소

## 로그인과 사용자별 데이터

`training/115-supabase-auth` · 판정 `보강` · 실행 확인 `일부`

실행 메모: supabase-js 2.121.0, @supabase/ssr 0.12.7을 설치해 정답 코드의 타입 검사와 운영 빌드를 통과시켰어요. PGlite와 로컬 가짜 Auth 서버(ES256 서명)에 붙여 가입, 로그아웃, a와 b의 내 주문, 로그인 없는 주문, API 직접 부르기, 토큰 새로 고침을 돌렸어요. 진짜 Supabase Auth의 메시지, Confirm email, 메일 발송, 쿠키 위조 비교, Vercel 배포는 계정이나 Docker가 필요해서 돌리지 않고 문서만 대조했어요.

공통 문제 표시: R1, R2, R4, R8

### 심각 · 115-1 · `training/115-supabase-auth/slides/cmp1.html:5`

- 원문: `로그인하지 않으면 주문을 받지 않고`
- 문제: 26쪽은 로그인하지 않으면 주문을 받지 않는다고 하지만 장바구니 화면만 그래요. `/api/orders`는 로그인 없이 주문을 받고, 모든 손님의 주문을 보여 주고, 상태를 바꾸고 지워요. README 221줄은 PATCH와 DELETE route를 고치지 말라고 하고 35쪽은 이대로 Vercel에 배포하게 해요. 수강생은 주문이 지켜진다고 믿지만 주소를 아는 누구나 남의 주문을 읽고 지워요. POST가 열려 있다는 말은 강사용 344줄에만 있어요.
- 근거(실행): 115 끝 모양 코드를 PGlite와 로컬 가짜 Auth 서버에 붙여 운영 빌드로 켰어요. 쿠키 없이 `curl -X POST /api/orders`는 `201 Created`, `GET /api/orders`는 a와 b의 주문을 이름까지 모두, `PATCH /api/orders/1`은 상태가 완료로, `DELETE /api/orders/1~3`은 세 번 다 `204`였고 표가 비었어요.
- 고칠 방법: 26쪽 노트를 "장바구니 화면은 로그인해야 주문을 받아요. `/api/orders`는 아직 열려 있어요"로 고치고, 쿠키 없는 `curl`로 확인하는 장면을 더해요. 막는 코드를 넣는다면 `getClaims` 확인만으로는 모자라요. 가입한 손님도 남의 주문을 읽고 지울 수 있어서 `GET`, `PATCH`, `DELETE`에는 관리자 확인이 필요하고, `POST`는 `sub`를 `addOrder`의 `userId`로 넘겨야 해요. `/admin/orders`가 `GET`과 `PATCH`를 쓰니(`lib/order-api.ts`) 막은 뒤 그 화면도 다시 확인해요. 열어 둘 거면 35쪽에 연습용이니 배포하지 말라고 적어요.
- 작업 크기: 중
- 재확인: 심각 그대로. 115 끝 모양을 운영 빌드로 켜고 쿠키 없이 `POST /api/orders`를 보내니 201이고 `user_id`가 null인 주문이 생겼어요. `GET`은 모든 주문을 돌려주고 `PATCH`는 200, 다른 사람 주문의 `DELETE`는 204였는데, 바로잡는 말은 사이트에서 잘려 나가는 강사용 절 344줄에만 있어요.

### 큼 · 115-2 · `training/115-supabase-auth/README.md:177`

- 원문: `` - `lib/supabase/proxy.ts`: `updateSession(request)`이 요청의 쿠키로 Supabase를 만들고 ``
- 문제: 실습 3~6이 새 파일을 글로만 설명하고 전체 코드를 주지 않아요. `lib/supabase/proxy.ts`는 10쪽이 4~15줄과 31~42줄만 보여 주고 16~30줄(`setAll`의 속)은 건너뛰어요. 로그인 유지가 바로 그 줄에 달렸는데 비워 둬도 오류가 나지 않아 틀린 줄 몰라요. `components/LoginForm.tsx`, `app/my-orders/page.tsx`, `data/orders.ts`의 앞부분(`COLUMNS`, `OrderRow`, `toOrder`)도 글에 없어서 README의 `toOrder(rows[0])`을 그대로 치면 정의가 없어요. 192~198줄과 219줄, 245~248줄도 같아요.
- 근거(실행): 115의 정답 파일을 README, 슬라이드 글자와 줄마다 대조했어요. 어디에도 없는 줄은 proxy.ts 26줄 가운데 7줄, LoginForm.tsx 34줄 가운데 14줄, my-orders/page.tsx 24줄 가운데 17줄이에요. data/orders.ts는 `OrderRow`, `COLUMNS`, `toOrder`의 정의가 없는데 README 121줄, 124줄, 229줄, 232줄이 그 이름을 써요. `setAll` 속을 비우고 60초짜리 토큰으로 `/my-orders`를 부르니 `tsc`와 빌드는 통과했지만 Set-Cookie가 0개였고, 정답 코드는 1개였어요.
- 고칠 방법: 새 파일은 README에 전체 코드를 넣고(길면 접힌 칸), 고치는 파일은 바뀌는 줄만 보여 줘요. `setAll`은 10쪽에 16~30줄을 넣고 "쿠키를 요청과 응답 두 곳에 적어요"를 설명해요. 끝 모양 코드를 내려받는 링크도 있으면 좋아요.
- 작업 크기: 대

### 큼 · 115-3 · `training/115-supabase-auth/README.md:267`

- 원문: `Supabase는 표마다 Data API를 자동으로 열어 줘요.`
- 문제: 113-1과 같은 원인인데, 여기서는 학습 목표(22줄)와 실습 7이 이 결과에 기대요. 표 권한이 자동으로 붙지 않는 프로젝트에서는 `[]`가 아니라 `permission denied for table orders`가 와서 목표대로 확인할 수 없어요. 넣을 때도 `new row violates row-level security policy`가 아니라 같은 권한 오류예요. 8쪽, 24쪽, 64줄 표, 307줄, 문제 d3, experiments.json 4845줄 묶음에도 있어요.
- 근거(공식문서): PGlite에 orders.sql을 만들고 anon, authenticated로 읽었어요. 자동 GRANT가 있으면 0줄과 RLS 오류, 없으면 세 요청 모두 `permission denied for table orders`였어요. supabase.com/docs/guides/api/securing-your-api(2026-12-22 확인)와 discussions/45329가 기본값 변경을 적었어요. 새 클라우드 프로젝트로는 확인하지 못했어요.
- 고칠 방법: 267줄을 "표 권한(GRANT)을 준 표만 Data API로 열려요"로 고치고, 권한이 없을 때와 정책이 없을 때를 두 줄로 나눠 보여 줘요. 목표 22줄도 "둘 중 어느 쪽으로 막혔는지 읽을 수 있어요"로 바꿔요.
- 작업 크기: 중

### 작음 · 115-4 · `training/115-supabase-auth/README.md:156`

- 원문: `Connect 창에서 App Frameworks를 고르면`
- 문제: 1강은 같은 곳을 Framework 탭이라고 불렀어요. 이름이 달라서 어느 탭인지 헷갈려요. 167줄 주석과 7쪽도 같아요.
- 근거(원문대조): 113 README 72줄과 188줄(Framework 탭)을 대조했어요. 지금 클라우드 대시보드의 탭 글자는 계정이 없어 직접 보지 못했어요.
- 고칠 방법: 대시보드 이름을 확인해서 두 강의를 한 이름으로 맞춰요.
- 작업 크기: 소

### 작음 · 115-5 · `training/115-supabase-auth/README.md:342`

- 원문: `토큰이 만료된 뒤 proxy가 새로 고치는 장면은 재현하지 못해서 넣지 않았어요.`
- 문제: `lib/supabase/proxy.ts`가 하는 첫째 일이 토큰을 새로 고치는 것인데, 그 장면이 없어서 말로만 믿어야 해요.
- 근거(실행): 만료를 60초로 줄인 로컬 가짜 Auth 서버로 재현했어요. `/my-orders`를 다시 부르면 서버 기록에 `grant_type=refresh_token`이 찍히고 응답에 Set-Cookie가 1개 실렸어요.
- 고칠 방법: 단계 장면으로 만들어요. 로그인, 만료 직전 요청, proxy의 새 토큰 받기, 응답 쿠키 순서로 넘기고, 로컬 스택이라면 `jwt_expiry`를 줄여 실제 로그를 받아요.
- 작업 크기: 중

## 파일 저장소 (Storage)

`training/116-supabase-storage` · 판정 `보강` · 실행 확인 `일부`

실행 메모: storage.sql을 PGlite에 storage.objects와 auth.uid()를 흉내 내 돌렸고 a와 b의 결과가 교안과 같았어요. 116 정답 코드의 타입 검사와 운영 빌드를 통과시키고, 로컬 가짜 Auth와 Storage 서버에 붙여 사진 올리기, 로그아웃 상태, 영수증, 1MB 한도, bodySizeLimit, 환경 변수 없음, 로컬 주소 거절을 돌렸어요. 진짜 버킷 만들기, 서명 주소의 60초 만료, Invalid key의 서버 응답은 계정이나 Docker가 필요해서 돌리지 않았어요.

공통 문제 표시: R1, R2, R4, R6

### 심각 · 116-3 · `training/116-supabase-storage/README.md:3`

- 원문: `` 실습은 3강에서 이어 쓰는 `~/next-cafe`와 로컬 Supabase(`npx supabase start`)로 해요. ``
- 문제: 3줄이 로컬 Supabase로 하라고 하지만, 로컬 주소는 `127.0.0.1`이라 Next 16이 사진을 최적화하지 않아요. 실습 6까지 그대로 따라 하면 `/menu`의 새 사진이 깨져요. README의 실습과 문제 해결 표에는 이 말이 없어요. 까닭은 18쪽 노트와 강사용 234줄에, 푸는 법은 35쪽 접힌 노트 끝에 한 줄로 있어요. 34쪽 화면은 "수업(클라우드)"라고 해서 3줄과 어긋나요. `npx supabase start` 전에 필요한 `supabase init`도 앞 강의에 없어요.
- 근거(실행): 116 끝 모양 앱을 주소가 127.0.0.1인 로컬 가짜 Storage에 붙였어요. 올리기는 성공했지만 `/menu`의 새 사진은 너비가 0이었고, 서버에 `upstream image … hostname resolved to private IP ["127.0.0.1"]`이 찍혔어요. `remotePatterns` 줄은 넣은 상태였어요.
- 고칠 방법: 3줄과 121줄을 1강에서 만든 클라우드 프로젝트 기준으로 고쳐요. 로컬로 하는 사람을 위해 이 오류를 문제 해결 표에 넣고, 개발할 때만 `dangerouslyAllowLocalIP`를 켜고 배포 전에 지우라고 적어요.
- 작업 크기: 소
- 재확인: 심각 그대로. 3줄대로 로컬 주소를 쓰면 실습 6에서 `remotePatterns`를 넣어도 사진이 400이고 서버에 `hostname resolved to private IP ["127.0.0.1"]`이 찍혔어요. 게다가 `supabase start`에 필요한 `supabase init`이 교안 어디에도 없어서 3줄의 명령부터 막혀요(supabase.com/docs/reference/cli/supabase-start, 2026-12-22 확인, 실행은 안 함).

### 심각 · 116-1 · `training/116-supabase-storage/quiz.json:197`

- 원문: `로그인한 관리자 계정이어야 Storage가 받아 줘요`
- 문제: 문제 r1의 정답과 32쪽이 관리자 계정이어야 사진을 올릴 수 있다고 해요. 정책은 `to authenticated`라서 방금 가입한 손님도 올려요. 이 말을 믿으면 메뉴 사진 버킷이 사장님에게만 열려 있다고 잘못 판단해요. 앱에는 관리자라는 구분도 없어요.
- 근거(실행): PGlite에 storage.sql을 돌리고 b의 아이디로 `insert into storage.objects … 'menu-images'`를 하니 `OK 1`이었어요. 116 끝 모양 앱에서도 b@example.com으로 로그인해 `/admin`에서 사진을 올리니 "바닐라 라떼 메뉴를 추가했어요"가 나왔어요.
- 고칠 방법: 정답과 32쪽을 "로그인한 사람이면 누구나"로 고치고, 손님 b로 올려 보는 장면을 더해요. 사장님만 올리게 하려면 정책에 관리자 확인이 더 필요하다고 한 줄 적어요.
- 작업 크기: 소
- 재확인: 심각 그대로. `db/storage.sql`을 PGlite에서 실행하니 방금 가입한 손님 아이디(`authenticated`)로도 `menu-images`에 한 줄이 들어갔고 `anon`만 막혔어요. 11쪽과 13쪽은 "로그인한 사람"이라고 맞게 말하지만, 문제의 정답과 32쪽 화면이 관리자만 된다고 해서 권한을 잘못 판단하게 해요.

### 큼 · 116-4 · `training/116-supabase-storage/README.md:161`

- 원문: `` `/my-orders`에 영수증 칸(`ReceiptForm`, `Receipts`, `uploadReceipt`)을 넣고 ``
- 문제: 영수증 실습이 "넣고"로 끝나고 코드가 없어요. `ReceiptForm.tsx`는 README에도 슬라이드에도 한 줄도 없고, `Receipts.tsx`의 화면 부분과 `my-orders/page.tsx`에 끼우는 줄도 없어요. 130줄의 실습 2도 `data/menus.ts`의 `addMenu`를 세 인자로 고치라는 말이 빠졌어요. 83줄은 오히려 Next.js 19강부터 쓰던 함수라고 해서, README만 따라 하면 타입 오류가 나거나 사진 주소가 빠져요.
- 근거(실행): 정답 파일을 README, 슬라이드 글자와 줄마다 대조했어요. 어디에도 없는 새 줄은 ReceiptForm.tsx 14줄 전부, Receipts.tsx 17줄 가운데 9줄, page.tsx 5줄 전부예요. 3강의 data/menus.ts를 그대로 두고 타입 검사를 하니 `app/admin/actions.ts(64,67): error TS2554: Expected 2 arguments, but got 3.`이 나왔어요.
- 고칠 방법: 실습 2에 `data/menus.ts`의 바뀌는 줄을, 실습 7에 세 파일의 전체 코드를 넣어요. 83줄은 "3강까지는 두 인자였고 오늘 세 번째를 더해요"로 고쳐요.
- 작업 크기: 중

### 큼 · 116-2 · `training/116-supabase-storage/README.md:203`

- 원문: `` 배포한 곳에 `NEXT_PUBLIC_SUPABASE_URL`이 없어요 ``
- 문제: 203줄은 배포한 곳에 환경 변수가 없으면 `hostname … is not configured` 오류가 난다고 하고, 문제 r2(34쪽 연결)도 같은 장면을 물어요. 실제로는 값이 없으면 빌드가 `Invalid URL`로 멈춰서 배포가 끝나지 않아요. 게다가 이 hostname 문장은 개발 서버에서만 나오고, 배포한 곳에서는 사진만 400으로 깨져요. 수강생이 실제로 볼 `Invalid URL`은 표에 없어요.
- 근거(실행): 116의 `next.config.ts`는 그대로 두고 `.env.local`에서 `NEXT_PUBLIC_SUPABASE_URL`만 뺐어요. `npm run build`와 `next dev`가 모두 `Failed to load next.config.ts`, `TypeError: Invalid URL`, `input: 'undefined/storage/v1/object/public/**'`로 멈췄어요(Next.js 16.5.1). 값에 다른 프로젝트 주소를 넣고 운영 빌드로 켜면 `/menu`는 200이고 사진만 `"url" parameter is not allowed`로 400이었어요. `hostname … is not configured` 문장은 개발 서버에서만 나왔고, `next/dist/shared/lib/image-loader.js`의 검사도 `NODE_ENV !== 'production'` 안에 있어요.
- 고칠 방법: 203줄에서 환경 변수 원인을 빼고 개발 서버에서 나는 오류라고 적어요. `TypeError: Invalid URL` 줄을 새로 만들어 원인을 `NEXT_PUBLIC_SUPABASE_URL` 없음으로 적어요. r2는 Vercel 빌드 로그의 `Invalid URL`과 `input: 'undefined/storage/…'`를 보여 주고 무엇이 빠졌는지 묻는 문제로 바꾸고, 34쪽에는 "값이 없으면 빌드가 멈춰요"를 더해요.
- 작업 크기: 소
- 재확인: 심각에서 큼으로 바꿈. 값이 없으면 빌드와 개발 서버가 `Invalid URL`로 멈춰서 표의 원인과 문제 r2의 장면은 일어나지 않아요. 다만 환경 변수를 넣으라는 할 일은 맞아서 엉뚱한 곳을 고치게 하지는 않고, 실제로 겪는 오류를 설명하지 않는 구멍이라 큼이에요.

### 작음 · 116-6 · `training/116-supabase-storage/README.md:27`

- 원문: `배포한 사이트는 Next.js 10강에서 넣은 Vercel 환경 변수를 그대로 써요.`
- 문제: Next.js 10강에는 Supabase 값이 없었어요. 처음 넣은 곳은 Supabase 2강(`DATABASE_URL`)과 3강(나머지 둘)이에요. 34쪽도 "Next.js 10강에서 Vercel에 넣은 값"이라고 해서, 안 넣은 사람이 이미 넣었다고 여겨요.
- 근거(원문대조): 114 README 401줄, 115 35쪽(rt3.html), 116 34쪽(rt3.html 7줄)을 대조했어요.
- 고칠 방법: "Supabase 2강과 3강에서 Vercel에 넣은 값"으로 고쳐요.
- 작업 크기: 소

### 작음 · 116-5 · `training/116-supabase-storage/README.md:191`

- 원문: `bodySizeLimit: "5mb"`
- 문제: 한도를 5MB로 올리라고 하지만 Vercel 함수는 기본으로 4.5MB까지만 받아요. 내 컴퓨터에서는 되던 4.8MB 사진이 배포한 사이트에서는 막혀요. 31쪽도 같아요.
- 근거(공식문서): vercel.com/docs/functions/limitations(2026-12-22 확인)의 Request body size가 기본 4.5 MB예요. 20 MiB는 공개 베타이고 따로 켜야 해요. 로컬에서는 1.7MB 사진이 기본값에서 500, 5mb 설정에서 200이었어요.
- 고칠 방법: 예시를 "4mb"로 바꾸고 Vercel 한도를 한 줄 적어요. 사진을 줄여 올리는 쪽을 먼저 권해요.
- 작업 크기: 소

### 작음 · 116-9 · `training/116-supabase-storage/practice.json:7`

- 원문: `"id": "why2-1",`
- 문제: 실습 칸이 세 개뿐이고 정책을 직접 바꿔 보는 칸이 없어요. 이 강의에서 새로 배우는 것은 정책 세 개인데 읽기만 해요.
- 근거(실행): 실습 칸 수는 113 8개, 114 19개, 115 12개, 116 3개예요. storage.sql은 PGlite에 `storage.objects`, `storage.foldername`, `auth.uid()`를 흉내 내면 그대로 돌아갔어요. a와 b로 넣고 읽는 결과도 교안과 같았어요.
- 고칠 방법: 그 준비 SQL로 브라우저 실습 칸을 만들어요. b로 a 폴더에 올리기를 예상해 보고, `[1]`을 지우거나 `to authenticated`를 `to anon`으로 바꿔 결과를 봐요.
- 작업 크기: 중

### 작음 · R11-116 · `training/116-supabase-storage/practice.json:45`

- 원문: `"id": "puburl-2"`
- 문제: 15쪽과 26쪽(cmp2-1) 실습 칸의 정답이 `curl … 1797311946943.jpg`, `curl "…/rest/v1/menus"`처럼 줄인 명령이에요. 실제로 칠 수 있는 명령이 아니라서 명령 보기를 눌러 그대로 옮기는 것 말고는 통과할 수 없어요.
- 근거(원문대조): practice.json의 정답 명령 3,083개를 README의 명령과 기계로 견줬어요(2026-12-22). 이 칸은 정답 명령 안에 줄임표가 들어 있고, ReplayCell.tsx는 글자가 같아야 통과시켜서 진짜 명령을 치면 "수업에서 친 명령과 달라요"가 나와요.
- 고칠 방법: 정답을 실제로 친 명령 전체로 바꾸거나, 칠 수 없는 줄이면 재생 칸에서 빼고 화면만 보여 줘요. practice-check에 명령 속 줄임표를 막는 검사를 더하면 다시 생기지 않아요.
- 작업 크기: 소

### 작음 · 116-8 · `training/116-supabase-storage/slides/form.html:12`

- 원문: `accept="image/*"는 고르는 창에서 사진 파일만 보여 주는 설정이에요.`
- 문제: `accept`가 서버의 검사가 아니라는 말이 없어요. 로그인한 사람은 공개 버킷에 아무 파일이나 올려요. 6쪽 화면에 버킷의 크기 제한 칸이 보이는데도 쓰지 않아요.
- 근거(실행): 116 앱에서 b로 로그인해 script가 든 svg 파일을 사진 칸에 넣었더니 "svg 올리기 메뉴를 추가했어요"가 나왔고 storage.objects에 `.svg` 줄이 생겼어요. supabase.com/docs/guides/storage/uploads/file-limits(2026-12-22 확인)는 버킷마다 파일 종류와 크기를 정할 수 있다고 적었어요.
- 고칠 방법: 버킷을 만들 때 허용 파일 종류(image/jpeg, image/png, image/webp)와 크기를 정하는 단계를 더하고, 막히는 장면을 실습으로 넣어요.
- 작업 크기: 소

### 작음 · 116-7 · `training/116-supabase-storage/slides/menu.html:8`

- 원문: `사진을 받아요`
- 문제: 18쪽은 브라우저가 Storage에서 사진을 받는다고 해요. 실제로는 Next 서버가 Storage에서 받아 줄인 뒤 `/_next/image`로 줘요. 이 순서를 알아야 `remotePatterns`와 사설 주소 거절이 왜 서버 설정인지 이해돼요.
- 근거(실행): 116 앱의 서버 로그에 `upstream image http://127.0.0.1:5422/storage/…`가 찍혔어요. Storage에 물은 쪽이 브라우저가 아니라 Next 서버였어요.
- 고칠 방법: "Next 서버가 Storage 주소에서 사진을 받아 크기를 줄여 줘요"로 고쳐요.
- 작업 크기: 소
