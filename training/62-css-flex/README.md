# HTML과 CSS 9강 · flex로 가로 배치하기

> 8강에서 가운데 칼럼으로 다듬은 프로필 페이지(`~/profile`)는 메뉴가 점 찍힌 세로 목록이고, 공부 일기 카드도 아래로만 쌓여요. 부모 상자에 `display: flex` 한 줄을 써서 자식 상자들을 가로 한 줄로 세우고, 메뉴 줄, 사진 옆 글, 같은 폭 카드 세 장을 만들어요. `index.html`에는 묶는 `div` 두 개만 더하고 나머지는 `style.css`에 써요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/62-css-flex/css-flex-slides.html) · [PDF 받기](https://axroadmap.com/decks/62-css-flex/css-flex-slides.pdf) | [HTML과 CSS 8강 · 박스 모델: 여백과 테두리](../61-css-box-model) | [HTML과 CSS 10강 · grid로 칸 나누기](../63-css-grid) |

<!-- /curriculum:top -->

## 학습 목표

- `display: flex`는 부모에 쓰고, 부모 바로 안의 자식들이 줄을 선다는 것을 설명할 수 있어요.
- 주축(줄 서는 방향)과 교차축(직각 방향)을 그림으로 가리키고, 기본값 세 가지(`flex-start`, `nowrap`, `stretch`)를 말할 수 있어요.
- `gap`, `justify-content`, `align-items`로 간격과 위치를 정할 수 있어요.
- `flex-direction: column`과 `flex-wrap: wrap`이 언제 필요한지 고를 수 있어요.
- 자식마다 `flex: 1`을 줘서 부모 폭을 똑같이 나눌 수 있어요.
- 화면만 이상하고 오류 메시지가 없는 문제 네 가지(자식에 건 flex, 높이 없는 부모의 세로 가운데, 속성 이름 오타, column에서 `justify-content`)를 알아봐요.

## 시작하기 전에

- 1강의 `~/profile` 폴더, Live Preview(`http://127.0.0.1:3000/index.html`), Prettier(저장할 때 정리)를 그대로 써요.
- 8강이 끝난 `index.html`과 `style.css`를 이어서 써요. 앞 강의 파일이 없거나 다르면 [시작 파일](./start/)을 받아 `~/profile` 폴더에 덮어써요.
- 오늘 완성한 모양은 [examples/profile](examples/profile)이에요. 슬라이드 화면에는 메뉴가 세 개인데, 내 페이지에는 6강에서 더한 "메시지 보내기"까지 네 개예요. 규칙은 똑같이 써요.
- 4강에서 메뉴를 `ul`과 `li`로 바꿔 둔 모양, 6강의 `div`(뜻 없는 상자), 7강의 `.class` 선택자와 띄어 쓴 선택자(`nav a`), 8강의 `margin`과 `padding`을 그대로 써요.
- 연습용 짧은 페이지(`flex.html`)의 화면은 [tools/samples](tools/samples)에 있어요. 따라 치고 싶으면 `~/practice/flex.html`을 만들어 같은 코드를 넣고 Live Preview로 열어요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 들어가기 | 1~3 | 표지, 순서, `index.html`에 묶음 `div` 두 개 더하기 |
| 1 · 왜 필요한가와 큰 그림 | 4~6 | 200px로 줄여도 아래로 쌓이는 카드, 부모와 자식과 두 축, 가장 작은 예제 |
| 2 · 부모가 정하는 것 | 7~12 | 기본값 세 가지, `gap`, `justify-content`, `align-items`, `flex-direction`, `flex-wrap` |
| 3 · 자식에 거는 것 | 13~14 | `flex: 1`, 부모에 쓰는 속성과 자식에 쓰는 속성 |
| 4 · 프로필에 적용하기 | 15~21 | 메뉴 줄, 사진 옆 글, 같은 폭 카드, 8강과 전후 비교(눌러 보기), F12의 flex 배지 |
| 5 · 8강과 비교와 자주 하는 실수 | 22~26 | 블록 쌓기와 flex 비교표, 자식에 건 flex, 세로 가운데, 이름 오타, column의 가로 가운데 |
| 6 · 실제 상황 | 27~29 | 카페 하루 머리말, 줄 바꾸는 메뉴판, 첫 화면 전후 비교(눌러 보기) |
| 정리 | 30~32 | 막힐 때, 속성 정리, 한 장 요약 |

## 핵심 개념

```mermaid
flowchart LR
    subgraph P["부모 (display: flex) · 줄 세우는 규칙을 여기에 써요"]
        A["자식"] -->|"주축"| B["자식"] -->|"기본 가로"| C["자식"]
    end
```

자식은 주축을 따라 한 줄로 서요. 교차축은 주축과 직각이에요(기본 세로).

- `display: flex`는 줄 세울 것들의 바로 위 부모에 써요. 자식에 쓰면 그 자식 안의 것들만 줄을 서요. 카드에 쓰면 카드끼리가 아니라 카드 안의 제목과 글이 옆으로 갈라져요.
- flex만 쓰면 기본값 세 가지가 들어가요. 주축 앞부터(`justify-content: flex-start`), 한 줄 지키기(`flex-wrap: nowrap`), 교차축으로 늘리기(`align-items: stretch`)예요.
- `gap`은 자식과 자식 사이에만 간격을 줘요. 8강처럼 자식마다 `margin`을 주면 마지막 자식 뒤에도 여백이 남아요.
- `justify-content`는 주축에서 어디에 모을지(`flex-start`, `center`, `space-between`, `flex-end`), `align-items`는 교차축에서 어디에 맞출지(`stretch`, `flex-start`, `center`) 정해요.
- `flex-direction: column`이면 주축이 세로가 돼요. 그래서 `justify-content`가 세로, `align-items`가 가로를 맡아요.
- 기본은 자리가 모자라면 자식을 줄여서 한 줄에 넣어요. 카드처럼 크기를 지켜야 하면 `flex-wrap: wrap`으로 다음 줄로 보내요.
- 자식마다 `flex: 1`을 주면 내용 폭은 잊고 0에서 시작해 부모 폭을 똑같이 나눠 가져요. 같은 폭 카드를 만들 때 써요. 한 자식에만 주면 그 자식이 남는 자리를 다 가져요.
- 메뉴의 `ul`에 flex를 걸어도 글머리 점과 목록 기본 여백은 남아요. `list-style: none`, `margin: 0`, `padding: 0`으로 모양만 지우고 `ul`과 `li`는 그대로 둬요.

## 실습

과제: 8강까지 만든 `~/profile`의 메뉴를 한 줄로, 소개의 사진과 글을 옆으로, 공부 일기 카드 세 장을 같은 폭 한 줄로 만들어요. 규칙을 하나 더할 때마다 저장하고 Live Preview 화면이 어떻게 바뀌는지 봐요.

1. `index.html`에서 소개의 사진과 글을 `div class="intro"`로, 공부 일기 `article`들을 `div class="cards"`로 감싸요. 공부 일기에는 글이 하나뿐이니 `article` 두 개를 더 써서 세 개로 만들어요.

   ```html
   <div class="intro">
     <img src="images/me.png" alt="김하늘 얼굴 그림" width="200" />
     <p>터미널부터 시작해서 파이썬과 SQL을 배우고 있어요.</p>
   </div>
   ```

   ```html
   <div class="cards">
     <article>
       <h3>처음 만든 웹 페이지</h3>
       <p>오늘 HTML로 내 프로필 페이지를 만들었어요.</p>
     </article>
     <article>
       <h3>색과 글꼴</h3>
       <p>CSS로 제목 색을 바꿨어요.</p>
     </article>
     <article>
       <h3>상자 모델</h3>
       <p>여백을 주니 읽기 편해졌어요.</p>
     </article>
   </div>
   ```

2. `style.css` 맨 아래에 메뉴 규칙을 더해요. 먼저 `display: flex` 한 줄만 넣고 저장해서 점이 겹치는 화면을 본 뒤 나머지 네 줄을 더해요.

   ```css
   nav ul {
     display: flex;
     gap: 24px;
     list-style: none;
     margin: 0;
     padding: 0;
   }
   ```

3. 사진 옆에 글을 놓고 세로 가운데에 맞춰요.

   ```css
   .intro {
     display: flex;
     align-items: center;
     gap: 24px;
   }
   ```

4. 카드 묶음을 한 줄로 세우고, 카드마다 `flex: 1`을 줘서 폭을 같게 해요. `.cards` 규칙만 먼저 저장하면 글이 긴 첫 카드가 가장 넓어요. 그다음 `flex: 1`을 더해 셋이 같아지는 것을 봐요. 8강에서 카드 사이를 띄우던 `margin-bottom`은 0으로 바꿔요.

   ```css
   .cards {
     display: flex;
     gap: 16px;
   }
   .cards article {
     flex: 1;
     margin-bottom: 0;
   }
   ```

5. F12를 누르고 Elements에서 `<ul>` 옆의 `flex` 배지를 눌러 봐요. 화면에 부모 테두리(점선), 자식 테두리, `gap`과 남는 자리(빗금)가 그려져요. 메뉴 사이 빗금이 `gap`이고, 마지막 메뉴 오른쪽 빗금은 남는 자리예요.

완성한 모양은 [examples/profile/style.css](examples/profile/style.css)예요. 단계마다 화면이 어떻게 바뀌는지는 [tools/stages](tools/stages)의 `s0.css`부터 `s5.css`를 같은 순서로 열어 보면 돼요. 카페 하루(머리말 `space-between`, 줄 바꾸는 메뉴판, 세로로 선 메뉴 카드)는 [examples/cafe-site/style.css](examples/cafe-site/style.css)에 있어요.

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `display: flex;` | 부모에 써요. 바로 안의 자식들이 한 줄로 서요 |
| `gap: 24px;` | 자식 사이에만 간격 |
| `justify-content: space-between;` | 주축에서 양 끝에 붙이고 사이를 나눠요 |
| `align-items: center;` | 교차축에서 가운데에 맞춰요 |
| `flex-direction: column;` | 주축을 세로로 바꿔요 |
| `flex-wrap: wrap;` | 넘치는 자식을 다음 줄로 보내요 |
| `flex: 1;` | 자식에 써요. 부모 폭을 똑같이 나눠 가져요 |
| `list-style: none;` | 목록의 글머리 점을 지워요 |

## 문제 해결

모두 오류 메시지가 없고 화면만 이상한 경우예요. F12 Elements의 `flex` 배지와 Styles 칸으로 확인해요.

| 증상 | 원인 | 해결 |
| --- | --- | --- |
| 규칙을 썼는데 줄이 안 서요 | flex를 자식(`li`)에 걸었어요 | 바로 위 부모(`ul`)에 걸어요 |
| 메뉴에 점이 겹쳐요 | 목록 모양이 남았어요 | `list-style: none; margin: 0; padding: 0;` |
| `align-items: center`인데 위에 붙어요 | 부모 키가 내용만큼이에요 | 부모에 `height`를 주거나 키 큰 자식(사진)이 있어야 해요 |
| `justify-content`가 안 먹어요 | 이름 오타(`justify-contents`)예요 | F12 Styles에서 취소선과 노란 경고를 봐요 |
| column에서 가로 가운데가 안 돼요 | column이면 가로는 교차축이에요 | `align-items: center;` |
| 카드가 찌그러져요 | `nowrap`이라 줄여서 넣었어요 | `flex-wrap: wrap;` |
| 카드 폭이 제각각이에요 | 내용만큼 폭을 잡아요 | 자식에 `flex: 1;` |

## 강사용

<details>
<summary>파일 구조와 다시 만드는 법</summary>

```
start/           8강이 끝난 모양(index.html, style.css, 메뉴에 이어진 페이지들, 그림)
examples/
  profile/       오늘 완성한 프로필 페이지 (index.html은 8강에 div 두 개와 공부 일기 글 두 개를 더했어요)
  cafe-site/     카페 하루, 메뉴를 ul li로 바꾸고 메뉴판 카드 네 장
slides/
  deck.json      슬라이드 순서와 파트 구분
  *.html         한 장에 한 파일 (1920×1080, 발표자 노트는 <aside>)
tools/
  gen.py         이 챕터의 장 생성
  stages/        단계별 CSS (s0 = 8강 끝, s5 = 완성, sw = 카드에 width만 준 1장 화면, c0와 cafe-end = 카페 하루 전후)
  samples/       justify-content, align-items, wrap 같은 짧은 연습 페이지 (make_samples.py가 만들어요)
  make_images.py 카페 메뉴 그림 세 장(아메리카노, 녹차라테, 초코라테)
  shots.js       Chromium 캡처, 상자 위치, 줄어든 폭 같은 계산된 값
  out/           캡처와 boxes.json, shots.log
css-flex-slides.html   배포용 HTML
css-flex-slides.pdf    슬라이드 PDF
```

- 브라우저 화면은 `127.0.0.1:3000`에서 연 실제 Chromium(158) 캡처이고, 리눅스에서 찍어서 한글이 리눅스 글꼴로 보여요. 131px, 274px, 270.8px처럼 장에 적은 폭은 브라우저가 계산한 값이에요.
- 큰 그림과 한 장 요약의 상자 그림은 슬라이드 안에 같은 flex 규칙으로 직접 그렸어요. F12 Elements의 flex 배지 화면과 Styles 칸은 크롬 화면을 보고 그린 그림이에요.
- 기본값과 값 목록은 2026-12 MDN "Basic concepts of flexbox" 문서(2026-08-27 수정본)와 맞췄어요. `start` `end` `space-around` `space-evenly`, `order`, `align-self`, `align-content`, `flex-basis` 자세히는 다루지 않고 노트에 이름만 적었어요.
- 20장(프로필 전후)과 29장(카페 하루 전후)은 가운데 막대를 끄는 눌러 보기 장이에요. PDF에는 막대가 가운데 놓인 처음 화면이 들어가요.
- 10강(grid)은 이 강의의 끝 모양(`.cards`, 카페 `.menu-list`의 카드 width 200px)에서 시작해요.

검사, HTML, PDF를 만드는 공용 도구(`check.js`, `build_player.js`, `export.js`)는 맨 위 [tools/](../tools)에 한 벌만 있어요. 명령은 이 폴더에서 쳐요.

```bash
python3 tools/make_samples.py
python3 tools/make_images.py
node tools/shots.js tools/out
python3 tools/gen.py slides
node ../tools/check.js slides shots
node ../tools/build_player.js slides css-flex-slides.html
node ../tools/export.js slides css-flex-slides.pdf
```

</details>

---

<!-- curriculum:nav -->

[← 이전: HTML과 CSS 8강 · 박스 모델: 여백과 테두리](../61-css-box-model) · [커리큘럼](../README.md) · [다음: HTML과 CSS 10강 · grid로 칸 나누기 →](../63-css-grid)

<!-- /curriculum:nav -->
