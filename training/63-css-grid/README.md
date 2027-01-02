# HTML과 CSS 10강 · grid로 칸 나누기

> 9강에서 flex로 공부 일기 카드를 한 줄에 놓았어요. 카드를 다섯 장으로 늘리고 줄을 바꾸게 하면 flex는 줄마다 따로 나눠서 아래 줄만 넓어지고, aside를 본문 옆에 세우려면 감싸는 `div`가 하나 더 필요해요. 부모에 `display: grid`를 걸어 가로줄과 세로줄을 긋고, 카드 격자와 프로필 페이지 전체 틀(머리, 본문, 옆 칸, 바닥)을 만들어요. `index.html`은 두 번만 고치고 나머지는 `style.css`에 써요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/63-css-grid/css-grid-slides.html) · [PDF 받기](https://axroadmap.com/decks/63-css-grid/css-grid-slides.pdf) | [HTML과 CSS 9강 · flex로 가로 배치하기](../62-css-flex) | [HTML과 CSS 11강 · 반응형 화면 만들기](../64-css-responsive) |

<!-- /curriculum:top -->

## 학습 목표

- `display: grid`는 부모에 쓰고, 부모 바로 아래 자식만 칸에 들어간다는 것을 설명할 수 있어요.
- 판(컨테이너), 선, 트랙(열과 행), 칸, 영역, 간격을 그림에서 가리킬 수 있어요.
- `grid-template-columns`에 px, `fr`, `repeat()`를 써서 열을 나누고, `gap`과 같이 쓸 때 %보다 `fr`이 맞는 까닭을 말할 수 있어요.
- 행은 자식 수에 맞춰 저절로 생기고, 높이를 정할 때만 `grid-template-rows`를 쓴다는 것을 알아요.
- `grid-column: span 2`와 선 번호(`1 / -1`, `2 / 4`)로 칸 여러 개를 차지할 수 있어요.
- `grid-template-areas`와 `grid-area`로 페이지 틀을 글자 그림처럼 그릴 수 있어요.
- 오류 메시지 없이 화면만 이상한 함정 여섯 가지를 F12의 grid 배지로 찾아 고칠 수 있어요.

## 시작하기 전에

- 1강의 `~/profile` 폴더, Live Preview(`http://127.0.0.1:3000/index.html`), Prettier(저장할 때 정리)를 그대로 써요.
- 9강이 끝난 `style.css`와 `index.html`을 이어서 써요. 앞 강의 파일이 없거나 다르면 [시작 파일](./start/)을 받아 `~/profile` 폴더에 덮어써요.
- 오늘 완성한 모양은 [examples/profile](examples/profile)이에요. 슬라이드 화면에는 메뉴가 세 개인데, 내 페이지에는 6강에서 더한 "메시지 보내기"까지 네 개예요. 규칙은 똑같이 써요.
- 4강의 표와 `colspan`, 6강의 `header` `main` `aside` `footer`, 7강의 `.class` 선택자, 8강의 `max-width`와 `margin: 0 auto`, 9강의 `display: flex`와 `gap`을 그대로 써요.
- 연습용 짧은 페이지(`practice.html`)의 화면은 [tools/samples](tools/samples)에 있어요. 따라 치고 싶으면 `~/practice/practice.html`을 만들어 같은 코드를 넣고 Live Preview로 열어요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 들어가기 | 1~3 | 표지, 순서, profile 폴더와 오늘 고칠 파일 |
| 1 · 왜 필요한가와 큰 그림 | 4~6 | 다섯 장이 되면 아래 줄만 넓어지는 카드, 본문 옆에 놓고 싶은 aside, grid의 부품 이름 |
| 2 · 열 나누기 | 7~13 | `display: grid`만 쓴 화면, px 열, `fr`, `gap`, `repeat()`, %와 `fr` 비교, 저절로 생기는 행과 `grid-template-rows` |
| 3 · 칸 여러 개와 영역 | 14~18 | F12의 grid 배지, `span 2`, 선 번호, `grid-template-areas`, `grid-area`와 `.` 빈칸 |
| 4 · 앞에서 배운 것과 비교 | 19~20 | 9강 flex와 grid, 4강 표, 8강 가운데 놓기, 9강 `gap`과 `flex: 1` |
| 5 · 오류와 함정 | 21~26 | 자식에 건 grid, main 안의 aside, 틀린 areas 모양, 이름 오타, 길게 늘어나는 aside, 남은 width |
| 6 · 실제 상황 | 27~29 | 공부 일기 카드 다섯 장, 프로필 페이지 틀(눌러 보기), 카페 하루 메뉴판의 오늘의 추천 |
| 정리 | 30~32 | 막힐 때, 속성 정리, 한 장 요약 |

## 핵심 개념

```mermaid
block-beta
    columns 3
    A["선 1과 2 사이"] B["선 2와 3 사이"] C["선 3과 4 사이"]
    D["칸"] E["영역 (칸 두 개)"]:2
    F["칸"] G["칸"] H["칸"]
    class E hot
    class A,B,C off
```

맨 윗줄은 세로선 번호예요. 오른쪽 끝 선은 -1로도 불러요.

- 부모(`display: grid`): 선을 긋는 규칙을 여기에 써요.
- 트랙: 선 두 개 사이의 한 줄이에요. 열과 행이 모두 트랙이에요.
- `gap`: 트랙과 트랙 사이의 빈 자리예요.

- `display: grid`는 칸에 넣을 것들의 바로 위 부모에 써요. 자식에 쓰면 자식 하나하나의 안쪽이 나뉘어요. 안에 글자만 있으면 화면이 그대로이고, 제목과 글처럼 태그가 있으면 그 태그들이 칸으로 갈라져요.
- 열은 `grid-template-columns`에 너비를 띄어 적어요. 값 개수가 열 개수예요. 자식은 왼쪽 위 칸부터 차례로 채우고 넘치면 다음 행으로 내려가요.
- `fr`은 고정 너비와 `gap`을 먼저 빼고 남은 자리를 몫으로 나눠요. `33.3%`처럼 %로 나누면 간격이 그 위에 더해져서 판 밖으로 나가요.
- `repeat(3, 1fr)`은 `1fr 1fr 1fr`과 같아요.
- 행은 자식 수에 맞춰 저절로 생기고 높이는 내용만큼이에요. 높이를 정해야 할 때만 `grid-template-rows`를 써요.
- `grid-column: span 2`는 칸 두 개를 차지해요. `grid-column: 1 / -1`은 첫 선부터 마지막 선까지 한 줄을 통째로 써요.
- `grid-template-areas`는 따옴표 한 줄이 행 하나, 낱말 하나가 칸 하나예요. 같은 이름을 이어 쓰면 칸이 합쳐지고 `.`은 빈칸이에요. 자식은 `grid-area: 이름`으로 들어가요.
- 칸 안의 자식은 기본으로 행 높이만큼 늘어나요. 내용만큼만 높게 하려면 `align-self: start`를 줘요.
- flex는 한 줄씩, grid는 행과 열을 같이 봐요. 페이지 틀은 grid로 짜고 그 안의 메뉴 줄은 9강의 flex를 그대로 둬요.

## 실습

과제: 9강까지 만든 `~/profile`의 공부 일기 카드를 다섯 장으로 늘려 같은 칸에 맞추고, 페이지 전체를 머리, 본문, 옆 칸, 바닥으로 나눠요. 규칙을 하나 더할 때마다 저장하고 화면이 어떻게 바뀌는지 봐요.

오늘은 900px보다 넓은 창에서 봐요. 1강의 `launch.json`으로 F5를 눌러 Chrome 창을 열고 넓게 펼쳐 두면 돼요. 편집기 옆의 Live Preview는 좁아서 옆 칸 260px을 빼고 나면 카드 칸이 찌그러지고, 더 좁으면 옆으로 밀려요. 좁은 화면에 맞추는 법은 11강에서 배워요.

1. `index.html`의 공부 일기에 카드 두 장을 더해요. 오늘 HTML을 고치는 첫 번째 자리예요.

   ```html
   <article>
     <h3>여백과 테두리</h3>
     <p>padding과 margin으로 카드를 만들었어요.</p>
   </article>
   <article>
     <h3>메뉴를 가로로</h3>
     <p>flex로 메뉴를 한 줄에 놓았어요.</p>
   </article>
   ```

   저장하면 아직 flex라서 다섯 장이 한 줄에 좁게 서요.

2. `style.css`의 `.cards` 규칙에서 flex를 grid로 바꾸고, `.cards article`의 `flex: 1`은 지워요.

   ```css
   .cards {
     display: grid;
     grid-template-columns: repeat(3, 1fr);
     gap: 16px;
   }
   .cards article {
     margin-bottom: 0;
   }
   ```

3. F12를 누르고 Elements에서 `<div class="cards">` 옆의 `grid` 배지를 눌러 봐요. 판의 점선과 선 번호, 간격이 그려져요.

4. `index.html`에서 `aside`를 `main` 밖으로 꺼내 `</main>` 다음에 둬요. 오늘 HTML을 고치는 두 번째 자리예요. body의 바로 아래 자식이어야 칸에 들어가요.

5. `style.css` 맨 아래에 페이지 틀을 더해요. 8강에서 `header, main, footer`에 하나하나 준 `max-width: 720px; margin: 0 auto;`는 지우고 body에 한 번만 줘요.

   ```css
   body {
     display: grid;
     grid-template-columns: 1fr 260px;
     grid-template-areas:
       "header header"
       "main aside"
       "footer footer";
     gap: 24px;
     max-width: 1080px;
     margin: 0 auto;
   }
   header {
     grid-area: header;
   }
   main {
     grid-area: main;
   }
   aside {
     grid-area: aside;
     align-self: start;
   }
   footer {
     grid-area: footer;
   }
   ```

완성한 모양은 [examples/profile](examples/profile)이에요. 단계마다 화면이 어떻게 바뀌는지는 [tools/stages](tools/stages)의 `s0.css`부터 `s4.css`를 같은 순서로 열어 보면 돼요. 카페 하루(메뉴판 `repeat(3, 1fr)`과 오늘의 추천 `span 2`, 같은 페이지 틀)는 [examples/cafe-site](examples/cafe-site)에 있어요.

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `display: grid;` | 부모에 써요. 바로 아래 자식이 칸에 들어가요 |
| `grid-template-columns: repeat(3, 1fr);` | 같은 너비 열 셋 |
| `grid-template-columns: 1fr 260px;` | 260px를 빼고 남은 자리를 첫 열에 |
| `grid-template-rows: 140px 60px;` | 행 높이를 정해요 |
| `gap: 16px;` | 칸과 칸 사이에만 간격 |
| `grid-column: span 2;` | 칸 두 개를 차지해요 |
| `grid-column: 1 / -1;` | 한 줄을 통째로 |
| `grid-template-areas: "header header";` | 칸에 이름을 붙여 틀을 그려요 |
| `grid-area: header;` | 이름 붙인 영역에 들어가요 |
| `align-self: start;` | 행 높이만큼 늘어나지 않게 |

## 문제 해결

모두 오류 메시지가 없고 화면만 이상한 경우예요. F12 Elements의 `grid` 배지와 Computed 탭으로 확인해요.

| 증상 | 원인 | 해결 |
| --- | --- | --- |
| `display: grid`를 줬는데 그대로예요 | 열을 안 나눴거나 자식에 줬어요 | 부모에 `grid-template-columns` |
| 카드 안 제목과 글이 옆으로 갈라져요 | grid를 `.cards`가 아니라 `.cards article`에 줬어요 | 부모인 `.cards`로 옮겨요 |
| aside가 옆 칸으로 안 가요 | `main` 안에 있는 손자예요 | `</main>` 다음으로 꺼내요 |
| areas가 통째로 안 먹어요 | 행마다 낱말 수가 다르거나 모양이 네모가 아니에요 | 행마다 같은 수, 같은 이름은 네모 모양으로 |
| 맨 아래에 새 칸이 생겨요 | `grid-area` 이름 오타예요 | areas의 낱말과 맞춰요 |
| aside가 길게 늘어나요 | 칸 높이만큼 늘어나는 기본값이에요 | `align-self: start;` |
| `span 2`를 줘도 카드가 좁아요 | 자식에 `width`가 남았어요 | `width`를 지워요 |
| 가로 스크롤이 생겨요 | %와 `gap`을 같이 썼어요 | % 대신 `fr` |
| 좁은 창에서 카드 너비가 서로 달라지고 옆으로 밀려요 | 옆 칸 260px을 빼면 본문이 좁아서 카드가 더 줄지 못해요 | 900px보다 넓은 창에서 봐요. 좁은 화면은 11강에서 맞춰요 |

## 강사용

<details>
<summary>파일 구조와 다시 만드는 법</summary>

```
start/           9강이 끝난 모양(index.html, style.css, 메뉴에 이어진 페이지들, 그림)
examples/
  profile/       오늘 완성한 프로필 페이지 (index.html은 9강에 공부 일기 카드 두 장을 더하고 aside를 main 밖으로 꺼냈어요)
  cafe-site/     카페 하루, 메뉴판 grid와 오늘의 추천(.pick), 같은 페이지 틀
slides/
  deck.json      슬라이드 순서와 파트 구분
  *.html         한 장에 한 파일 (1920×1080, 발표자 노트는 <aside>)
tools/
  gen.py         이 챕터의 장 생성
  stages/        단계별 파일 (s0 = 9강 끝 CSS, p62 = 9강 끝 HTML, p5 = 카드 다섯 장, s1~s4 = 단계, c0 = 카페 9강 끝, c1 c2 = 카드 width가 남은 grid)
  samples/       열, fr, gap, span, 선 번호, areas 같은 짧은 연습 페이지 (make_samples.py가 만들어요)
  shots.js       Chromium 캡처, F12 grid 표시, 상자 위치와 계산된 값
  out/           캡처와 boxes.json, shots.log
css-grid-slides.html   배포용 HTML
css-grid-slides.pdf    슬라이드 PDF
```

- 브라우저 화면은 `127.0.0.1:3000`에서 연 실제 Chromium 캡처이고, 리눅스에서 찍어서 한글이 리눅스 글꼴로 보여요. 213px, 443px, 907px처럼 장에 적은 폭은 브라우저가 계산한 값이에요.
- 보라 점선과 선 번호는 Chromium의 개발자 도구 grid 표시(DevTools 프로토콜 `Overlay.setShowGridOverlays`)를 켜고 찍은 실제 화면이에요. F12 Elements 칸은 크롬 화면을 보고 그린 그림이에요.
- 큰 그림과 표지의 칸 그림은 슬라이드 안에 직접 그렸어요.
- 속성과 기본값은 2026-12 MDN "Basic concepts of grid layout", "Grid template areas", `grid-template-columns` 문서와 맞췄어요. `auto-fit` `minmax()`와 미디어 쿼리는 11강(화면 크기 맞추기)에서 다뤄요. `grid-auto-flow` `dense`, `justify-items` `place-items`, 이름 붙인 선, 서브그리드, masonry(grid-lanes)는 다루지 않아요.
- 28장(프로필 전후)은 가운데 막대를 끄는 눌러 보기 장이에요. PDF에는 막대가 가운데 놓인 처음 화면이 들어가요.
- 11강은 이 챕터의 끝 모양(`examples/profile`, `examples/cafe-site`)에서 시작해요.

검사, HTML, PDF를 만드는 공용 도구(`check.js`, `boxcheck.js`, `build_player.js`, `export.js`)는 맨 위 [tools/](../tools)에 한 벌만 있어요. 명령은 이 폴더에서 쳐요.

```bash
python3 tools/make_samples.py
node tools/shots.js tools/out
python3 tools/gen.py slides
node ../tools/check.js slides shots
node ../tools/boxcheck.js slides
node ../tools/build_player.js slides css-grid-slides.html
node ../tools/export.js slides css-grid-slides.pdf
```

</details>

---

<!-- curriculum:nav -->

[← 이전: HTML과 CSS 9강 · flex로 가로 배치하기](../62-css-flex) · [커리큘럼](../README.md) · [다음: HTML과 CSS 11강 · 반응형 화면 만들기 →](../64-css-responsive)

<!-- /curriculum:nav -->
