# HTML과 CSS 12강 · CSS 정리와 마무리

> 7강부터 11강까지 키운 프로필 페이지(`~/profile`)를 마무리해요. 화면은 거의 다 됐지만 `style.css`는 챕터마다 규칙을 아래에 덧붙여서 179줄이 됐고, 같은 선택자가 여러 곳에 흩어져 있어요. 오늘은 그 파일을 선택자마다 한 번씩만 남게 정리하고, 색과 크기를 CSS 변수로 모으고, 마우스를 올리면 반응하게 만들어요. 고치는 파일은 `style.css` 하나예요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/65-css-finish/css-finish-slides.html) · [PDF 받기](https://axroadmap.com/decks/65-css-finish/css-finish-slides.pdf) | [HTML과 CSS 11강 · 반응형 화면 만들기](../64-css-responsive) | [자바스크립트 1강 · 자바스크립트 시작하기](../66-js-values) |

<!-- /curriculum:top -->

## 학습 목표

- 같은 선택자가 파일 여러 곳에 있으면 아래에 적은 규칙이 이긴다는 것을 F12 Styles 탭의 줄 그어진 값으로 확인할 수 있어요.
- 흩어진 규칙을 화면 위에서 아래 순서(기본, 머리와 메뉴, 본문, 옆 칸과 바닥, 화면 폭)로 모으고, 정리한 뒤에도 화면이 그대로인지 확인할 수 있어요.
- `/* */` 주석으로 칸마다 번호와 이름을 붙일 수 있어요.
- `:root`에 `--이름: 값;`으로 변수를 만들고 `var(--이름)`으로 꺼내 쓸 수 있어요.
- `@media` 안에서 변수 값만 바꿔 넓은 화면의 간격을 한 번에 바꿀 수 있어요.
- `:hover`와 `transition`으로 메뉴와 카드가 마우스에 반응하게 만들 수 있어요.
- 오류 메시지 없이 화면만 이상한 함정 여섯 가지(변수 이름 오타, `var()` 빠짐, 변수를 적은 자리, `:hover` 앞 띄어쓰기, `transition` 자리, `@media` 자리)를 알아봐요.

## 시작하기 전에

- 11강에서 끝난 `~/profile` 폴더를 그대로 써요. VS Code로 폴더를 열고 `index.html`을 Live Preview(`http://127.0.0.1:3000/index.html`)로 띄워 둬요. 저장할 때 Prettier가 정리해요.
- 7강의 선택자(태그, `.class`, `#id`)와 "나중에 적은 규칙이 이긴다", 8강의 박스 모델, 9강의 flex, 10강의 grid, 11강의 `@media (width >= 600px)`와 `rem`을 배운 것으로 써요.
- 오늘은 `index.html`을 고치지 않아요. 4강에서 만든 시간표, 6강의 칸 태그, 7강에서 붙인 `class`를 그대로 써요.
- 앞 강의 파일이 없거나 다르면 [시작 파일](./start/)을 받아 `~/profile` 폴더에 덮어써요. 11강이 끝난 모양이에요. 슬라이드 화면에는 메뉴가 세 개인데, 내 페이지에는 6강에서 더한 "메시지 보내기"까지 네 개예요. 규칙은 똑같이 써요.
- 오늘 완성한 모양은 [examples/profile/style.css](examples/profile/style.css)예요. 두 번째 예제 카페 하루는 [examples/cafe-site/style.css](examples/cafe-site/style.css)예요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 들어가기 | 1~3 | 표지, 순서, `profile` 폴더의 `style.css` |
| 1 · 왜 필요한가와 큰 그림 | 4~7 | 7강의 제목 크기를 바꿔도 그대로인 장면, 179줄 안에 흩어진 선택자 지도, 7~12강이 쌓인 페이지, 변수 한 줄로 색이 같이 바뀌는 가장 작은 예제 |
| 2 · style.css 정리하기 | 8~11 | 화면 위에서 아래 순서의 다섯 칸, body 규칙 합치기, 정리 전후 화면 비교(다른 점 0개), 칸마다 주석 |
| 3 · CSS 변수 | 12~16 | 같은 값이 여러 줄에 있는 불편함, `:root`와 `--이름`과 `var()`, 쓰임으로 짓는 이름과 여섯 칸 번호, 두 줄로 바꾸는 테마(눌러 보기), `@media` 안에서 변수 바꾸기 |
| 4 · 마우스에 반응하기 | 17~20 | 메뉴의 `:hover`, 카드의 `:hover`, `transition`(실제 화면 색 변화), 참고로 읽기만 하는 중첩 |
| 5 · F12로 규칙 찾기 | 21~22 | 줄 그어진 값 읽기와 `style.css:줄 번호`, CSS가 안 먹을 때 찾는 네 단계 |
| 6 · 오류와 함정 | 23~28 | 변수 이름 오타, `var()` 없이 `--band`, header에 적은 변수, `nav a :hover`, `:hover`에만 적은 `transition`, 맨 위에 둔 `@media` |
| 7 · 실제 상황 | 29~33 | 시간표 선과 `border-collapse`, flex·grid·그냥 블록 고르기, 완성한 프로필, 카페 하루, 새 페이지 틀 |
| 정리 | 34~36 | 막힐 때 표, 7~12강 한 장 정리, 한 장 요약 |

## 핵심 개념

```
/* 1. 변수: 색과 크기를 한곳에 */      :root { --main: ...; }
/* 2. 기본: 모든 태그와 body */          *, body, img, h2
/* 3. 머리와 메뉴 */                     header, h1, .hello, nav
/* 4. 본문 */                            main, section, .intro, .cards, article, table
/* 5. 옆 칸과 바닥 */                    aside, footer
/* 6. 화면 폭 (11강): 항상 맨 아래 */      @media (width >= 600px), @media (width >= 900px)
```

- 같은 선택자, 같은 속성이 두 번 나오면 아래에 적은 값이 이겨요. 위에서 고쳐도 화면이 안 바뀌면 F12 Styles 탭에서 줄이 그어진 값을 찾아요. 줄 그어진 값은 지금 창 폭에서 다른 규칙에 진 값이에요.
- 지워도 되는 값은 창 폭 390에서 찾아요. 390에서는 `@media`가 모두 꺼져 있어서, 줄이 그어졌다면 기본 규칙끼리 겨뤄 진 값이에요. 넓은 창에서는 `@media`에 진 휴대폰용 값에도 줄이 그어져요. 그 값은 남겨요.
- 정리는 화면을 바꾸는 일이 아니에요. 정리한 뒤에는 창 폭 390, 700, 1280에서 화면이 그대로인지 꼭 확인해요.
- 변수는 `:root` 안에 `--이름: 값;`으로 만들고 `var(--이름)`으로 꺼내요. 이름은 빼기 두 개로 시작하고, 대소문자를 가려요.
- `var(--bnad)`처럼 없는 변수를 적으면 그 줄이 이긴 채로 값만 비어요. 위에 적은 색으로 돌아가지 않고 투명이나 부모의 글자색이 돼요. `var()`를 빼먹고 `--band`만 적으면 그 줄이 통째로 버려져서 위에 적은 색이 남아요.
- 변수 이름은 값이 아니라 쓰임으로 지어요. `--blue`보다 `--main`, `--size`보다 `--radius`와 `--gap`이에요.
- 변수는 적은 태그와 그 안쪽 태그만 봐요. 모두가 쓰는 변수는 `:root`(맨 바깥 `html`)에 적어요.
- `@media` 안에서 `:root`의 변수 값만 바꾸면 그 변수를 쓰는 곳이 모두 바뀌어요.
- `선택자:hover`는 마우스가 올라가 있는 동안만 먹어요. `:` 앞을 띄우면 뜻이 달라져요.
- `transition: background-color 0.2s;`는 원래 규칙에 적어요. `:hover`에만 적으면 뗄 때 툭 바뀌어요.
- `@media`는 늘 파일 맨 아래에 둬요. 위에 두면 아래 기본 규칙이 덮어써요.

## 실습

과제: 11강까지 만든 `~/profile/style.css`를 정리하고, 변수와 마우스 반응을 더해요. 한 번호가 끝날 때마다 저장하고, 화면이 그대로인지(1~2번) 또는 어떻게 바뀌는지(3~6번) 봐요.

1. F12를 열고 제목(`김하늘`)을 오른쪽 클릭해서 검사를 눌러요. Styles 탭에서 `font-size`에 줄이 그어진 `h1` 규칙과 오른쪽의 `style.css:줄 번호`를 찾아요.

2. 파일을 여섯 칸으로 정리해요. 뺄 값 찾기, 새 파일 만들기, 옮기고 견주기 순서예요.

   먼저 뺄 값을 찾아요. F5로 연 Chrome에서 F12 기기 툴바(11강)를 켜고 폭을 390으로 맞춘 뒤, 줄이 그어진 값을 적어 둬요. 11강까지 그대로 따라 했다면 아래 여섯 개예요. 폭 390, 700, 1280의 화면도 캡처해 두면 나중에 견주기 쉬워요.

   | 선택자 | 빼는 값 | 이긴 값 |
   | --- | --- | --- |
   | `body` | `margin: 0;` | `margin: 0 auto;` |
   | `h1` | `font-size: 44px;` | `font-size: 2.5rem;` |
   | `.hello` | `font-size: 22px;` | `font-size: 1.25rem;` |
   | `h2` | `font-size: 30px;` | `font-size: 1.75rem;` |
   | `article` | `margin-bottom: 16px;` | `.cards article`의 `margin-bottom: 0;` |
   | `footer` | `color: #6a7180;` | `color: #ffffff;` |

   `article`의 `margin-bottom`을 빼면 `.cards article { margin-bottom: 0; }` 규칙도 필요 없어요. 같이 빼요.

   넓은 창에서 줄이 그어진 값을 찾아 빼면 안 돼요. 폭 1280에서는 `.cards`의 `grid-template-columns: 1fr;`과 `body`의 칸 설정에도 줄이 그어져요. `@media (width >= 900px)`에 졌을 뿐, 휴대폰에서는 쓰이는 값이에요. 이 값까지 빼면 1280 화면은 그대로인데 390과 700에서는 바닥 띠가 본문을 덮어요.

   이제 새 파일을 만들어요. VS Code 탐색기에서 지금 `style.css`의 이름을 `style-old.css`로 바꾸고, `style.css`를 새로 만들어 아래 틀을 적어요. `index.html`은 `style.css`를 읽으니 고치지 않아도 새 파일이 연결돼요. 저장하면 꾸밈이 거의 사라진 화면이 나와요. 새 파일을 읽었다는 뜻이에요.

   ```css
   /* 1. 변수: 색과 크기를 한곳에 */
   :root {
     --main: #2459c9;
     --text: #1d2330;
     --gap: 24px;
   }
   /* 2. 기본: 모든 태그와 body */
   * {
     box-sizing: border-box;
   }
   /* 3. 머리와 메뉴 */
   /* 4. 본문 */
   /* 5. 옆 칸과 바닥 */
   /* 6. 화면 폭: 항상 맨 아래 */
   @media (width >= 600px) {
   }
   @media (width >= 900px) {
   }
   ```

   `style-old.css`의 규칙을 칸에 맞게 옮겨요. 같은 선택자는 한 규칙으로 합치고, 적어 둔 값은 빼요. `@media` 두 개는 6번 칸에 그대로 둬요.

   다 옮기면 저장하고 새로 고침한 뒤, 폭을 390, 700, 1280으로 바꿔 가며 세 화면이 정리하기 전과 같은지 봐요. 다른 곳이 있으면 F12로 그 태그를 골라 Styles에 없는 규칙을 `style-old.css`에서 찾아 옮겨요. 세 폭이 모두 같으면 `style-old.css`를 지워요.

3. 여러 번 나오는 색과 크기를 `:root`의 변수로 바꿔요. 완성한 파일은 색 일곱 개와 크기 두 개를 써요.

   ```css
   :root {
     --main: #2459c9;
     --band: #e5ecfa;
     --text: #1d2330;
     --sub: #4a5262;
     --line: #c9ced8;
     --bg: #f6f5f1;
     --dark: #3f5873;
     --radius: 16px;
     --gap: 24px;
   }
   h1 {
     color: var(--main);
     font-size: 2.5rem;
   }
   ```

   `24px`은 여섯 곳에 있는데 다섯 곳만 `var(--gap)`으로 바꿔요. `body`의 `gap`, `header`와 `main`과 `footer`의 `padding`, `.intro`의 `gap`이에요. `nav ul`의 `gap`은 메뉴 글자 사이라서 `24px` 그대로 둬요. 같이 묶으면 4번에서 메뉴 사이도 32px로 벌어져요.

   `--main`을 `#1f8a4c`, `--band`를 `#e6f4ec`로 바꿔 저장하면 페이지가 초록으로 바뀌어요. 확인한 뒤 원래 값으로 돌려요.

4. 넓은 화면에서만 간격을 키워요. 6번 칸의 `@media (width >= 900px)` 안에 적어요. F5로 연 Chrome 창을 900px보다 넓게 두고 봐요. 편집기 옆 미리보기처럼 좁은 창에서는 바뀌는 게 없어요.

   ```css
   @media (width >= 900px) {
     :root {
       --gap: 32px;
     }
   }
   ```

5. 메뉴와 카드가 마우스에 반응하게 만들어요. 링크 양옆에 여백이 14px씩 생기니 `nav ul`의 `gap`은 `24px`에서 `8px`로 줄여요. 그대로 두면 메뉴 사이가 너무 벌어져요.

   ```css
   nav ul {
     display: flex;
     gap: 8px;
     list-style: none;
     margin: 0;
     padding: 0;
   }
   nav a {
     display: block;
     padding: 4px 14px;
     border-radius: 8px;
     color: var(--main);
     text-decoration: none;
     transition: background-color 0.2s;
   }
   nav a:hover {
     background-color: var(--main);
     color: #ffffff;
   }
   article {
     border: 2px solid var(--line);
     border-radius: 12px;
     background-color: #ffffff;
     padding: 16px 20px;
     transition: border-color 0.2s;
   }
   article:hover {
     border-color: var(--main);
   }
   ```

6. 시간표에 선을 넣어요. 4번 칸에 적어요.

   ```css
   table {
     border-collapse: collapse;
   }
   th,
   td {
     border: 1px solid var(--line);
     padding: 6px 12px;
   }
   ```

완성한 파일 전체는 [examples/profile/style.css](examples/profile/style.css)(161줄)이고, 같은 여섯 칸으로 만든 카페 하루는 [examples/cafe-site/style.css](examples/cafe-site/style.css)예요.

## 명령어 요약

| 문법 | 하는 일 |
| --- | --- |
| `/* 설명 */` | 주석. VS Code에서 줄을 고르고 `Ctrl+/`(Mac `Cmd+/`) |
| `:root { --main: #2459c9; }` | 모든 태그가 쓰는 변수 만들기 |
| `color: var(--main);` | 변수 꺼내 쓰기 |
| `nav a:hover { }` | 마우스가 올라가 있는 동안만 먹는 규칙 |
| `transition: background-color 0.2s;` | 바뀌는 색을 0.2초에 걸쳐 천천히 |
| `border-collapse: collapse;` | 표의 이웃 칸 선을 하나로 |
| `@media (width >= 900px) { :root { --gap: 32px; } }` | 넓은 화면에서 변수 값만 바꾸기 |

## 문제 해결

| 이렇게 보이면 | 원인 | 해결 |
| --- | --- | --- |
| 고쳤는데 화면이 그대로예요 | 아래에 같은 선택자가 또 있어요 | F12 Styles에서 줄 그어진 값을 찾고, 이긴 규칙의 줄 번호로 가서 고쳐요 |
| 변수 색이 안 나와요(F12에서 이름이 회색) | `var(--bnad)`처럼 변수 이름이 틀렸어요 | `:root`에 적은 이름과 똑같이 적어요 |
| 변수 색이 안 나와요(F12에 ⚠와 줄) | `background-color: --band;`처럼 `var()`가 없어요 | `var(--band)`로 감싸요 |
| 한 곳에서만 변수가 안 먹어요 | 변수를 `:root`가 아닌 `header`에 적었어요 | 모두가 쓰는 변수는 `:root`에 적어요 |
| 마우스를 올려도 그대로예요 | `nav a :hover`처럼 `:` 앞을 띄웠어요 | `nav a:hover`로 붙여 써요 |
| 뗄 때만 툭 바뀌어요 | `transition`이 `:hover` 규칙 안에만 있어요 | `transition`을 원래 규칙(`nav a`)으로 옮겨요 |
| 넓은 화면인데 카드가 한 줄에 하나예요 | `@media`가 기본 규칙보다 위에 있어요 | `@media`를 파일 맨 아래로 옮겨요 |
| 표 선이 두 겹이에요 | `table`에 `border-collapse`가 없어요 | `table { border-collapse: collapse; }`를 더해요 |

## 강사용

<details>
<summary>파일 구조와 다시 만드는 법</summary>

```
start/             11강이 끝난 모양(index.html, style.css, 메뉴에 이어진 페이지들, 그림)
slides/
  deck.json        슬라이드 순서와 파트 구분
  *.html           한 장에 한 파일 (1920×1080, 발표자 노트는 <aside>)
examples/
  profile/         완성한 프로필 (index.html은 11강 끝 모양 그대로, style.css = stages/s4.css)
  cafe-site/       완성한 카페 하루 (같은 여섯 칸, 변수 값만 달라요)
tools/
  gen.py           이 챕터의 장 생성
  stages/          s0 = 11강 끝(179줄), s1 = 정리(125줄), s2 = 변수, s3 = 마우스 반응, s4 = 완성(161줄)
  samples/         함정 장에 쓴 한 줄만 바꾼 CSS (shots.js가 만들어요)
  shots.js         Chromium 캡처, 상자 위치, F12 Styles 규칙과 줄 번호, transition 색 변화
  out/             캡처와 boxes.json, shots.json
css-finish-slides.html   배포용 HTML
css-finish-slides.pdf    슬라이드 PDF
```

- 브라우저 화면은 `127.0.0.1:3000`에서 연 실제 Chromium(Playwright 1.63.0) 캡처이고, 리눅스에서 찍어서 나눔고딕으로 보여요. VS Code 편집기와 F12 Styles 칸은 슬라이드에 직접 그렸고, Styles 칸의 규칙과 줄 번호, 줄 그어진 값은 개발자 도구 프로토콜로 실제로 읽은 값이에요.
- 정리 전후(s0와 s1)와 중첩(참고 장) 비교는 두 화면을 픽셀 단위로 비교한 결과이고, 둘 다 다른 점이 0개예요.
- `transition` 장의 색 칸은 마우스를 올리고 뗀 뒤 실제 화면에서 읽은 배경색이에요(칸 하나가 화면 한 장면).
- 15장(두 줄로 바꾸는 테마)은 가운데 막대를 끄는 눌러 보기 장이에요. PDF에는 막대가 놓인 처음 화면이 들어가요.
- 중첩(20장)은 MDN에서 2026년 6월부터 Baseline(널리 지원)으로 분류된 기능이라 읽기만 하는 참고 장으로 뒀어요.
- `s0.css`는 11강의 실제 끝 CSS(`64-css-responsive/examples/profile/style.css`)예요. 7~11강의 끝 모양이 바뀌면 `tools/stages/s0.css`를 바꾸고, `s1`부터 `s4`까지와 `examples/`를 같은 규칙으로 맞춘 뒤 `node tools/shots.js`를 다시 쳐요.
- Prettier 3.10.3으로 정리한 모양이에요. Node.js v22.23.5에서 만들었어요.

검사, HTML, PDF를 만드는 공용 도구(`check.js`, `build_player.js`, `export.js`)는 맨 위 [tools/](../tools)에 한 벌만 있어요. 명령은 이 폴더에서 쳐요.

```bash
node tools/shots.js
python3 tools/gen.py slides
node ../tools/check.js slides shots
node ../tools/build_player.js slides css-finish-slides.html
node ../tools/export.js slides css-finish-slides.pdf
```

</details>

---

<!-- curriculum:nav -->

[← 이전: HTML과 CSS 11강 · 반응형 화면 만들기](../64-css-responsive) · [커리큘럼](../README.md) · [다음: 자바스크립트 1강 · 자바스크립트 시작하기 →](../66-js-values)

<!-- /curriculum:nav -->
