# 자바스크립트 8강 · DOM 조작

> 1강부터 7강까지는 `node main.js`로 터미널에 값을 찍었어요. 이번에는 같은 JS를 브라우저에서 HTML과 같이 돌려서, 태그를 찾아 글자와 모양을 바꾸고 새 태그를 만들어 붙여요. HTML과 CSS 1강~6강의 HTML, HTML과 CSS 7강의 `style.css`, 5강의 메뉴 배열을 이어서 써서 우리 카페 메뉴판 페이지를 완성해요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/74-js-dom/js-dom-slides.html) · [PDF 받기](https://axroadmap.com/decks/74-js-dom/js-dom-slides.pdf) | [자바스크립트 7강 · JSON 다루기](../72-js-json) | [자바스크립트 9강 · 이벤트 처리](../75-js-events) |

<!-- /curriculum:top -->

## 학습 목표

- JS 코드를 HTML 안에 두지 않고 `main.js`로 나누는 까닭을 말할 수 있어요.
- `node main.js`에서 `document is not defined`가 나는 까닭과 브라우저가 만드는 DOM을 설명할 수 있어요.
- `document.querySelector`로 태그, class, id를 찾고, 없으면 `null`이 온다는 것을 알아요.
- `textContent`로 태그 안의 글자를 읽고 바꿀 수 있어요.
- `classList.add`, `classList.remove`로 CSS class를 붙이고 뗄 수 있어요.
- `document.createElement`로 새 태그를 만들고 `append`로 붙일 수 있어요.
- 5강의 메뉴 배열을 `for...of`로 돌며 메뉴판 목록을 그릴 수 있어요.
- F12 개발자 도구의 Console과 Elements 탭으로 결과와 오류를 확인할 수 있어요.

## 시작하기 전에

- HTML과 CSS 1강의 VS Code 확장 Live Preview와 Prettier, 저장할 때 정리 설정을 그대로 써요. F5로 Chrome 창을 열고 싶으면 HTML과 CSS 1강에서 만든 `~/profile/.vscode` 폴더를 `~/js-web` 안에 복사해요. `launch.json`이 없는 폴더에서 F5를 누르면 디버거를 고르는 목록만 떠요.
- 실습 폴더는 새로 만드는 `~/js-web`이에요. 1강의 `~/js-basics`와 따로 둬요.
- HTML과 CSS 7강의 CSS 선택자(태그, `.class`, `#id`), 2강의 `if`, 3강의 `for`, 5강의 객체와 배열, `filter`를 이어서 써요.
- 개발자 도구는 F12(Mac `Cmd+Option+I`)로 열어요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 들어가기 | 1~2 | 표지, 순서 |
| 1 · 브라우저에서 JS 돌리기 | 3~9 | HTML 안에 넣은 코드를 두 페이지에서 고치다 어긋나는 장면, `main.js`로 나누기, `node main.js`의 `document is not defined`, 큰 그림(HTML, DOM, 화면), 실습 준비(7쪽), 가장 짧은 한 줄, 소스 보기와 Elements 비교 |
| 2 · 요소 찾기 | 10~13 | DOM 나무와 요소, `querySelector`와 CSS 선택자, 첫 번째 하나와 `null`, Console에 직접 쳐 보기 |
| 3 · 글자와 class 바꾸기 | 14~17 | `textContent` 읽기와 바꾸기, `classList.add`, `classList.remove` |
| 4 · 요소 만들어 붙이기 | 18~22 | `createElement`, `append`, `index.html`의 `body` 바꾸기와 배열로 메뉴판 그리기(20쪽), `if`로 품절 표시, 손으로 적은 목록과 비교 |
| 5 · 오류와 함정 | 23~27 | head에 둔 script, `#` 빠짐, append 빠짐, class 이름의 점, script 파일 이름 오타(404) |
| 6 · 실제 상황 | 28~30 | 주문 가능한 메뉴 수, 오늘의 메뉴 바꾸기, 메뉴판 페이지 완성 |
| 정리 | 31~34 | node와 브라우저 비교, 막힐 때, 언제 무엇을 쓰는지, 한 장 요약 |

## 핵심 개념

```mermaid
flowchart LR
    H["index.html"] -->|"읽어서 만들어요"| D["DOM<br/>(document)"]:::hot -->|"그려요"| S["화면"]
    J["main.js"] -->|"찾고, 바꾸고,<br/>붙여요"| D
    C["style.css"] -->|"모양을 입혀요"| S
```

- 브라우저는 `index.html`을 위에서부터 읽어서 태그마다 칸(요소)을 만들고 나무 모양으로 이어 둬요. 이 나무가 DOM이고, JS에서는 `document`로 꺼내요.
- DOM은 Document Object Model의 줄임말이에요. 태그 하나하나를 5강의 객체처럼 점(`.`)으로 다뤄요.
- `node`로 돌리면 화면도 HTML도 없어서 `document`가 없어요. DOM을 바꾸는 코드는 브라우저에서 돌려요.
- JS가 바꾸는 것은 브라우저 안의 DOM이에요. `index.html` 파일은 그대로라서 새로고침하면 처음부터 다시 돌아요.
- `querySelector`에는 HTML과 CSS 7강의 CSS 선택자를 그대로 넣어요. 태그는 이름만, class는 점, id는 `#`이에요. 여럿이면 첫 번째 하나, 없으면 `null`이에요.
- 코드를 `main.js` 한 파일에 두고 여러 페이지가 `script`로 불러오면, 가격을 고칠 때 그 파일만 고치면 돼요. HTML마다 코드를 적어 두면 한쪽만 고치고 다른 쪽을 잊기 쉬워요.
- `script` 태그는 `body` 맨 끝에 둬요. 위의 태그를 브라우저가 다 읽은 뒤에 JS가 돌아요.

## 실습

1. 폴더를 만들고 VS Code로 열어요.

```bash
mkdir ~/js-web
```

2. File > Open Folder로 `js-web`을 열고 `index.html`, `style.css`, `main.js` 세 파일을 만들어요. `main.js`는 아직 비워 둬요. 처음 `index.html`은 7쪽과 같아요.

```html
<!doctype html>
<html lang="ko">
  <head>
    <meta charset="UTF-8" />
    <title>우리 카페</title>
    <link rel="stylesheet" href="style.css" />
  </head>
  <body>
    <h1>우리 카페</h1>
    <p class="notice">매일 아침 9시에 열어요</p>
    <p id="today">오늘의 메뉴: 라떼</p>
    <ul id="menu">
      <li>아메리카노 4500원</li>
      <li id="latte">라떼 5000원</li>
      <li>모카 5500원</li>
    </ul>
    <script src="main.js"></script>
  </body>
</html>
```

```css
body {
  font-family: sans-serif;
  line-height: 1.6;
}

.soldout {
  color: gray;
  text-decoration: line-through;
}
```

3. `index.html`을 열고 Show Preview를 눌러요. 개발자 도구를 쓰려면 미리보기 메뉴의 Open in External Browser(예전 판은 Open in Browser)를 누르거나, Chrome 주소창에 `http://127.0.0.1:3000/index.html`을 직접 치고 F12를 눌러요.

4. `main.js`에서 요소를 찾아 글자와 class를 바꿔요. 저장하면 Live Preview가 페이지를 다시 불러요.

```javascript
const today = document.querySelector("#today");
today.textContent = "오늘의 메뉴: 모카";

const latte = document.querySelector("#latte");
latte.classList.add("soldout");
```

오늘의 메뉴가 모카로 바뀌고, 라떼 줄이 회색에 가운데 줄로 그어져요. `add`를 `remove`로 바꾸면 떼는 것인데, 라떼에 처음부터 `soldout`이 없으면 아무 변화가 없어요. `index.html`의 라떼 줄을 `<li id="latte" class="soldout">`으로 바꾸고 `remove`를 돌리면 떼어지는 것이 보여요.

5. 새 태그를 만들어 붙여요. `main.js` 아래에 이어 적어요.

```javascript
const li = document.createElement("li");
li.textContent = "녹차 4800원";

const menuList = document.querySelector("#menu");
menuList.append(li);
```

목록 맨 끝에 `녹차 4800원`이 생겨요. 마지막 줄을 지우면 오류 없이 녹차만 사라져요. 확인하고 다시 넣어요.

6. 이제 목록을 배열로 그려요. `index.html`의 `body`를 이렇게 바꿔요. 손으로 적은 `li`를 지우고, 글자를 채워 넣을 빈 줄 `count`를 미리 만들어요.

```html
  <body>
    <h1>우리 카페</h1>
    <p id="today">오늘의 메뉴: 준비 중</p>
    <h2>메뉴판</h2>
    <ul id="menu"></ul>
    <p id="count"></p>
    <script src="main.js"></script>
  </body>
```

7. `main.js`는 모두 지우고 새로 적어요. `#latte`가 없어졌으니 4번 코드를 남겨 두면 `latte`가 `null`이라 오류가 나요.

```javascript
const menus = [
  { name: "아메리카노", price: 4500, soldOut: false },
  { name: "라떼", price: 5000, soldOut: true },
  { name: "모카", price: 5500, soldOut: false },
  { name: "녹차", price: 4800, soldOut: false },
];

const menuList = document.querySelector("#menu");

for (const m of menus) {
  const li = document.createElement("li");
  li.textContent = `${m.name} ${m.price}원`;
  if (m.soldOut) {
    li.classList.add("soldout");
  }
  menuList.append(li);
}

const ready = menus.filter((m) => !m.soldOut);
const sold = menus.filter((m) => m.soldOut);
const count = document.querySelector("#count");
count.textContent = `주문 가능 ${ready.length}개 · 품절 ${sold.length}개`;

const pick = menus[2];
const today = document.querySelector("#today");
today.textContent = `오늘의 메뉴: ${pick.name} ${pick.price}원`;
```

화면에는 이렇게 나와요. 라떼 줄은 회색에 가운데 줄이 그어져요.

```
우리 카페
오늘의 메뉴: 모카 5500원
메뉴판
• 아메리카노 4500원
• 라떼 5000원
• 모카 5500원
• 녹차 4800원
주문 가능 3개 · 품절 1개
```

8. F12 Console에 한 줄씩 쳐서 찾아 봐요. 새로고침하면 처음으로 돌아가요.

```javascript
document.querySelector("#today").textContent
```

```
'오늘의 메뉴: 모카 5500원'
```

9. `ul`에 `textContent`로 글자를 넣으면 어떻게 되는지 Console에서 봐요. 안에 있던 `li`가 모두 지워지고 글자만 남아요. 새로고침하면 돌아와요.

```javascript
document.querySelector("#menu").textContent = "준비 중"
```

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `document.querySelector("h1")` | 태그 이름으로 첫 번째 요소 하나 찾기 |
| `document.querySelector(".notice")` | class로 찾기 (점을 붙여요) |
| `document.querySelector("#today")` | id로 찾기 (`#`을 붙여요), 없으면 `null` |
| `today.textContent` | 태그 안의 글자 읽기 |
| `today.textContent = "오늘의 메뉴: 모카";` | 태그 안의 글자 바꾸기 (안에 든 태그는 지워져요) |
| `li.classList.add("soldout");` | class 붙이기 (점 없이 이름만) |
| `li.classList.remove("soldout");` | class 떼기 |
| `document.createElement("li")` | 새 태그 만들기 (아직 화면에 없어요) |
| `menuList.append(li);` | 만든 태그를 맨 끝에 붙이기 |

## 문제 해결

| 메시지 | 원인 | 해결 |
| --- | --- | --- |
| `ReferenceError: document is not defined` | `node main.js`로 실행했어요 | Live Preview로 `index.html`을 열어요 |
| `Uncaught TypeError: Cannot set properties of null (setting 'textContent')` | `querySelector`가 못 찾았어요. script가 head에 있거나 선택자에 `#` `.`이 빠졌어요 | script를 body 맨 끝으로 옮기고 선택자를 봐요. Console에 선택자를 쳐서 `null`인지 확인해요 |
| `Failed to load resource: the server responded with a status of 404 (Not Found)`, F12를 켜 둔 채 새로고침하면 `GET …/mian.js net::ERR_ABORTED 404 (Not Found)` | script `src`의 파일 이름이 틀렸어요 | 파일 목록의 이름과 한 글자씩 맞춰요 |
| 오류 없이 목록이 비어요 | `append`를 빼먹었어요 | Elements에서 ul 안을 열어 보고 `menuList.append(li);`를 넣어요 |
| class를 붙였는데 모양이 그대로예요 | `classList.add(".soldout")`처럼 점을 넣었어요 | `classList.add("soldout")`으로 점 없이 적어요 |
| 목록의 `li`가 모두 사라졌어요 | `ul`의 `textContent`에 글자를 넣었어요. 안에 든 태그까지 지워져요 | 목록에는 `li`를 만들어 `append`로 붙여요 |
| 고친 내용이 안 나와요 | 다른 폴더의 `main.js`를 고쳤거나 저장 전이에요 | VS Code에 연 폴더가 `js-web`인지 보고, 저장하고 새로고침해요 |
| Console에서 바꾼 게 사라져요 | 새로고침하면 처음부터 다시 돌아요 | 남길 코드는 `main.js`에 적어요 |

## 강사용

<details>
<summary>파일 구조와 다시 만드는 법</summary>

```
slides/
  deck.json        슬라이드 순서와 파트 구분
  *.html           한 장에 한 파일 (1920×1080, 발표자 노트는 <aside>)
tools/
  pages.py         덱에 나오는 ~/js-web 상태 28가지를 tools/pages/에 써요
  demo.js          Prettier로 정리하고 Chromium(127.0.0.1:3000)으로 열어 화면, Console, DOM을 저장해요
  gen.py           이 챕터의 장 생성 (base.py, slides.py, slides2.py를 불러요)
js-dom-slides.html 배포용 HTML
js-dom-slides.pdf  슬라이드 PDF
```

- 브라우저 화면은 Playwright Chromium(한국어 설정)으로 실제로 찍었고, Console과 Elements 칸은 DevTools 프로토콜로 받은 실제 값을 그렸어요. 리눅스 글꼴이라 수강생 화면과 모양이 조금 다를 수 있어요.
- `document is not defined` 출력은 Node.js v22.23.5로 `node main.js`를 실제로 실행해서 옮겼어요.
- querySelectorAll, innerHTML, style, value, `classList.toggle`, `addEventListener`(9강)는 이 강의에서 다루지 않아요.

```bash
python3 tools/pages.py && node tools/demo.js
python3 tools/gen.py slides
node ../tools/check.js slides shots
node ../tools/boxcheck.js slides
node ../tools/build_player.js slides js-dom-slides.html
node ../tools/export.js slides js-dom-slides.pdf
```

</details>

---

<!-- curriculum:nav -->

[← 이전: 자바스크립트 7강 · JSON 다루기](../72-js-json) · [커리큘럼](../README.md) · [다음: 자바스크립트 9강 · 이벤트 처리 →](../75-js-events)

<!-- /curriculum:nav -->
