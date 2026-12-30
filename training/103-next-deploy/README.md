# Next.js 10강 · 빌드와 배포

> 지금까지 만든 `~/next-cafe`는 `npm run dev`로 띄운 내 컴퓨터에서만 열려요. 친구 휴대폰에서 `localhost:3000`을 열면 그 휴대폰 자신에게 묻기 때문이에요. 이 챕터에서는 `npm run build`로 손님용 결과물(`.next`)을 한 번 만들고, build 끝에 나오는 표에서 페이지마다 언제 만드는지(○ ◐ ƒ)를 읽고, `npm start`로 띄워 dev와 비교해요. 그다음 GitHub에 올린 레포를 Vercel에 연결해 배포하고, `.env.local`에만 있던 환경 변수(9강)를 Vercel에 등록해요. 끝은 `git push origin main`만 하면 Vercel이 다시 배포하는 장면이에요. 7강(캐싱), 8강(메타데이터), 9강(이미지, 폰트, 환경 변수)까지 만든 `~/next-cafe`와 React 13강의 `~/cafe-server`를 이어서 써요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/103-next-deploy/next-deploy-slides.html) · [PDF 받기](https://axroadmap.com/decks/103-next-deploy/next-deploy-slides.pdf) | [Next.js 9강 · 이미지, 폰트, 환경 변수](../102-next-assets-env) | [Next.js 11강 · 폼과 Server Action](../104-next-server-actions) |

<!-- /curriculum:top -->

## 학습 목표

- `npm run build`가 `.next` 폴더에 손님용 결과물을 만든다는 것을 알고, build 로그에서 타입 검사와 페이지 미리 만들기 단계를 찾을 수 있어요.
- build 끝의 Route 표에서 ○ Static, ◐ Partial Prerender, ƒ Dynamic과 `1h 1d`(7강의 `use cache`)를 읽을 수 있어요.
- `npm start`로 결과물을 띄우고, 코드를 고치면 다시 build해야 바뀐다는 것을 dev와 비교해 설명할 수 있어요.
- `.env.local`, `.next`, `node_modules`가 GitHub에 올라가지 않는 까닭을 `git check-ignore -v`로 확인할 수 있어요.
- GitHub 레포를 Vercel에 Import해 배포하고, 빠진 환경 변수를 Settings의 Environment Variables에 넣은 뒤 Redeploy할 수 있어요.
- Vercel 서버에서 `localhost`가 Vercel 서버 자신을 가리킨다는 것을 알고, 누구나 닿는 https 주소를 넣을 수 있어요.
- `git push origin main`이 Production, 다른 브랜치 push가 Preview 배포가 된다는 것을 알아요.
- Preview 주소는 기본 설정에서 로그인한 나와 허락한 사람에게만 열린다는 것을 알고, 친구에게는 공유 링크로 보여 줄 수 있어요.

## 시작하기 전에

- 2강의 `~/next-cafe`(`npx create-next-app@latest next-cafe`의 추천 기본값, Next.js 16.5.1)에 7~9강에서 고친 모양을 써요. 메뉴와 공지는 `${process.env.MENU_API_URL}/api/...json`으로 받아요(`use cache`, `cacheLife("hours")`). `.env.local`에는 `MENU_API_URL`과 `NEXT_PUBLIC_SHOP_PHONE`이 있어요. 사이트 주소는 `data/site.ts`의 `siteUrl` 한 곳에 있어요.
- 앞 강의 파일이 없거나 다르면 [시작 파일](./start/)을 받아 `~/next-cafe` 폴더에 덮어써요. 폴더부터 없으면 `npx create-next-app@latest next-cafe`(추천 기본값)로 먼저 만들어요. 점으로 시작하는 파일도 들어 있어서 터미널에서 풀어요. Windows에서 `unzip: command not found`가 나오면 `unzip -o`를 `/c/Windows/System32/tar.exe -xf`로, `-d`를 `-C`로 바꿔 쳐요.

```bash
unzip -o ~/Downloads/103-next-deploy-start.zip -d ~/next-cafe
cd ~/next-cafe
cp .env.example .env.local
```

- 시작 파일에 메뉴 사진은 없어요. `public/images`에 아무 사진이나 `americano.jpg`, `latte.jpg`, `mocha.jpg`, `greentea.jpg`라는 이름으로 넣어요. `app/favicon.ico`가 있으면 지워요(8강).
- React 13강의 `~/cafe-server`와 파이썬 서버(`uv run python -m http.server 8000`)를 켜 둬요. build할 때 메뉴를 물어요. `api/menus.json`의 메뉴마다 9강에서 더한 `image` 칸이 있어야 사진이 나와요.
- 터미널과 Git 2강의 `git add`, `git commit -m`, `git push origin main`과 12강의 `gh repo create`를 배운 것으로 써요.
- Vercel 배포는 vercel.com의 무료 Hobby 요금제와 GitHub 계정이 있어야 해요. 슬라이드의 Vercel 화면은 공식 문서의 순서대로 그린 그림이고, 주소의 `haneul`은 예시 계정 이름이에요.
- 다루지 않아요: 도메인 연결, Vercel CLI 배포, 다른 호스팅(Netlify, Cloudflare 등), `output: "export"` 정적 내보내기, Docker로 배포, revalidate 주소에 비밀 값 확인을 넣는 코드, 모니터링과 로그 분석.

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 들어가기 | 1~2 | 표지, 순서 |
| 1 · 왜 필요한가 | 3~5 | 친구 휴대폰에서 안 열리는 localhost, 손님 앞에 두기 어려운 dev 서버, build와 start와 Vercel 큰 그림 |
| 2 · 가장 작은 예제 | 6~7 | `npm run build` 로그와 `.next`, `npm start`로 띄운 /menu |
| 3 · 하나씩 보기 | 8~11 | Route 표의 ○ ◐ ƒ와 `1h 1d`, build 때 만든 menu.html, start 중에 고친 코드가 안 보이는 것, dev와 start 비교표 |
| 4 · Vercel에 올리기 | 12~19 | GitHub에 올리기와 `.gitignore`, Import, 설정 화면, 환경 변수가 없어 멈춘 첫 배포, localhost를 넣으면 안 되는 까닭, Environment Variables와 Redeploy, 다시 배포한 build 로그, 받은 주소로 열기 |
| 5 · push하면 다시 배포 | 20~21 | `git push origin main`과 Deployments 목록, 브랜치 push와 Preview 주소 |
| 6 · 비교하기 | 22~23 | Vite의 `dist`와 Next의 `.next`, dev와 start와 Vercel |
| 7 · 오류와 함정 | 24~26 | dev는 되는데 build가 멈추는 타입 오류, build 없이 `npm start`, 환경 변수는 새 배포부터 |
| 8 · 실제 상황 | 27~29 | push 전 확인 네 가지, 가격을 바꿨는데 그대로일 때 revalidate, 8강의 `siteUrl`을 배포 주소로 |
| 정리 | 30~32 | 막혔을 때 보는 표, 이럴 때 이렇게 해요, 한 장 요약 |

## 핵심 개념

```mermaid
flowchart TB
    subgraph P["내 컴퓨터"]
        direction LR
        A["app/, components/"] -->|"npm run build"| N[".next/"] -->|"npm start"| L["localhost:3000"]
    end
    subgraph I["인터넷"]
        direction LR
        G["GitHub 레포"] --> V["Vercel<br/>npm install,<br/>npm run build, 실행"]:::hot --> U["https://….vercel.app"]
    end
    P -->|"git push origin main"| I
```

- `npm run build`는 코드를 손님용으로 묶고, 타입 검사를 하고, 미리 만들 수 있는 페이지를 HTML로 만들어 `.next`에 둬요. 이때 7강의 `use cache`가 붙은 메뉴와 공지를 파이썬 서버에 물어요.
- `npm start`는 `.next`를 실행해요. 코드를 고쳐도 다시 build하기 전에는 화면이 안 바뀌어요.
- Vercel은 GitHub 레포를 받아 같은 `npm install`과 `npm run build`를 치고 결과를 인터넷 주소에 올려요. `.env.local`은 GitHub에 안 올라가니 환경 변수는 Vercel의 Settings에 따로 넣어요.

| | `npm run dev` | `npm run build` + `npm start` | Vercel |
| --- | --- | --- | --- |
| 어디서 | 내 컴퓨터 | 내 컴퓨터 | Vercel 서버 |
| 누가 열어요 | 나 | 나(확인용) | 누구나 |
| 코드를 고치면 | 저장하면 바로 | 다시 build | push하면 다시 배포 |
| 환경 변수 | `.env.local` | `.env.local` | Settings의 Environment Variables |

### Preview 주소를 친구에게 보내면 열릴까요?

바로 열리지 않아요. Vercel은 새 프로젝트에 Vercel Authentication(Vercel 로그인을 확인하는 보호 설정)을 켜 둬요. 손님이 보는 Production 주소는 누구나 열지만, 브랜치를 push해서 생긴 Preview 주소는 Vercel에 로그인한 나와 내가 허락한 사람에게만 열려요. 친구가 열면 메뉴 대신 Vercel 로그인 화면이 나와요. 아직 공개하지 않은 메뉴와 가격이 새지 않게 막아 주는 설정이에요.

| 주소 | 누가 열 수 있나요 |
| --- | --- |
| Production(`next-cafe-haneul.vercel.app`) | 누구나 |
| Preview(`next-cafe-git-new-menu-haneul.vercel.app`) | 로그인한 나와 허락한 사람, 공유 링크를 받은 사람 |
| 배포마다 따로 생기는 주소 | Preview와 같아요. 친구에게는 Production 주소를 보내요 |

친구에게 Preview를 보여 줄 때는 공유 링크를 만들어요.

1. 프로젝트의 Deployments에서 보여 줄 Preview 배포를 골라요.
2. Share를 누르고 Anyone with the link를 골라 링크를 복사해요.
3. 다 봤으면 같은 자리에서 Only people with access로 되돌려요. 보낸 링크가 더는 열리지 않아요.

공유 링크는 로그인 없이 열리니 받은 사람이 다른 곳에 옮기면 그 사람도 볼 수 있어요. Hobby 요금제에서는 공유 링크도, 허락할 수 있는 바깥 사람도 계정에 하나씩이에요. 보호를 끄는 설정(Settings의 Deployment Protection)도 있지만, 끄면 이미 만든 배포까지 모두 공개돼요. 연습할 때도 켜 둬요.

Vercel 공식 문서의 [Vercel Authentication](https://vercel.com/docs/deployment-protection/methods-to-protect-deployments/vercel-authentication)과 [Sharable Links](https://vercel.com/docs/deployment-protection/methods-to-bypass-deployment-protection/sharable-links)를 보고 적었어요(확인일 2026-12-22). 팀에서 기본값을 바꿔 두었다면 다를 수 있어요.

## 실습

파이썬 서버를 켠 채 `~/next-cafe`에서 build해요.

```bash
cd ~/cafe-server
uv run python -m http.server 8000
```

다른 터미널에서 쳐요.

```bash
cd ~/next-cafe
npm run build
```

```
▲ Next.js 16.5.1 (Turbopack)
- Environments: .env.local
…
✓ Compiled successfully in 3.1s
  Running TypeScript ...
  Finished TypeScript in 2.6s ...
  Collecting page data using 3 workers ...
  Generating static pages using 3 workers (0/15) ...
파이썬 서버에 메뉴를 물어요
파이썬 서버에 공지를 물어요
✓ Generating static pages using 3 workers (15/15) in 555ms
  Finalizing page optimization ...

Route (app)                 Revalidate  Expire
┌ ○ /
├ ○ /_not-found
├ ○ /about
├ ○ /about/map
├ ○ /api/menus                      1h      1d
├ ƒ /api/revalidate/menus
├ ƒ /api/revalidate/notice
├ ○ /icon.png
├ ○ /kiosk
├ ○ /menu                           1h      1d
├   /menu/[id]
│ └ ◐ /menu/[id]
├ ○ /opengraph-image.png
├ ○ /robots.txt
└ ○ /sitemap.xml                    1h      1d


○  (Static)             prerendered as static content
◐  (Partial Prerender)  prerendered as static HTML with dynamic server-streamed content
ƒ  (Dynamic)            server-rendered on demand
```

결과물을 띄워 `http://localhost:3000/menu`를 열어요. 왼쪽 아래 N 표시가 없어요.

```bash
npm start
```

```
▲ Next.js 16.5.1
- Local:         http://localhost:3000
- Network:       http://192.0.2.2:3000
✓ Ready in 77ms
```

GitHub에 올리기 전에 올라가지 않는 파일을 확인해요.

```bash
git status --short
git check-ignore -v .env.local .next node_modules
```

```
.gitignore:34:.env*	.env.local
.gitignore:17:/.next/	.next
.gitignore:4:/node_modules	node_modules
```

처음 한 번은 레포를 만들어 올려요. `.env.example`은 9강에서 `.gitignore`에 더한 `!.env.example` 줄 덕분에 올라가요.

```bash
git add .gitignore .env.example next.config.ts app components data public
git commit -m "feat: 메뉴 페이지와 서버 데이터"
gh repo create next-cafe --public --source=. --remote=origin
git push origin main
```

메뉴와 공지 파일도 인터넷에 둬야 해요. Vercel 서버는 내 노트북의 파이썬 서버에 닿지 못해요. `cafe-server` 폴더를 공개 레포로 올려요. 누구나 볼 수 있으니 메뉴와 공지만 든 `api` 폴더만 담아요.

```bash
cd ~/cafe-server
git init
git add api
git commit -m "feat: 메뉴와 공지 파일"
gh repo create cafe-server --public --source=. --remote=origin
git push origin main
```

`https://raw.githubusercontent.com/계정/cafe-server/main/api/menus.json`을 브라우저로 열어요(`계정`은 내 GitHub 이름). 메뉴 JSON이 그대로 보이면 돼요.

Vercel에서는 이 순서로 눌러요.

1. vercel.com에 GitHub 계정으로 가입해요. Hobby 요금제는 연습과 개인 용도로만 무료예요. 실제 가게 사이트라면 유료 요금제를 확인해요([이용 약관](https://vercel.com/legal/terms), 확인일 2026-12-23).
2. Add New에서 Project를 골라요.
3. 레포 목록에서 next-cafe 옆의 Import를 눌러요.
4. Configure Project에서 Framework Preset이 Next.js인지 보고 Deploy를 눌러요.
5. build가 `MENU_API_URL` 때문에 멈추면 Settings, Environment Variables에 `MENU_API_URL`과 `NEXT_PUBLIC_SHOP_PHONE`을 넣고 Save해요. `MENU_API_URL`에는 `localhost`가 아니라 누구나 닿는 https 주소(예: GitHub에 올린 cafe-server의 `https://raw.githubusercontent.com/계정/cafe-server/main`)를 넣어요. 뒤의 `/api/menus.json`은 코드가 붙이니 적지 않아요.
6. Deployments에서 실패한 배포의 점 세 개를 눌러 Redeploy해요.
7. 배포 주소가 생겼으니 `data/site.ts`의 `siteUrl`을 그 주소로 바꿔 push해요. 그대로 두면 공유 카드 그림과 사이트맵 주소가 `http://localhost:3000`이라 다른 사람은 열 수 없어요.

```ts
// data/site.ts
export const siteUrl = "https://next-cafe-haneul.vercel.app";
```

```bash
cd ~/next-cafe
git add data/site.ts
git commit -m "fix: 사이트 주소를 배포 주소로"
git push origin main
```

   새 배포가 Ready가 되면 `배포 주소/sitemap.xml`을 열어요. `<loc>` 일곱 개가 모두 배포 주소로 시작하면 돼요.

그다음부터는 고치고 push만 하면 다시 배포돼요.

```bash
git add app/page.tsx
git commit -m "feat: 영업시간을 8시부터 22시까지로"
git push origin main
```

### 배포하면 버리는 주소도 같이 열려요

7강에서 만든 `/api/revalidate/menus`와 `/api/revalidate/notice`도 함께 배포돼요. 로그인을 확인하지 않아서 이 주소는 누구나 부를 수 있어요. 비밀 값이 새지는 않지만, 부를 때마다 메모가 비워져서 다음 손님이 메뉴 서버에 다시 물어요. 연습 사이트는 그대로 둬도 돼요. 손님을 받는 사이트라면 배포 전에 `app/api/revalidate` 폴더를 지우거나 비밀 값을 확인한 요청만 받아요. Supabase 3강에서는 로그인한 사장님만 부르게 막아요.

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `npm run build` | `.next`에 손님용 결과물을 만들어요. 타입 검사도 해요 |
| `npm start` | `.next`를 실행해요(build 먼저) |
| `git check-ignore -v .env.local` | 파일이 올라가지 않는 까닭(`.gitignore`의 몇째 줄)을 보여 줘요 |
| `git push origin main` | Vercel이 Production으로 다시 배포해요 |
| `git push origin new-menu` | 다른 브랜치는 Preview 주소로 배포돼요. 나와 허락한 사람만 열어요 |

## 문제 해결

| 메시지 | 원인 | 해결 |
| --- | --- | --- |
| `localhost에서 연결을 거부했습니다` | 다른 기기에서 localhost를 열었어요 | 배포한 https 주소를 보내요 |
| `Failed to parse URL from undefined/api/menus.json` | Vercel에 `MENU_API_URL`이 없어요(`.env.local`은 안 올라가요) | Settings의 Environment Variables에 넣고 Redeploy해요 |
| `connect ECONNREFUSED 127.0.0.1:8000` | build할 때 파이썬 서버가 꺼져 있었거나, Vercel에 localhost 주소를 넣었어요 | 내 컴퓨터는 서버를 켜고, Vercel에는 누구나 닿는 https 주소를 넣어요 |
| `error TS2367` 뒤 `Failed to type check.` | dev에서는 지나친 타입 오류를 build가 잡았어요 | 고치고 push 전에 `npm run build`를 쳐 봐요 |
| `components/MenuList.tsx`에서 `error TS2741: Property 'image' is missing` | 6강 10번에서 만든 파일이 남아 있어요. 9강에서 카드에 더한 `image`를 이 파일은 넘기지 않아요 | `components/MenuList.tsx`를 지우고 다시 build해요 |
| `Could not find a production build in the '.next' directory.` | build 없이 `npm start`를 쳤어요 | `npm run build`부터 쳐요 |
| 고쳤는데 화면이 그대로(`npm start`) | start는 build한 `.next`를 실행해요 | 다시 build하거나 push해요 |
| 가격을 바꿨는데 그대로(○ 1h) | build 때 받아 둔 메뉴를 1시간 동안 써요(7강) | `/api/revalidate/menus`를 열어요 |
| 가격을 안 고쳤는데 메뉴 서버에 요청이 자꾸 와요 | 누군가 버리는 주소를 불러요. 누구나 부를 수 있는 주소예요 | 배포 전에 `app/api/revalidate`를 지우거나 비밀 값을 확인해요 |
| 공유 카드에 그림이 안 나와요 | `siteUrl`이 `http://localhost:3000` 그대로예요 | `data/site.ts`를 배포 주소로 고쳐 push해요 |
| 환경 변수를 바꿨는데 그대로 | 환경 변수는 새 배포부터 적용돼요 | Redeploy해요 |
| 친구가 Preview 주소를 열면 Vercel 로그인 화면이 나와요 | Preview는 기본 설정에서 로그인한 나와 허락한 사람에게만 열려요 | 그 배포의 Share에서 Anyone with the link를 골라 공유 링크를 보내요 |

## 강사용

<details>
<summary>파일 구조와 다시 만드는 법</summary>

```
slides/              한 장에 한 파일 (1920×1080, 발표자 노트는 <aside>)
tools/
  start/             7강, 8강, 9강을 합친 next-cafe 끝 모양 (app, components, data)
  root/              next.config.ts, .env.example, .gitignore (9강)
  cafe-server/api/   menus.json, notice.json (배포 장면의 공개 주소로도 써요)
  make_images.py     9강의 메뉴 그림 4장을 그려요
  pages.py           장면별 파일(start, typeerr)을 tools/pages/에 써요
  demo.js            dev, build, start, vercel build를 실제로 돌려 tools/out/에 남겨요
  gen.py             장 생성 (base.py, slides.py, slides2.py)
next-deploy-slides.html
next-deploy-slides.pdf
```

출력은 `tools/demo.js`로 실제 Next.js 16.5.1, React 19.3.1, TypeScript 5.9.3, Tailwind 4.3.3, Prettier 3.8.1, Python 3.13 `http.server`, Vercel CLI 69.1.0(`vercel build`), Playwright Chromium을 Node.js v26.14.0과 `/Users/haneul/next-cafe`에서 실행해 옮겼어요. Vercel 대시보드 화면(Import, 설정, 환경 변수, Deployments)은 공식 문서 순서대로 그린 그림이고, Vercel Build Logs 칸은 같은 프로젝트를 `vercel build`로 실제로 build한 출력이에요. 배포 주소 `next-cafe-haneul.vercel.app`과 cafe-server 레포 주소는 예시예요.

```bash
python3 tools/pages.py
node tools/demo.js
python3 tools/gen.py slides
node ../tools/check.js slides shots
node ../tools/build_player.js slides next-deploy-slides.html
node ../tools/export.js slides next-deploy-slides.pdf
```

</details>

---

<!-- curriculum:nav -->

[← 이전: Next.js 9강 · 이미지, 폰트, 환경 변수](../102-next-assets-env) · [커리큘럼](../README.md) · [다음: Next.js 11강 · 폼과 Server Action →](../104-next-server-actions)

<!-- /curriculum:nav -->
