# 번외 · 왜 React인가

> 정규 챕터에 들어가지 않는 번외 자료예요. 자바스크립트 8강과 9강에서는 버튼을 누를 때마다 화면의 어느 곳을 어떻게 고칠지 하나하나 적었어요. React 6강부터는 "cart에 두 잔이 있으면 배지는 2잔, 합계는 두 값을 더한 것"처럼 결과 모양만 적었어요. 이 번외는 두 방법이 무엇이 다른지, 웹 화면을 바꾸는 방법이 왜 그렇게 바뀌어 왔는지를 원리부터 봐요. 따라 치는 실습보다 그림, 연표, 비교 표로 개념을 쌓는 자료예요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 관련 챕터 | 번외 목록 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/extras/react-why/react-why-slides.html) · [PDF 받기](https://axroadmap.com/decks/extras/react-why/react-why-slides.pdf) | [자바스크립트 8강 · DOM 조작](../../74-js-dom), [자바스크립트 9강 · 이벤트 처리](../../75-js-events), [React 6강 · 컴포넌트 만들기](../../85-react-components), [React 9강 · useState와 useEffect](../../88-react-state-effect), [React 10강 · 함수를 props로 전달하기](../../89-react-function-props) | [번외 목록](../README.md) |

<!-- /curriculum:top -->

React 6강(컴포넌트 만들기)부터 10강(함수를 props로 전달하기)까지 봤다면 언제 봐도 돼요. 예제는 자바스크립트 8·9강 방식으로 만든 장바구니와, 똑같이 동작하는 React 장바구니예요.

## 이런 분께 맞아요

- React 코드는 따라 쳤는데, 왜 이렇게 쓰는지는 잘 모르겠어요.
- 자바스크립트 8·9강에서 배운 `querySelector`와 `textContent`로도 화면을 바꿀 수 있는데, React가 왜 필요한지 궁금해요.
- "선언형", "단방향 데이터 흐름", "UI = f(state)" 같은 말을 문서에서 보고 뜻이 궁금했어요.
- React를 쓰면 무엇을 얻고 무엇을 내주는지 알고 싶어요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | :---: | --- |
| 1. 왜 필요한가 | 3–5 | 담기 버튼 하나에 고칠 곳 셋, 빼기에서 합계를 빠뜨려 2잔에 15000원이 된 화면, 기능이 늘면 곱해지는 고칠 곳 |
| 2. 명령형과 선언형 | 6–10 | 택시 길 안내로 보는 두 방법, 화면 = f(state), DOM은 React가 바뀐 곳만 고치기, 같은 장바구니를 React로, 똑같이 눌러 본 두 화면 |
| 3. 화면을 바꾸는 방법의 역사 | 11–15 | 1991년부터 2024년까지 연표, jQuery, 양방향 연결과 Facebook 채팅 숫자 버그, innerHTML로 통째로 다시 그리면 입력칸이 사라지는 장면, React의 답 |
| 4. React를 이루는 세 생각 | 16–19 | 컴포넌트, 기술이 아니라 기능으로 나누기, 단방향 흐름(값은 아래로, 부탁은 위로), 양방향 연결과 비교 |
| 5. 한눈에 비교 | 20–21 | 네 가지 방법 비교표, 자바스크립트 8·9강 코드와 React 6~10강 코드 짝짓기 |
| 6. 대신 치르는 비용 | 22–24 | 내려받을 코드 크기(실제로 잰 값)와 빌드 도구, 새로 익힐 생각 네 가지, 언제 React를 고르나 |
| 7. 정리 | 25–27 | Vue, Svelte, Angular도 고른 같은 답(참고, 읽기만), 세 가지 정리, 확인 질문 셋 |

## 핵심 개념

### 명령형과 선언형

| | 명령형 (3쪽 장바구니) | 선언형 (React) |
| --- | --- | --- |
| 적는 것 | 화면을 고치는 순서 | 데이터에 따라 화면이 어떤 모양이어야 하는지 |
| 고칠 곳 찾기 | 사람이 기억해요 | React가 지난번 설명과 비교해서 찾아요 |
| 한 곳 빠뜨리면 | 화면끼리 말이 달라져요 | 고치는 줄이 없어서 빠뜨릴 일이 없어요 |

### 자바스크립트 9강의 `render()`와 React

자바스크립트 9강 27쪽의 장바구니는 화면을 고치는 줄을 `render()` 함수 하나에 모았어요. 담기와 빼기가 같은 `render()`를 부르니까 빼기에서만 합계를 빠뜨리는 일은 생기지 않아요. 데이터를 바꾸고 화면을 다시 그린다는 점에서 React와 닮았어요.

그 `render()`는 글자 두 줄만 고쳐서 문제가 없었어요. 14쪽처럼 입력칸까지 `render()`에서 통째로 다시 만들면 치던 글자와 커서가 사라져요. 그렇다고 입력칸을 빼 두면 무엇을 남기고 무엇을 다시 만들지 사람이 또 골라야 해요. React는 화면 전체를 다시 설명하게 두고, 실제로 고칠 곳은 스스로 골라요.

### 화면 = f(state)

화면은 state를 컴포넌트 함수에 넣으면 나오는 결과예요. 같은 state를 넣으면 늘 같은 화면이 나와요. state가 바뀌면 함수를 다시 불러 새 설명을 받고, React가 실제 DOM의 바뀐 곳만 고쳐요.

### React를 이루는 세 생각

1. 컴포넌트: 화면을 조각으로 나눠 조각마다 함수 하나를 만들어요(React 6강).
2. 기능으로 나누기: 한 컴포넌트 파일 안에 모양(JSX), 꾸미기(className), 동작(함수)이 같이 있어요.
3. 단방향 흐름: 값은 props로 아래로, 바꿔 달라는 부탁은 함수 props로 위로 가요(React 7강, 10강). state를 바꾸는 곳은 한 곳이에요.

### 대신 치르는 비용

| 비용 | 내용 |
| --- | --- |
| 파일 크기 | 같은 장바구니가 직접 고친 쪽 887바이트, React 쪽 219,832바이트(압축하면 454바이트와 68,036바이트) |
| 빌드 도구 | `.tsx`와 JSX는 브라우저가 못 읽어서 Vite 같은 도구가 필요해요(React 2강, 3강) |
| 새 사고방식 | 함수가 여러 번 다시 불리고, set 다음 줄은 옛값이고, 화면 밖 일은 effect에서 해요(React 9강, 12강, 13강) |
| 빈 화면 | `index.html`에는 빈 `#root`만 있어서 JavaScript가 돌아야 화면이 보여요(React 3강) |

## 실습

### 1. 한 줄을 빠뜨린 장바구니 고치기

3쪽과 4쪽의 장바구니를 직접 띄워 봐요. VS Code로 새 폴더 `cafe-cart`를 열고 아래 두 파일을 저장한 뒤, 자바스크립트 8강처럼 `index.html`에서 Show Preview를 눌러요. 브라우저에서 바로 고쳐 보려면 아래 "바로 쳐 보기" 칸을 써도 돼요.

`index.html`

```html
<!doctype html>
<html lang="ko">
  <head>
    <meta charset="UTF-8" />
    <title>우리 카페</title>
  </head>
  <body>
    <header>
      <h1>우리 카페</h1>
      <span id="badge">0잔</span>
    </header>
    <main>
      <div class="menus">
        <button data-name="아메리카노" data-price="4500">
          아메리카노 담기
        </button>
        <button data-name="라떼" data-price="5000">라떼 담기</button>
        <button data-name="모카" data-price="5500">모카 담기</button>
      </div>
      <h2>장바구니</h2>
      <ul id="list"></ul>
      <div class="row">
        <span id="total">합계 0원</span>
        <button id="remove">마지막 잔 빼기</button>
      </div>
    </main>
    <script src="main.js"></script>
  </body>
</html>
```

`main.js` (줄 번호가 덱 3쪽, 4쪽과 같아요)

```javascript
const cart = [];
const badge = document.querySelector("#badge");
const list = document.querySelector("#list");
const total = document.querySelector("#total");

function sum() {
  return cart.reduce((s, m) => s + m.price, 0);
}

function add(menu) {
  cart.push(menu);
  badge.textContent = `${cart.length}잔`;
  const li = document.createElement("li");
  li.textContent = `${menu.name} ${menu.price}원`;
  list.append(li);
  total.textContent = `합계 ${sum()}원`;
}

function removeLast() {
  cart.pop();
  badge.textContent = `${cart.length}잔`;
  list.lastElementChild.remove();
  // 합계 고치기를 빠뜨렸어요
}

for (const btn of document.querySelectorAll(".menus button")) {
  btn.addEventListener("click", () => {
    add({ name: btn.dataset.name, price: Number(btn.dataset.price) });
  });
}
document.querySelector("#remove").addEventListener("click", removeLast);
```

`btn.dataset.name`은 버튼 태그의 `data-name`에 적은 글자를 꺼내요. `lastElementChild.remove()`는 목록의 마지막 `li`를 떼어 내요.

1. 아메리카노, 라떼, 모카를 담고 "마지막 잔 빼기"를 한 번 눌러요. 배지는 2잔인데 합계는 15000원 그대로예요.
2. `removeLast`의 주석 줄을 `total.textContent = ...`로 바꿔 합계를 고쳐요. 새로고침하고 똑같이 누르면 2잔에 9500원이 나와야 해요.
3. "비우기" 버튼을 하나 더 만들어 봐요. 고칠 곳이 몇 군데였는지 세어 봐요.

### 2. React 카페 앱에서 고치는 줄 찾기

React 10강의 카페 앱에서 담기를 여러 번 눌러 보고, 코드에서 `textContent`를 찾아봐요. 화면을 고치는 줄이 하나도 없는 것을 확인해요.

## 명령어 요약

이 번외에서 새로 치는 명령은 없어요. 덱에 나온 코드의 짝은 이래요.

| 하는 일 | 자바스크립트 8·9강 직접 고치기 | React |
| --- | --- | --- |
| 데이터 | `const cart = [];` | `const [cart, setCart] = useState<Menu[]>([]);` |
| 글자 고치기 | `total.textContent = ...` | `setCart(...)`만 부르면 다시 그려져요 |
| 목록 만들기 | `createElement` 뒤 `append` | `cart.map((m, i) => <li key={i}>...</li>)` |
| 이벤트 | `btn.addEventListener("click", ...)` | `<button onClick={...}>` |

목록의 `key`에 순서 번호 `i`를 쓴 것은 이 장바구니가 끝에 더하고 끝에서만 빼기 때문이에요. 중간에 끼우거나 지우는 목록이면 데이터의 `id`를 써요(React 8강).

## 문제 해결

| 증상 | 까닭과 고치는 법 |
| --- | --- |
| 화면의 숫자끼리 서로 달라요(2잔인데 합계는 3잔 값) | 직접 고치는 코드에서 한 곳을 빠뜨렸어요. React에서는 합계를 state에서 계산해서 그려요 |
| 입력칸에 글자를 치면 한 글자만 남고 커서가 사라져요 | `innerHTML`로 입력칸까지 통째로 다시 만들었어요. React의 `value`와 `onChange`로 바꿔요(React 9강) |
| 자식 컴포넌트에서 부모의 state를 바꾸고 싶어요 | 직접 못 바꿔요. 부모가 set을 부르는 함수를 props로 넘기고, 자식은 그 함수를 불러요(React 10강) |

## 관련 챕터

- 자바스크립트 8강 DOM 조작, 9강 이벤트 처리: 직접 고치는 방법
- React 3강 프로젝트 구조 이해하기: 빈 `#root`와 빌드
- React 6강 컴포넌트 만들기, 7강 props로 데이터 전달하기, 8강 리스트 렌더링 (map): 컴포넌트와 목록
- React 9강 useState와 useEffect, 10강 함수를 props로 전달하기: 화면 = f(state)와 단방향 흐름

## 강사용

- 덱은 `tools/gen.py`(slides.py, slides2.py)가 만들어요. 번외 폴더에서 `python3 tools/gen.py slides` 뒤 `node ../../tools/build_player.js slides react-why-slides.html`, PDF는 `node ../../tools/export.js slides react-why-slides.pdf`예요.
- 브라우저 화면은 `tools/demo.js`가 실제 Chromium으로 누르고 쳐서 찍었어요. `tools/pages/cart`와 `tools/pages/search`는 Prettier 3.8.1로 정리한 HTML과 JS, `tools/pages/react-cart`와 `tools/pages/react-search`는 React 19.3.1과 TypeScript로 만든 같은 화면이에요. `tools/build_react.sh`가 Vite 8.4로 빌드하고 tsc로 검사해요(React 2강의 `my-cafe` node_modules를 빌려 써요, Node.js v22.23.5).
- 파일 크기는 `tools/demo.js`가 두 장바구니의 JS 파일을 재서 `tools/out/res.json`에 남긴 값이에요(gzip 9단계).
- 연표의 연도는 처음 공개된 해예요. Facebook 채팅 숫자 이야기는 2014년 F8의 Flux 발표(InfoQ 2014년 5월 기사로 확인)에서 가져왔어요.
- `innerHTML`, `lastElementChild.remove()`는 자바스크립트 8강에서 다루지 않은 DOM 기능이라 노트에 뜻을 밝혀 뒀어요. jQuery 코드는 읽기만 해요.

<!-- curriculum:nav -->

[커리큘럼](../../README.md) · [번외 목록](../README.md)

<!-- /curriculum:nav -->
