# HTML과 CSS 11강 · 반응형 화면 만들기

> 10강에서 grid로 만든 프로필 페이지(`~/profile`)를 휴대폰, 태블릿, 컴퓨터에서 각자 알맞은 모양으로 바뀌게 만들어요. `index.html`의 `head`에 viewport 한 줄을 더하고, 나머지는 `style.css`에서 크기 단위와 미디어 쿼리(`@media`)로 고쳐요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/64-css-responsive/css-responsive-slides.html) · [PDF 받기](https://axroadmap.com/decks/64-css-responsive/css-responsive-slides.pdf) | [HTML과 CSS 10강 · grid로 칸 나누기](../63-css-grid) | [HTML과 CSS 12강 · CSS 정리와 마무리](../65-css-finish) |

<!-- /curriculum:top -->

## 학습 목표

- 10강에서 만든 페이지를 휴대폰으로 열면 왜 글자가 깨알만 해지는지 viewport 줄로 설명할 수 있어요.
- F12 기기 툴바로 컴퓨터에서 휴대폰 크기를 미리 볼 수 있어요.
- `%`, `rem`, `em`, `vh`가 각각 무엇을 따라 커지고 작아지는지 말하고, 그림에 `max-width: 100%`를 줄 수 있어요.
- `@media (width >= 600px) { }`를 조건과 상자로 나눠 읽을 수 있어요.
- 휴대폰 모양을 기본 규칙으로 먼저 쓰고, 넓은 창 규칙을 아래에 더할 수 있어요.
- 옛 글의 `min-width`, `max-width`를 오늘 쓰는 부등호 모양으로 바꿔 읽을 수 있어요.
- 화면만 이상하고 오류 메시지가 없는 문제 넷(viewport 줄 없음, `@media`를 위에 씀, 단위 빠짐, 부등호 거꾸로)을 알아봐요.

## 시작하기 전에

- 1강의 `~/profile` 폴더, Live Preview(`http://127.0.0.1:3000/index.html`), Prettier(저장할 때 정리)를 그대로 써요.
- 9강의 flex(`.intro`, `nav ul`)와 10강의 grid(`.cards`, `body`의 `grid-template-areas`)가 들어 있는 `style.css`를 이어서 고쳐요.
- 휴대폰 크기로 보려면 개발자 도구가 필요해요. 미리보기 창에서는 기기 툴바가 바로 안 보여서, 1강의 `launch.json`으로 F5를 눌러 Chrome 창을 열어요.
- 앞 강의 파일이 없거나 다르면 [시작 파일](./start/)을 받아 `~/profile` 폴더에 덮어써요. 10강이 끝난 모양이에요. 슬라이드 화면에는 메뉴가 세 개인데, 내 페이지에는 6강에서 더한 "메시지 보내기"까지 네 개예요. 규칙은 똑같이 써요.
- 오늘 완성한 모양은 [examples/profile/style.css](examples/profile/style.css)와 [examples/profile/index.html](examples/profile/index.html)이에요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 들어가기 | 1~3 | 표지, 순서, `profile` 폴더와 고칠 파일 |
| 1 · 왜 필요한가와 큰 그림 | 4~7 | 휴대폰에서 980px로 그려 줄어든 10강 페이지, viewport 줄만 넣으면 찌그러지는 칸, 세 화면과 창 폭 막대(눌러 보기), 가장 작은 `@media` |
| 2 · viewport와 기기 툴바 | 8~9 | `<meta name="viewport" ...>`의 두 부분, F12 기기 툴바(`Ctrl+Shift+M`) |
| 3 · 크기 단위 | 10~16 | 단위 지도, 그림의 `max-width: 100%`, `%`, `rem`과 브라우저 글꼴 크기, `em`이 겹치는 함정, `vh`, 프로필에 쓴 단위 |
| 4 · 미디어 쿼리 | 17~25 | `@media`의 세 부분, 휴대폰 먼저, 부등호 모양과 `min-width`, 1칸 기본 규칙, 600px 규칙, 900px 규칙, `auto-fit`, 나누는 폭 고르기, 8~10강과 비교 |
| 5 · 오류와 함정 | 26~29 | viewport 줄 없음, 맨 위에 쓴 `@media`, px 빠진 숫자, 거꾸로 쓴 부등호 |
| 6 · 실제 상황 | 30~32 | 프로필 세 화면, 카페 하루의 `span 2` 함정, 카페 하루 세 화면 |
| 정리 | 33~35 | 막힐 때, 언제 쓰는지, 한 장 요약 |

## 핵심 개념

```
창 폭  0px ─────────── 600px ──────── 900px ────────▶
       기본 규칙 (휴대폰, 카드 1칸) ─────────────────────▶
                       @media (width >= 600px) ─────▶  카드 2칸
                                      @media (width >= 900px) ▶  카드 3칸 + aside
```

- viewport 줄이 없으면 휴대폰은 페이지를 980px 넓이로 그린 뒤 화면에 맞게 줄여요. `<meta name="viewport" content="width=device-width, initial-scale=1.0" />`을 넣으면 기기 폭(예: 390px) 그대로 그려요.
- `@media (조건) { 규칙 }`은 조건이 참일 때만 안의 규칙을 켜는 상자예요. 안의 규칙은 8~10강에서 쓰던 속성 그대로예요.
- 휴대폰 모양을 `@media` 없는 기본 규칙으로 먼저 쓰고, 넓은 창 규칙을 그 아래에 더해요. 7강에서 배운 대로 아래에 적은 규칙이 이겨요.
- `(width >= 600px)`은 옛 모양 `(min-width: 600px)`과 같아요. `<=`는 `max-width`예요. 부등호 모양은 2023년부터 주요 브라우저가 모두 읽어요.
- `%`는 부모 상자 폭, `rem`은 html 글자 크기(보통 16px), `vh`와 `vw`는 창 높이와 창 폭의 1%를 따라가요. 글자 크기는 `rem`이 안전해요.
- `em`은 그 태그의 글자 크기를 따라가요. `font-size`에 쓴 `em`만 부모 글자 크기를 따라가요. 그래서 목록 안의 목록에 `li { font-size: 1.2em; }`을 주면 안쪽으로 갈수록 글자가 커져요.
- 그림에 `max-width: 100%`와 `height: auto`를 주면 칸보다 커지지 않고 비율을 지켜요.
- 나누는 폭은 기기 이름이 아니라 내 페이지가 깨지기 시작하는 폭으로 골라요. 이 페이지는 600px과 900px이에요.
- 카드처럼 같은 것을 늘어놓을 땐 `repeat(auto-fit, minmax(200px, 1fr))`로 `@media` 없이 칸 수를 바꿀 수도 있어요.

`em`은 글자가 커질 때 여백도 같이 커져야 하는 곳에 써요. 아래 두 버튼은 `padding`이 똑같이 `0.5em 1em`이에요.

```css
.small,
.big {
  padding: 0.5em 1em;
}
.small {
  font-size: 16px;
}
.big {
  font-size: 24px;
}
```

| 버튼 | 글자 크기 | 계산된 `padding` |
| --- | --- | --- |
| `.small` | 16px | 위아래 8px, 좌우 16px |
| `.big` | 24px | 위아래 12px, 좌우 24px |

두 버튼은 같은 부모 안에 있어요. `em`이 부모를 따라갔다면 여백도 똑같았을 거예요.

## 실습

과제: 10강까지 만든 `~/profile`을 휴대폰, 태블릿, 컴퓨터에서 알맞게 바뀌는 페이지로 만들어요. 한 단계마다 저장하고, F5로 연 Chrome에서 F12 기기 툴바를 켜고 폭을 390, 700, 1280으로 바꿔 가며 봐요.

1. `index.html`의 `head`, `charset` 줄 아래에 viewport 줄을 넣어요.

   ```html
   <meta name="viewport" content="width=device-width, initial-scale=1.0" />
   ```

2. `style.css` 맨 아래에 그림 규칙과 rem 글자 크기를 더해요.

   ```css
   /* 11강: 그림이 화면보다 커지지 않게 */
   img {
     max-width: 100%;
     height: auto;
   }

   /* 11강: 글자 크기를 rem으로 */
   h1 {
     font-size: 2.5rem;
   }
   h2 {
     font-size: 1.75rem;
   }
   .hello {
     font-size: 1.25rem;
   }
   ```

3. 10강에서 쓴 칸 나누기를 휴대폰 모양(한 칸)으로 바꿔요. 이미 있는 규칙의 값만 고쳐요.

   ```css
   .intro {
     display: flex;
     flex-direction: column;
     align-items: flex-start;
     gap: 24px;
   }
   .cards {
     display: grid;
     grid-template-columns: 1fr;
     gap: 16px;
   }
   body {
     display: grid;
     grid-template-columns: 1fr;
     grid-template-areas:
       "header"
       "main"
       "aside"
       "footer";
     gap: 24px;
     max-width: 1080px;
     margin: 0 auto;
   }
   ```

4. 맨 아래에 600px 이상 규칙을 더해요. 폭 700에서 사진과 글이 나란히, 카드가 두 칸이면 돼요.

   ```css
   /* 11강: 600px 이상 (태블릿) */
   @media (width >= 600px) {
     .intro {
       flex-direction: row;
       align-items: center;
     }
     .cards {
       grid-template-columns: repeat(2, 1fr);
     }
   }
   ```

5. 그 아래에 900px 이상 규칙을 더해요. 10강에서 쓴 값을 옮겨 와요. 폭 1280에서 카드 세 칸과 오른쪽 aside가 보이면 돼요.

   ```css
   /* 11강: 900px 이상 (컴퓨터) */
   @media (width >= 900px) {
     .cards {
       grid-template-columns: repeat(3, 1fr);
     }
     body {
       grid-template-columns: 1fr 260px;
       grid-template-areas:
         "header header"
         "main aside"
         "footer footer";
     }
   }
   ```

6. 기기 툴바 오른쪽 손잡이를 끌어 폭을 천천히 줄여 보며 600과 900을 지날 때 모양이 바뀌는지 봐요.

7. 카페 하루(`~/cafe-site`)도 같은 600px과 900px으로 맞춰요. 고칠 곳은 네 가지예요. 전체 모양은 [examples/cafe-site/style.css](examples/cafe-site/style.css)에 있어요.

   - `index.html`에도 1번의 viewport 줄을 넣어요. 이 줄이 없으면 휴대폰이 980px로 그려서 세 칸이 그대로 나와요.
   - `header`는 기본을 `flex-direction: column`과 `align-items: flex-start`로 두고, 600px부터 `row`, `space-between`, `center`로 돌려요.
   - `.menu-list`와 `body`의 칸은 3번처럼 한 칸으로 고치고, 두 칸은 600px, 세 칸과 aside는 900px 상자에 넣어요.
   - 10강에서 오늘의 추천 카드에 준 `grid-column: span 2`는 600px 이상 `@media` 안으로 옮겨요.

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `<meta name="viewport" content="width=device-width, initial-scale=1.0" />` | 휴대폰이 기기 폭으로 그리게 해요 |
| `@media (width >= 600px) { }` | 창 폭이 600px 이상일 때만 안의 규칙을 켜요 |
| `@media (width <= 599px) { }` | 창 폭이 599px 이하일 때만 켜요 |
| `max-width: 100%;` | 담긴 칸보다 커지지 않아요 |
| `height: auto;` | 줄어든 폭에 맞춰 높이도 줄여요 |
| `font-size: 1.25rem;` | html 글자 크기의 1.25배 |
| `min-height: 50vh;` | 창 높이의 절반 이상 |
| `grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));` | 200px 이상 칸을 들어가는 만큼 |
| `Ctrl+Shift+M` | F12에서 기기 툴바 켜기 (Mac `Cmd+Shift+M`) |

## 문제 해결

모두 오류 메시지가 없고 화면만 이상한 경우예요. F12 기기 툴바로 폭을 바꿔 가며 확인해요.

| 증상 | 원인 | 해결 |
| --- | --- | --- |
| 휴대폰에서 페이지가 통째로 작아요 | viewport 줄이 없어요 | `head`에 `<meta name="viewport" ...>` |
| 그림이 화면 밖으로 나가요 | 그림 폭이 화면보다 넓어요 | `img { max-width: 100%; height: auto; }` |
| 휴대폰에서 페이지가 옆으로 밀려요 | 카드 세 칸이나 260px 열이 기본 규칙에 있어요 | 기본 규칙의 열은 `1fr` 하나로, 여러 칸은 `@media` 안에 |
| 넓은 창인데 `@media`가 안 먹어요 | `@media`가 기본 규칙보다 위에 있어요 | `@media`는 파일 맨 아래 |
| 한 `@media`만 통째로 안 켜져요 | 숫자에 단위가 빠졌어요 | `(width >= 900px)` |
| 좁은 창과 넓은 창이 뒤바뀌어요 | 부등호가 거꾸로예요 | 휴대폰 먼저는 `>=` |
| 휴대폰에서 칸이 둘로 찌그러져요 | 1칸 grid에 `span 2`가 남았어요 | `span`은 `@media` 안에 |
| 목록 안의 목록 글자가 점점 커져요 | 글자 크기를 `em`으로 줬어요 | `rem`으로 바꿔요 |
| 기기 툴바 아이콘이 안 보여요 | Live Preview 미리보기 창이에요 | F5로 Chrome 창을 열어요 (1강) |

## 강사용

<details>
<summary>파일 구조와 다시 만드는 법</summary>

```
start/           10강이 끝난 모양(index.html, style.css, 메뉴에 이어진 페이지들, 그림)
examples/
  profile/       오늘 완성한 프로필 페이지 (index.html은 10강에 viewport 한 줄만 더했어요)
  cafe-site/     카페 하루, 같은 600px과 900px
slides/
  deck.json      슬라이드 순서와 파트 구분
  *.html         한 장에 한 파일 (1920×1080, 발표자 노트는 <aside>)
tools/
  start/         stages/를 만들 때 읽는 10강 끝 모양 (profile, cafe-site)
  make_stages.py 단계별 CSS(stages/)와 examples/를 만들어요
  stages/        s0 = 10강 끝, s5 = 완성, err-*와 cafe-* = 오류와 카페 장면
  samples/       %, rem, em, vh, 그림 폭, 가장 작은 @media 연습 페이지
  shots.js       Chromium 캡처, 상자 위치, 창 폭과 칸 너비 같은 계산된 값
  lib.py         장 그리기 도구 (8강에서 가져와 @media 색을 더했어요)
  gen.py         이 챕터의 장 생성
  out/           캡처와 boxes.json, shots.log
css-responsive-slides.html   배포용 HTML
css-responsive-slides.pdf    슬라이드 PDF
```

- 브라우저와 휴대폰 화면은 `127.0.0.1:3000`에서 연 실제 Chromium 캡처예요. 휴대폰은 Chromium의 휴대폰 모드(390 × 844, F12 기기 툴바와 같은 방식)로 찍었고, 리눅스에서 찍어서 나눔고딕으로 보여요. 창 폭, 페이지 폭, 칸 너비, 글자 크기 숫자는 브라우저가 계산한 값(`tools/out/shots.log`)이에요.
- 6장(큰 그림)은 창 폭 막대의 손잡이를 끄는 눌러 보기 장이에요. PDF에는 손잡이가 700px에 놓인 처음 화면이 들어가요.
- 20, 27, 28, 29장의 컴퓨터 창은 공부 일기 카드가 보이게 내려서 나눔고딕으로 다시 찍은 화면이에요.
- rem 장의 "글꼴 크기: 크게"는 Chrome 설정과 같은 값(20px)을 DevTools 프로토콜로 넣어서 찍었어요.
- F12 기기 툴바 장의 개발자 도구 창과 viewport 장의 휴대폰 그림은 슬라이드에 그렸어요.
- 최신 문서 기준(2026-12): MDN의 미디어 쿼리 안내는 부등호 모양(`width >= 600px`)과 휴대폰 먼저를 권하고, viewport는 `width=device-width`만 적어도 된다고 해요. 덱은 Emmet이 넣어 주는 `initial-scale=1.0`까지 적은 줄을 써요.
- 시작 모양(`tools/start/`)은 9강, 10강의 끝 모양을 옮긴 거예요. 9강, 10강의 끝 파일이 바뀌면 `tools/start/`를 바꾸고 아래 명령을 차례로 다시 쳐요.

검사, HTML, PDF를 만드는 공용 도구(`check.js`, `build_player.js`, `export.js`)는 맨 위 [tools/](../tools)에 한 벌만 있어요. 명령은 이 폴더에서 쳐요.

```bash
python3 tools/make_stages.py
node tools/shots.js
python3 tools/gen.py slides
node ../tools/check.js slides shots
node ../tools/build_player.js slides css-responsive-slides.html
node ../tools/export.js slides css-responsive-slides.pdf
```

</details>

---

<!-- curriculum:nav -->

[← 이전: HTML과 CSS 10강 · grid로 칸 나누기](../63-css-grid) · [커리큘럼](../README.md) · [다음: HTML과 CSS 12강 · CSS 정리와 마무리 →](../65-css-finish)

<!-- /curriculum:nav -->
