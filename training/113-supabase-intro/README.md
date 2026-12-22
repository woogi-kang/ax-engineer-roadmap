# Supabase 1강 · Supabase 소개

> Next.js 19강까지 만든 `~/next-cafe`는 메뉴와 주문을 `data/` 폴더의 JSON 파일에 적어요. 손님 휴대폰, 주방 태블릿, 사장님 노트북이 같은 주문을 보고, 손님과 사장님을 구분하고, 메뉴 사진을 올리려면 모두가 닿는 저장소와 로그인, 파일 저장소가 있어야 해요. 이 챕터에서는 그 서버 쪽을 프로젝트 하나로 빌려주는 Supabase가 무엇인지 알아보고, supabase.com에 `next-cafe` 프로젝트를 만들어 대시보드와 Connect 창을 둘러봐요. 코드는 바꾸지 않고 npm 패키지도 설치하지 않아요. 2강부터 이 프로젝트에 next-cafe를 하나씩 이어요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/113-supabase-intro/supabase-intro-slides.html) · [PDF 받기](https://axroadmap.com/decks/113-supabase-intro/supabase-intro-slides.pdf) | [Next.js 19강 · 미니 프로젝트: 카페 주문 앱](../112-next-cafe-order) | [Supabase 2강 · 데이터베이스 사용하기](../114-supabase-database) |

<!-- /curriculum:top -->

## 학습 목표

- Next.js 19강의 카페 앱에 무엇이 더 필요한지(여러 사람이 같이 보는 메뉴와 주문 저장, 로그인, 사진 저장) 말할 수 있어요.
- Supabase 프로젝트 하나에 Postgres, Data API, Auth, Storage가 같이 있다는 것을 알아요.
- supabase.com에서 `next-cafe` 프로젝트를 만들고 데이터베이스 비밀번호를 따로 적어 둘 수 있어요.
- 대시보드의 Table Editor, SQL Editor, Authentication, Storage가 무엇을 보여 주는지 알아요.
- Connect 창의 Direct, Session pooler, Transaction pooler 문자열과 publishable 키가 무엇이고 어느 강의에서 쓰는지 말할 수 있어요.
- publishable 키와 secret 키를 구분하고, secret 키는 서버 전용이라 이 과정에서 쓰지 않는다는 것을 알아요.
- 무료 플랜의 한도와 1주일 쉬면 일시 중지된다는 것을 알고, 멈춘 프로젝트를 다시 켤 수 있어요.

## 시작하기 전에

- Next.js 19강 끝 모양의 `~/next-cafe`를 그대로 써요. `npm run dev`로 메뉴, 장바구니, 주문 현황, 관리 화면이 열리고, Next.js 9강에서 만든 `.env.local`과 `.env.example`이 있는 상태예요. VS Code에서 `next-cafe` 폴더를 열어 둬요.
- GitHub 계정이 있어야 해요. Supabase 가입은 GitHub 계정으로 해요.
- Docker와 데이터베이스 6강의 Postgres, SQL 1강~9강의 SQL과 psql, Next.js 9강의 `.env.local`과 `NEXT_PUBLIC_`을 배운 것으로 써요.
- npm 패키지는 설치하지 않아요. `pg`는 2강에서, `@supabase/supabase-js`는 3강에서 설치해요.
- 다루지 않아요: 표 만들기와 RLS(2강), 가입과 로그인(3강), 사진 올리기(4강), Edge Functions, Realtime 같은 나머지 기능, 유료 플랜, 직접 띄우는 Supabase.

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 들어가기 | 1~2 | 표지, 순서 |
| 1 · 왜 필요한가 | 3~5 | 주문이 `data/orders.json`에 쌓이는 모습, 누구나 여는 관리 화면과 고정된 `/images/new.jpg`, Supabase 프로젝트 하나에 넷이 같이 있는 큰 그림 |
| 2 · 가장 작은 예제 | 6~8 | 프로젝트 만들기, 왼쪽 막대와 Connect 단추, SQL Editor에서 첫 SQL |
| 3 · 하나씩 보기 | 9~16 | Table Editor, Authentication, Storage, Data API(`PGRST205`), Connect 창의 탭, 연결 문자열의 다섯 칸, API Keys, 어느 값을 언제 쓰는지 |
| 4 · 비교 | 17~20 | JSON 파일과 Supabase 표, 연결 문자열 세 가지, 같은 표에 두 키로 물어보기, Free와 Pro |
| 5 · 오류와 함정 | 21~23 | 1주일 쉬어 멈춘 프로젝트, 비밀번호 자리와 특수문자, IPv6로만 붙는 Direct |
| 6 · 실제 상황 | 24~26 | 1강~4강 순서, 사이드 프로젝트에 맞는 까닭, 2강 전에 챙길 것 |
| 마무리 | 27~29 | 막힐 때, 정리, 한 장 요약 |

## 핵심 개념

```
브라우저 ──▶ Next 서버 (next-cafe) ──▶ Supabase 프로젝트
                                        ├─ Postgres      pg, DATABASE_URL       2강
                                        ├─ Auth          supabase-js            3강
                                        ├─ Storage       supabase-js            4강
                                        └─ Data API      표마다 주소, 이 과정은 닫아 두고 안 써요
```

- Supabase 프로젝트 하나에 Postgres 데이터베이스, 표마다 주소가 생기는 Data API, 가입과 로그인을 맡는 Auth, 파일을 두는 Storage가 같이 켜져요. 내 노트북을 꺼도 켜져 있어요. 무료 플랜은 1주일 쉬면 멈춰요.
- next-cafe는 셋을 써요. 표는 Next 서버가 `pg`로 Postgres에 바로 붙어 읽고 써요(2강). 로그인(3강)과 사진(4강)은 `supabase-js`가 프로젝트 주소와 publishable 키로 다뤄요.
- Data API로 표를 읽으려면 두 가지를 차례로 지나야 해요. 먼저 그 역할에 표 권한(`GRANT`)이 있어야 하고, 그다음 RLS 정책이 보여 줄 줄을 골라요. 권한이 없으면 `42501` `permission denied for table menus` 오류가 오고, 권한은 있는데 정책이 없으면 빈 목록 `[]`이 와요.
- 이 과정은 새 표에 권한이 저절로 붙지 않게 프로젝트를 만들고(실습 2), 표마다 RLS를 켜고 정책을 두지 않아요. 브라우저는 표를 바로 읽지 못하고, 누가 무엇을 읽을지는 서버 코드가 가려요.
- publishable 키(`sb_publishable_…`)는 브라우저에 보여도 되는 키예요. secret 키(`sb_secret_…`)는 모든 규칙을 건너뛰는 서버 전용 키라서 이 과정에서는 쓰지 않아요. 예전 프로젝트의 anon 키와 service_role 키가 각각 이 둘의 예전 이름이에요.

Connect 창의 연결 문자열(Supabase 문서, 2026-12-23에 읽은 값)

| 이름 | 모양 | 포트 | 인터넷 주소 | 쓰는 곳 |
| --- | --- | --- | --- | --- |
| Direct | `postgres@db.[PROJECT-REF].supabase.co` | 5432 | 무료 플랜은 IPv6만 | IPv6가 되는 오래 켜 둔 서버 |
| Session pooler | `postgres.[PROJECT-REF]@aws-[INDEX]-[REGION].pooler.supabase.com` | 5432 | IPv4 | IPv6가 안 되는 오래 켜 둔 서버 |
| Transaction pooler | `postgres.[PROJECT-REF]@aws-[INDEX]-[REGION].pooler.supabase.com` | 6543 | IPv4 | Vercel 같은 서버리스, 이 과정의 `DATABASE_URL`(2강) |

어느 값을 언제 쓰나요

| 이름 | 어디서 복사해요 | 언제 | 어디에 둬요 |
| --- | --- | --- | --- |
| `DATABASE_URL` | Connect > Transaction pooler | 2강 | 서버만, `NEXT_PUBLIC_` 없이 |
| `NEXT_PUBLIC_SUPABASE_URL` | Connect > Framework (Next.js, App Router) | 3강 | 브라우저에도 가요 |
| `NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY` | Connect > Framework (Next.js, App Router) | 3강 | 브라우저에도 가요 |
| secret 키 | Settings > API Keys | 안 써요 | 어디에도 넣지 않아요 |

값을 넣는 일은 Next.js 9강에서 배운 대로 2강과 3강에서 `.env.local`과 `.env.example`에 해요. 오늘은 넣지 않아요.

무료 플랜(supabase.com/pricing, 2026-12-23 확인)

| 항목 | Free | Pro |
| --- | --- | --- |
| 가격 | $0 | 월 $25부터 |
| 프로젝트 | 켜 둔 것 2개까지 | 첫 프로젝트 포함, 더 만들면 월 $10부터 |
| 일시 중지 | 1주일 동안 안 쓰면 멈춰요 | 멈추지 않아요 |
| 월간 사용자 (MAU) | 50,000명 | 100,000명 |
| 데이터베이스 | 500MB | 디스크 8GB |
| 파일 저장 | 1GB, 파일 하나 50MB | 100GB |
| 내보내는 데이터 | 5GB | 250GB |
| 백업 | 없어요 | 매일, 7일 보관 |

Free에는 Edge Functions 호출 500,000회, Realtime 동시 접속 200개, 로그 1일 보관도 들어 있어요. 요금과 한도는 바뀔 수 있으니 수업 전에 supabase.com/pricing을 한 번 더 확인해요.

## 실습

### 1. Next.js 19강 앱에 무엇이 빠졌는지 보기

`npm run dev`로 next-cafe를 켜고 메뉴에서 아메리카노 두 잔을 담아 주문해요. 주문 현황에 1번 주문이 뜨면 터미널을 하나 더 열어요.

```bash
git status
```

```
On branch main
Changes not staged for commit:
  (use "git add <file>..." to update what will be committed)
  (use "git restore <file>..." to discard changes in working directory)
	modified:   data/orders.json

no changes added to commit (use "git add" and/or "git commit -a")
```

주문이 내 노트북의 `data/orders.json` 파일 하나에 적혔어요. 손님 휴대폰이나 주방 태블릿은 이 파일을 볼 수 없어요.

```bash
cat data/orders.json
```

```
[
  {
    "id": 1,
    "customer": "하늘",
    "items": [
      {
        "menuId": 1,
        "name": "아메리카노",
        "price": 4500,
        "qty": 2
      }
    ],
    "total": 9000,
    "status": "준비 중",
    "createdAt": "2026-12-15T05:28:32.655Z"
  }
]
```

위쪽 메뉴의 관리를 누르면 로그인 없이 누구나 `/admin`을 열어요. 메뉴를 더하는 코드도 찾아봐요.

```bash
grep -n "new.jpg" data/menus.ts
```

```
31:  const menu = { id, name, price, soldOut: false, image: "/images/new.jpg" };
```

새 메뉴의 사진은 늘 `/images/new.jpg`예요. 사진을 올릴 곳이 없어서예요. 그래서 더 필요한 것은 같이 보는 저장소(2강, 3강), 로그인(3강), 사진 저장(4강) 세 가지예요. 확인한 뒤에는 `git restore data/orders.json`으로 주문 파일을 되돌려요.

### 2. 프로젝트 만들기 (브라우저)

1. supabase.com에서 Start your project를 누르고 GitHub 계정으로 가입해요.
2. New project를 누르고 이름은 `next-cafe`로 적어요.
3. 지역(Region)은 손님과 가까운 서울 근처를 골라요.
4. Database password는 Generate로 만들고 따로 적어 둬요. 2강의 `DATABASE_URL`에 들어가요.
5. Data access 칸에서 **Grant API access to new tables automatically**의 체크를 풀어요. 켜 두면 새 표를 만들 때마다 Data API로 읽고 쓸 권한이 저절로 붙어요. 이 과정은 표를 서버에서 `pg`로만 읽어서 필요 없고, 화면에도 끄기를 권한다고 적혀 있어요. Enable Data API는 그대로 둬요.
6. Create new project를 누르고 프로젝트 화면이 열릴 때까지 기다려요.

무료로 켜 둘 수 있는 프로젝트는 2개까지예요. 멈춰 둔 프로젝트는 세지 않아요. 이 칸을 켜 둔 채 만든 프로젝트를 이미 쓰고 있어도 괜찮아요. 2강에서 표마다 RLS를 켜서 막아요.

### 3. 대시보드 둘러보기

왼쪽 막대는 위에서부터 Home, Table Editor, SQL Editor, Database, Authentication, Storage 순서예요.

- Table Editor: 표를 엑셀처럼 보고 칸을 눌러 고쳐요. 지금은 `No tables or views`예요. 이 과정은 표를 SQL Editor에서 만들어요(2강).
- SQL Editor: SQL을 적고 Run을 눌러요. 위쪽의 Role이 `postgres`예요. 모든 표를 다루는 관리자 역할이고, 2강의 `pg`도 이 역할로 붙어요.
- Authentication: 가입한 사람이 Users에 한 줄씩 쌓여요. 3강에서 `a@example.com` 같은 예시 주소로 가입해 봐요.
- Storage: 파일을 버킷에 담아요. 4강에서 공개 버킷 `menu-images`와 비공개 버킷 `receipts`를 만들어요.

SQL Editor에 한 줄을 적고 Run을 눌러요.

```sql
select current_user, version();
```

```
 current_user |                                    version
--------------+-------------------------------------------------------------------------------
 postgres     | PostgreSQL 17.12 on x86_64-pc-linux-gnu, compiled by gcc (GCC) 15.2.0, 64-bit
```

위는 같은 SQL을 psql로 돌린 출력이고, SQL Editor의 결과 칸에도 같은 한 줄이 표로 나와요. 클라우드 프로젝트는 버전 숫자가 다를 수 있어요.

### 4. Connect 창 읽기

화면 맨 위의 Connect를 누르면 오른쪽에 창이 열리고, 위쪽 탭이 붙이는 방법을 나눠요.

- Framework 탭: Next.js와 App Router를 고르면 두 줄이 나와요. 3강에서 써요.

  ```
  NEXT_PUBLIC_SUPABASE_URL=https://[PROJECT-REF].supabase.co
  NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY=sb_publishable_…
  ```

- Direct 탭: Postgres에 붙는 연결 문자열이에요. 클라우드 프로젝트에서는 Direct, Session pooler, Transaction pooler 가운데 하나를 골라요. 2강에서는 Transaction pooler를 골라 `DATABASE_URL`에 넣어요.

  ```
  postgresql://postgres.[PROJECT-REF]:[YOUR-DATABASE-PASSWORD]@aws-[INDEX]-[REGION].pooler.supabase.com:6543/postgres
  ```

  `postgresql://` 뒤에 사용자 이름, 비밀번호, 서버 주소, 포트, 데이터베이스 이름 다섯 칸이 있어요. SQL 9강의 psycopg DSN과 같은 다섯 칸이에요. 대괄호 자리는 Connect 창에서 그대로 복사하고, 비밀번호 자리만 적어 둔 비밀번호로 바꿔요. 대괄호도 지워요.
- Server, ORM, MCP 탭은 이 과정에서 쓰지 않아요.
- 왼쪽 아래 설정의 API Keys에는 publishable 키와 secret 키가 있어요. secret 키는 복사하지 않아요.

### 5. (따라 치지 않아도 돼요) Data API에 물어보기

`URL`에 프로젝트 주소를, `KEY`에 publishable 키를 넣고 물어봐요.

```bash
URL=https://[PROJECT-REF].supabase.co
KEY=sb_publishable_…
curl -s "$URL/rest/v1/menus" -H "apikey: $KEY"
```

```
{"code":"PGRST205","details":null,"hint":null,"message":"Could not find the table 'public.menus' in the schema cache"}
```

아직 `menus` 표가 없어서 `PGRST205`가 와요. 주소와 키는 통했다는 뜻이에요. Auth도 같은 프로젝트 주소에서 대답해요.

```bash
curl -s "$URL/auth/v1/health" -H "apikey: $KEY"
```

```
{"version":"v2.199.0","name":"GoTrue","description":"GoTrue is a user registration and authentication API"}
```

2강에서 `menus` 표를 만들면 같은 주소의 대답이 달라져요. 실습 2에서 체크를 푼 프로젝트에는 표 권한이 없어서 `42501`과 `permission denied for table menus`가 든 JSON이 와요. 체크를 켜 둔 프로젝트는 권한이 저절로 붙어서 이 오류가 나지 않아요. 대신 RLS를 켜고 정책을 두지 않았으니 빈 목록이 와요.

```bash
curl -s "$URL/rest/v1/menus?select=id,name,price" -H "apikey: $KEY"
```

```
[]
```

오류와 빈 목록 모두 정상이에요. 이 과정은 브라우저가 표를 바로 읽지 못하게 막아 두고, 표는 서버가 `pg`로 읽어요.

### 6. (따라 치지 않아도 돼요) 연결 문자열에서 자주 하는 실수

비밀번호 자리의 `[YOUR-DATABASE-PASSWORD]`를 그대로 두면 그 글자를 비밀번호로 보내요.

```
psql: error: connection to server at "127.0.0.1", port 55322 failed: FATAL:  password authentication failed for user "postgres"
```

비밀번호에 `@`가 있으면(예: `ab@cd`) 첫 `@` 뒤를 서버 주소로 읽어요.

```bash
psql "postgresql://postgres:ab@cd@127.0.0.1:55322/postgres" -c "select 1"
```

```
psql: error: could not translate host name "cd@127.0.0.1" to address: Name or service not known
```

리눅스에서 받은 문장이에요. 맥에서는 뒷부분이 `nodename nor servname provided, or not known`으로 나와요.

`@`를 `%40`으로 바꾸면 주소를 제대로 읽어요. 예시 비밀번호라 이번에는 `password authentication failed`가 나오지만, 서버는 찾았다는 뜻이에요. `#`은 `%23`, `/`는 `%2F`로 바꿔요. Generate로 만든 비밀번호는 특수문자가 없어서 이 문제를 피하기 쉬워요.

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `git status` | 주문이 `data/orders.json`을 바꿨는지 봐요 |
| `grep -n "new.jpg" data/menus.ts` | 새 메뉴 사진이 한 주소로 박혀 있는지 봐요 |
| `git restore data/orders.json` | 연습으로 넣은 주문을 되돌려요 |
| `select current_user, version();` | SQL Editor에서 역할과 Postgres 버전을 봐요 |
| `curl -s "$URL/rest/v1/menus" -H "apikey: $KEY"` | Data API에 표를 물어봐요 (따라 치지 않아도 돼요) |
| `curl -s "$URL/auth/v1/health" -H "apikey: $KEY"` | Auth가 대답하는지 봐요 (따라 치지 않아도 돼요) |

## 문제 해결

| 메시지 | 원인 | 해결 |
| --- | --- | --- |
| 새 프로젝트가 안 만들어져요 | 켜 둔 무료 프로젝트가 이미 2개예요 | 안 쓰는 프로젝트를 Settings의 General에서 Pause project로 멈춰요. 지우면 표와 데이터도 사라져요 |
| 프로젝트가 멈춰 있어요 | 무료 프로젝트를 1주일 동안 안 썼어요 | 멈춘 화면에서 Resume project를 눌러요 |
| `PGRST205` `Could not find the table` | 아직 그 표가 없어요 | 2강에서 표를 만들어요 |
| `42501` `permission denied for table menus` | publishable 키의 역할에 표 권한(`GRANT`)이 없어요 | 정상이에요. 표는 서버가 `pg`로 읽어요 |
| publishable 키로 물었더니 `[]` | 표 권한은 있고 RLS 정책이 없어요 | 정상이에요. 표는 서버가 `pg`로 읽어요 |
| `password authentication failed` | 비밀번호 자리를 안 바꿨거나 틀렸어요 | 적어 둔 비밀번호를 넣어요. 잊었다면 데이터베이스 설정에서 새로 만들어요 |
| `could not translate host name` | 비밀번호의 특수문자를 그대로 넣었어요 | `@`는 `%40`처럼 바꿔요 |
| Direct 문자열로 붙지 않아요 | 무료 플랜의 Direct는 IPv6만 돼요 | Transaction pooler 문자열을 써요 |

## 강사용

<details>
<summary>파일 구조와 다시 만드는 법</summary>

```
slides/
  deck.json        슬라이드 순서와 파트 구분
  *.html           한 장에 한 파일 (1920×1080, 발표자 노트는 <aside>)
tools/
  terminal.py      Next.js 19강 끝 모양의 next-cafe와 로컬 Supabase에서 명령을 실제로 실행해 tools/out/term.json에 저장해요
  demo.js          next-cafe 화면(app)과 로컬 Supabase Studio 화면(studio)을 Chromium으로 찍어 tools/out/shots/에 저장해요
  base.py          편집기, 터미널, 탐색기 그림
  gen.py           장 생성 (도우미를 정의하고 slides.py를 실행)
  slides.py        29장의 내용
  out/shots/       화면 캡처 (app-*, studio-*)
supabase-intro-slides.html   배포용 HTML
supabase-intro-slides.pdf    슬라이드 PDF (커밋하지 않아요)
```

- 코드는 바꾸지 않아요. 1강의 끝은 next-cafe 태그 `s112`와 같아요.
- 터미널 줄은 `terminal.py`가 Next.js 19강 끝 모양의 next-cafe(태그 `s112`)에서 Node.js v26.14.0, Next.js 16.5.1, git 2.43.0으로 실행한 출력이에요. 실행하면 작업 폴더를 `s112`로 되돌리고 브랜치를 `main`으로 맞춘 뒤 시작해요.
- `npm run dev`는 다른 작업과 겹치지 않게 3113번 포트에서 켰어요. 수업 화면은 3000번 포트예요. 슬라이드 출력에는 포트가 나오지 않아요.
- Supabase에 보낸 요청(`curl`)과 Studio 화면은 수강생의 클라우드 프로젝트 대신 로컬 Supabase(CLI 3.6.0, Postgres 17.12, 스택 폴더 `/home/claude/sb113`, API 55321, DB 55322, Studio 55323)로 받았어요. Studio 화면의 프로젝트 이름 자리에는 `Supabase Studio (CLI)`가 보여요. 로컬 Connect 창의 탭은 Framework, Server, Direct, ORM, MCP이고 pooler를 고르는 칸이 없어요.
- 슬라이드 19(같은 표에 두 키로 물어보기)는 2강의 `db/menus.sql`(태그 `s114`)을 psql로 넣고 두 키로 물어본 뒤 `supabase db reset`으로 지웠어요. 로컬 Kong은 키를 검사하지 않아서 틀린 키 장면은 넣지 않았어요.
- 슬라이드 22의 psql 오류는 로컬 데이터베이스(55322번 포트)에 붙여 재현했어요. 클라우드에서는 주소와 포트가 pooler 값으로 바뀌어요.
- Studio의 SQL Editor는 `demo.js`를 다시 돌릴 때마다 왼쪽의 저장된 쿼리 목록이 한 줄씩 늘어요. 캡처에 목록이 길게 보이면 Studio에서 지우고 다시 찍어요.
- 키와 데이터베이스 비밀번호는 로컬 기본값이라도 `term.json`과 화면에 넣지 않아요. `terminal.py`와 `demo.js`가 `sb_publishable_`, `sb_secret_` 앞부분만 남기고 가려요.
- 연결 문자열 표의 주소, 포트, IPv4와 IPv6, 사용자 이름 모양은 Supabase 문서(Connect to your database, 2026-12-23)를 옮겼어요. Transaction pooler는 prepared statement를 지원하지 않아요. `pg`는 쿼리에 이름을 붙이지 않으면 prepared statement를 만들지 않는다고 설명했지만, 클라우드 Transaction pooler에서 next-cafe를 직접 실행해 확인하지는 않았어요.
- 요금과 한도는 supabase.com/pricing을 2026-12-23에 다시 확인했어요. 멈춘 프로젝트를 2개에 세지 않는다는 내용은 Supabase 문서(Billing FAQ, 2026-12-23 확인)에 있어요.
- 6쪽과 18쪽의 클라우드 화면은 강사 계정에서 2026-12-15에 찍었어요. 조직 이름과 프로젝트 ID는 모자이크로 가렸어요. 18쪽은 Connect 창의 Connection Method 칸만 잘라 썼어요.
- 21쪽의 클라우드 화면 두 장도 강사 계정에서 2026-12-16에 찍었어요. 위는 일시 중지된 프로젝트 화면(`cloud-paused.png`, 안내 칸만 잘라 씀), 아래는 Settings > General의 Project availability(`cloud-pause-settings.png`)예요. 조직 이름, 프로젝트 이름, 멤버 이메일은 모자이크로 가렸어요. 1주일 쉬어 저절로 멈춘 프로젝트도 같은 화면인지는 확인하지 못했어요.
- 이제 회색 점선 칸은 없어요. 다른 캡처를 바꿀 때는 `tools/out/shots/`에 같은 이름으로 넣고 `gen.py`를 다시 실행해요.
- 새 표에 권한을 저절로 주는 칸은 이름이 두 가지예요. New project 화면(2026-12-15)에는 Grant API access to new tables automatically, Supabase 문서와 공지에는 Automatically expose new tables로 적혀 있어요. 공지(github.com/orgs/supabase/discussions/45329, 2026-12-22 확인)는 새 프로젝트는 2026-05-30부터, 모든 프로젝트는 2026-10-30부터 새 표에 권한을 저절로 주지 않는다고 해요. 그런데 2026-12-15 강사 화면에서는 칸이 켜져 있었어요. 수업 전에 지금 기본값을 확인해요.
- 5번 실습과 슬라이드 12, 19의 `[]`와 4줄은 새 표에 권한을 저절로 주는 로컬 Supabase에서 받은 출력이에요. 권한이 없을 때의 `42501`은 Supabase 문서(Securing your API, 2026-12-22 확인)의 응답과 PGlite로 `set role anon`을 해서 확인했고, 클라우드 프로젝트에서는 돌려 보지 않았어요.
- 클라우드 화면의 이름은 New project의 Region, Connect 창의 Direct connection, Transaction pooler, Session pooler, 멈춘 프로젝트의 Resume project, Settings의 Pause project로 확인했어요.

다시 만들기(이 챕터 폴더에서):

```bash
export PATH=/tmp/n26/node_modules/node/bin:$PATH NEXT_TELEMETRY_DISABLED=1 SUPABASE_TELEMETRY_DISABLED=1 DO_NOT_TRACK=1
export NODE_PATH=/home/claude/ax-engineer-roadmap/training/site/node_modules PLAYWRIGHT_BROWSERS_PATH=/opt/pw-browsers
python3 tools/terminal.py                     # 출력과 화면 캡처 (demo.js app, demo.js studio를 같이 실행해요)
python3 tools/gen.py slides                   # slides/*.html과 deck.json
node ../tools/build_player.js slides supabase-intro-slides.html
node ../tools/export.js slides supabase-intro-slides.pdf
node ../tools/check.js slides /home/claude/review/113/raw
node ../tools/boxcheck.js slides
node ../tools/playshots.js supabase-intro-slides.html /home/claude/review/113/played
```

`terminal.py`를 돌리기 전에 로컬 Supabase 스택(`/home/claude/sb113`)과 Next.js 19강의 공지 서버(127.0.0.1:8000)가 켜져 있어야 해요.

</details>

---

<!-- curriculum:nav -->

[← 이전: Next.js 19강 · 미니 프로젝트: 카페 주문 앱](../112-next-cafe-order) · [커리큘럼](../README.md) · [다음: Supabase 2강 · 데이터베이스 사용하기 →](../114-supabase-database)

<!-- /curriculum:nav -->
