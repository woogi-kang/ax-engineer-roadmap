# 113 · Supabase 1: 왜 Supabase인가

> 99까지 만든 `~/next-cafe`는 파이썬 서버의 `menus.json`을 받아 메뉴를 보여 줘요. 손님이 가입하고 로그인하고, 주문을 저장하고, 사장님이 메뉴 사진을 올리려면 데이터베이스, 로그인, 파일 서버를 늘 켜 두어야 해요. 이 챕터에서는 그 서버 쪽을 한 프로젝트로 빌려주는 Supabase가 무엇인지, 어떤 기능이 있고 무료로 어디까지 쓰는지 알아봐요. 실습은 supabase.com에서 `next-cafe` 프로젝트를 만들고, 프로젝트 주소와 publishable 키를 `.env.local`에 넣은 뒤 `git status`와 `npm run dev`로 확인하는 데까지 해요. 코드는 바꾸지 않아요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/113-supabase-intro/supabase-intro-slides.html) · [PDF 받기](https://axroadmap.com/decks/113-supabase-intro/supabase-intro-slides.pdf) | [99 · Next.js 6: 서버에서 데이터 받기](../99-next-fetch) | [114 · Supabase 2: Database](../114-supabase-database) |

<!-- /curriculum:top -->

## 학습 목표

- 카페 앱에 로그인, 주문 저장, 사진 올리기를 붙일 때 서버 쪽에 무엇이 필요한지 말할 수 있어요.
- Supabase 프로젝트 하나에 Postgres 데이터베이스, 자동 API, Authentication, Storage가 같이 있다는 것을 알아요.
- supabase.com에서 프로젝트를 만들고 Connect 창의 두 값을 `.env.local`에 넣을 수 있어요.
- `git status`와 `git check-ignore -v`로 `.env.local`이 커밋되지 않는지 확인할 수 있어요.
- `npm run dev`의 `- Environments: .env.local` 줄로 Next.js가 값을 읽었는지 확인할 수 있어요.
- publishable 키와 secret 키를 어디에 두는지 구분할 수 있어요.
- 무료 플랜의 한도(프로젝트 2개, 1주일 쉬면 일시 중지, DB 500MB, 파일 1GB)를 말할 수 있어요.
- Product 메뉴의 기능 가운데 이 과정에서 쓰는 셋과 소개만 하는 기능을 나눌 수 있어요.

## 시작하기 전에

- 99의 `~/next-cafe`를 그대로 써요. VS Code에서 `next-cafe` 폴더를 열어 둬요.
- GitHub 계정이 있어야 해요. Supabase 가입은 GitHub 계정으로 해요.
- 34의 Postgres, 36~44의 SQL, 92의 파이썬 서버와 `fetch`, 95의 create-next-app이 만든 `.gitignore`를 배운 것으로 써요.
- npm 패키지는 설치하지 않아요. `@supabase/supabase-js`와 연결 파일은 114에서 만들어요.
- 다루지 않아요: 표 만들기와 RLS(114), 가입과 로그인 화면(115), 사진 올리기(116), Edge Functions, Realtime, Vector, Cron의 실제 사용, 유료 플랜, 직접 띄우는 Supabase.

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 들어가기 | 1~2 | 표지, 순서 |
| 1 · 왜 필요한가 | 3~4 | 로그인, 주문 저장, 사진 올리기에 필요한 서버들, Supabase 프로젝트 하나가 그 자리를 맡는 큰 그림 |
| 2 · 가장 작은 예제 | 5~8 | 프로젝트 만들기, Connect 창의 두 값을 `.env.local`에, `git status`와 `git check-ignore -v`, `npm run dev`의 Environments 줄 |
| 3 · 하나씩 보기 | 9~14 | Product 메뉴, Database, 자동 API(`PGRST205`), Authentication, Storage, 나머지 여섯 기능 |
| 4 · 비교 | 15~17 | 직접 만들기와 Supabase, publishable 키와 secret 키, Free와 Pro |
| 5 · 오류와 함정 | 18~20 | 점이 빠진 `env.local`, `.gitignore`에서 지운 `.env*`, 1주일 쉬어 멈춘 프로젝트 |
| 6 · 실제 상황 | 21~23 | 사이드 프로젝트에 맞는 까닭, 113~116 순서, `.env.example`과 `!.env.example` |
| 마무리 | 24~26 | 막힐 때, 정리, 한 장 요약 |

## 핵심 개념

```
브라우저 ──▶ Next 서버 (next-cafe) ──URL + 키──▶ Supabase 프로젝트
               .env.local                        ├─ Postgres 데이터베이스
                                                 ├─ 자동 API (/rest/v1/표이름)
                                                 ├─ Authentication (가입, 로그인)
                                                 └─ Storage (사진 같은 파일)
```

- Supabase 프로젝트 하나에 Postgres 데이터베이스와 그 위의 API, 로그인, 파일 저장이 같이 들어 있어요. 늘 켜져 있어서 내 컴퓨터를 꺼도 돼요.
- 표를 만들면 `프로젝트 주소/rest/v1/표이름` 주소가 저절로 생겨요. 92에서 파이썬 서버가 하던 일을 서버 코드 없이 해요.
- next-cafe는 프로젝트 주소(`NEXT_PUBLIC_SUPABASE_URL`)와 publishable 키(`NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY`)만 알면 Supabase에 물을 수 있어요.
- publishable 키(`sb_publishable_…`)는 브라우저에 보여도 되고 표마다 정한 규칙(RLS)을 따라요. secret 키(`sb_secret_…`)는 모든 규칙을 건너뛰어서 서버 코드에만 두고 `NEXT_PUBLIC_`을 붙이지 않아요.
- `.env.local`은 커밋하지 않는 값을 두는 파일이에요. create-next-app이 만든 `.gitignore` 34번째 줄 `.env*`가 막아 줘요.

무료 플랜(supabase.com/pricing, 2026-12-14에 읽은 값)

| 항목 | Free | Pro |
| --- | --- | --- |
| 가격 | $0 | 월 $25부터 |
| 프로젝트 | 2개까지 | 첫 프로젝트 포함, 더 만들면 월 $10부터 |
| 일시 중지 | 1주일 동안 안 쓰면 멈춰요 | 멈추지 않아요 |
| 월간 사용자 (MAU) | 50,000명 | 100,000명 |
| 데이터베이스 | 500MB | 디스크 8GB |
| 파일 저장 | 1GB, 파일 하나 50MB | 100GB |
| 내보내는 데이터 | 5GB | 250GB |
| 백업 | 없어요 | 매일, 7일 보관 |

요금과 한도는 바뀔 수 있으니 수업 전에 supabase.com/pricing을 한 번 더 확인해요.

## 실습

### 1. 프로젝트 만들기 (브라우저)

1. supabase.com에서 Start your project를 누르고 GitHub 계정으로 가입해요.
2. New project를 누르고 이름은 `next-cafe`, 지역은 가까운 곳(서울)을 골라요.
3. Database Password는 Generate로 만들고 따로 적어 둬요. 대시보드가 다시 보여 주지 않아요.
4. Create new project를 누르고 프로젝트 화면이 열릴 때까지 기다려요.
5. 프로젝트 화면 위쪽의 Connect를 눌러 Next.js 안내에 나온 두 줄을 복사해요.

### 2. `.env.local` 만들기

VS Code에서 `next-cafe` 맨 위, `package.json`과 같은 높이에 `.env.local`을 만들고 복사한 두 줄을 붙여 넣어요. 값은 프로젝트마다 달라요.

```bash
NEXT_PUBLIC_SUPABASE_URL=https://프로젝트ID.supabase.co
NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY=sb_publishable_…
```

### 3. 커밋되지 않는지 확인하기

```bash
ls -a
```

```
.
..
.env.local
.git
.gitignore
.next
AGENTS.md
README.md
app
components
data
eslint.config.mjs
next-env.d.ts
next.config.ts
node_modules
package-lock.json
package.json
public
tsconfig.json
```

```bash
git status
```

```
On branch main
nothing to commit, working tree clean
```

```bash
git check-ignore -v .env.local
```

```
.gitignore:34:.env*	.env.local
```

새 파일을 만들었는데도 커밋할 것이 없다고 나오면 맞아요. `.gitignore` 34번째 줄의 `.env*`가 막고 있어요.

### 4. Next.js가 읽었는지 확인하기

```bash
npm run dev
```

```
▲ Next.js 16.5.1 (Turbopack)
- Local:         http://localhost:3000
- Environments: .env.local
✓ Ready in 331ms
✓ Running next.config.ts took 47ms
- Cache Components enabled
- Partial Prefetching enabled
```

`- Environments: .env.local` 줄이 보이면 두 값을 읽었어요. 수강생 화면에는 `- Network:` 줄도 있어요. `.env.local`을 고친 뒤에는 Ctrl+C로 끄고 다시 켜요.

### 5. (따라 치지 않아도 돼요) 자동 API에 물어보기

```bash
source .env.local
curl -s "$NEXT_PUBLIC_SUPABASE_URL/rest/v1/menus" -H "apikey: $NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY"
```

```
{"code":"PGRST205","details":null,"hint":null,"message":"Could not find the table 'public.menus' in the schema cache"}
```

아직 `menus` 표가 없어서 `PGRST205`가 와요. 114에서 표를 만들면 같은 주소가 메뉴를 돌려줘요.

### 6. 팀원과 나누기: `.env.example`

값을 비운 `.env.example`을 만들어도 `.env*`에 같이 막혀서 `git status`에 나오지 않아요. `.gitignore` 맨 끝에 한 줄을 더해요.

```bash
tail -n 3 .gitignore
```

```
*.tsbuildinfo
next-env.d.ts
!.env.example
```

```bash
git status
```

```
On branch main
Changes not staged for commit:
  (use "git add <file>..." to update what will be committed)
  (use "git restore <file>..." to discard changes in working directory)
	modified:   .gitignore

Untracked files:
  (use "git add <file>..." to include in what will be committed)
	.env.example

no changes added to commit (use "git add" and/or "git commit -a")
```

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `ls -a` | 점으로 시작하는 숨은 파일까지 보여 줘요 |
| `git status` | `.env.local`이 커밋 목록에 없는지 봐요 |
| `git check-ignore -v .env.local` | 그 파일을 `.gitignore`의 몇 번째 줄이 막는지 알려 줘요 |
| `npm run dev` | `- Environments: .env.local` 줄로 값을 읽었는지 봐요 |
| `mv env.local .env.local` | 점이 빠진 파일 이름을 고쳐요 |
| `git restore .gitignore` | 지운 `.env*` 줄을 되돌려요 |

## 문제 해결

| 메시지 | 원인 | 해결 |
| --- | --- | --- |
| `git status`의 Untracked files에 `.env.local` | `.gitignore`에서 `.env*` 줄이 빠졌어요 | `git restore .gitignore`로 되돌려요. secret 키를 올렸다면 새 키를 만들고 옛 키를 지워요 |
| `git status`의 Untracked files에 `env.local` | 파일 이름 앞의 점이 빠졌어요 | `mv env.local .env.local` |
| `npm run dev`에 `- Environments` 줄이 없어요 | 파일 이름이나 자리가 달라요 | `package.json` 옆에 `.env.local`이 있는지 봐요 |
| `PGRST205` `Could not find the table` | 아직 그 표가 없어요 | 114에서 표를 만들어요 |
| 프로젝트가 멈춰 있어요 | 무료 프로젝트를 1주일 동안 안 썼어요 | 대시보드의 Restore를 눌러요 |
| 새 프로젝트가 안 만들어져요 | 무료 프로젝트 2개를 다 썼어요 | 안 쓰는 연습 프로젝트를 지워요 |
| `.env.example`이 `git status`에 안 보여요 | `.env*`가 같이 막아요 | `.gitignore` 끝에 `!.env.example`을 더해요 |

## 강사용

<details>
<summary>파일 구조와 다시 만드는 법</summary>

```
slides/
  deck.json        슬라이드 순서와 파트 구분
  *.html           한 장에 한 파일 (1920×1080, 발표자 노트는 <aside>)
tools/
  terminal.py      99 끝 모양의 next-cafe에 .env.local을 만들고 git, npm run dev, curl을 실제로 실행해 tools/out/term.json에 저장해요
  demo.js          로컬 Supabase Studio 화면을 Chromium으로 찍어 tools/out/shots/에 저장해요
  base.py          편집기, 터미널, 탐색기 그림 (99 덱과 같은 도구)
  gen.py           장 생성 (도우미를 정의하고 slides.py를 실행)
  slides.py        26장의 내용
  out/shots/       화면 캡처 (product-menu.png는 supabase.com의 Product 메뉴)
supabase-intro-slides.html   배포용 HTML
supabase-intro-slides.pdf    슬라이드 PDF
```

- 터미널 줄은 `terminal.py`가 실제로 실행한 값이에요. create-next-app 16.5.1(권장 설정)로 만든 프로젝트에 99의 `app/`, `components/`, `data/`를 넣고 커밋한 뒤, Node.js v26.14.0, git 2.43.0에서 실행했어요.
- Supabase에 보낸 요청(`curl`)은 수강생의 클라우드 프로젝트 대신 로컬 Supabase(CLI 3.6.0, `npx supabase start`)로 보냈어요. `.env.local`의 주소는 로컬 주소(`http://127.0.0.1:54321`)였고, 응답 JSON 모양은 클라우드와 같다고 보고 썼어요.
- 키와 데이터베이스 비밀번호는 로컬 기본값이라도 `term.json`에 넣지 않아요. `terminal.py`가 앞부분만 남기고 가려요.
- `npm run dev`는 다른 프로그램이 3000번 포트를 쓰지 않게 따로 떼어 낸 네트워크(`unshare -n`)에서 켰어요. 그래서 출력에 `- Network:` 줄이 없어요.
- 회색 점선 칸은 아직 넣지 못한 캡처예요. `studio-*`는 `demo.js`가 로컬 Studio에서 찍고, `cloud-*`(New project 화면, Connect 창, 일시 중지된 프로젝트)는 강사 계정에서 직접 찍어 `tools/out/shots/`에 같은 이름으로 넣어요. 그 뒤 `gen.py`를 다시 실행하면 칸이 화면으로 바뀌어요.
- 요금과 한도는 supabase.com/pricing을 2026-12-14에 읽은 값이에요.

```bash
python3 tools/terminal.py
node tools/demo.js
python3 tools/gen.py slides
node ../tools/check.js slides shots
node ../tools/boxcheck.js slides
node ../tools/build_player.js slides supabase-intro-slides.html
node ../tools/export.js slides supabase-intro-slides.pdf
```

</details>

---

<!-- curriculum:nav -->

[← 이전: 99 · Next.js 6: 서버에서 데이터 받기](../99-next-fetch) · [커리큘럼](../README.md) · [다음: 114 · Supabase 2: Database →](../114-supabase-database)

<!-- /curriculum:nav -->
