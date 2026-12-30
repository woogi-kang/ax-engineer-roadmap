# React 12강 · localStorage에 데이터 저장하기

> 10강의 장바구니는 새로고침하면 비어요. state는 메모리에만 있기 때문이에요. 이번에는 브라우저 서랍인 `localStorage`에 장바구니를 저장하고, 페이지를 다시 열 때 꺼내 와요. 9강의 `useEffect`는 짧게만 다시 보고, 저장과 불러오기에 집중해요. 실습은 11강까지 고친 `~/my-cafe`를 이어서 고쳐요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/91-react-localstorage/react-localstorage-slides.html) · [PDF 받기](https://axroadmap.com/decks/91-react-localstorage/react-localstorage-slides.pdf) | [React 11강 · 목록 필터링 (filter)](../90-react-filter) | [React 13강 · 서버에서 데이터 불러오기](../92-react-fetch) |

<!-- /curriculum:top -->

## 학습 목표

- Console에서 `localStorage.setItem`, `getItem`, `removeItem`을 쳐 보고 Application 탭에서 저장된 값을 볼 수 있어요.
- 서랍에는 글자만 들어간다는 것을 알고, 배열과 객체는 `JSON.stringify`와 `JSON.parse`로 바꿔 넣고 꺼낼 수 있어요.
- 없는 이름을 꺼내면 오류가 아니라 `null`이 나온다는 것을 알고 `saved ? JSON.parse(saved) : []`로 대비할 수 있어요.
- `useEffect(..., [cart])`로 장바구니가 바뀔 때마다 저장할 수 있어요.
- 불러오기를 `useEffect(..., [])`로 하는 방법과 `useState(() => ...)` 처음 값으로 하는 방법을 비교하고, 저장 effect와 섞였을 때 서랍이 `[]`로 덮이는 함정을 설명할 수 있어요.
- `[object Object]`, `null`을 parse하는 오류, 깨진 값의 `SyntaxError`, 이름 오타로 값을 잃는 문제를 읽고 고칠 수 있어요.

## 시작하기 전에

- 11강까지 고친 `~/my-cafe`에서 시작해요. `App`이 `cart` state와 `handleAdd` `handleRemove` `handleClear`를 갖고, `Header` `MenuList` `Cart` `Footer`를 그려요. 앞 강의 파일이 없거나 다르면 [시작 파일](./start/)을 받아 `my-cafe` 폴더에 덮어써요. `my-cafe`부터 새로 만든다면 [2강 실습 1~2번](../81-vite-react)을 하고 `npm install tailwindcss @tailwindcss/vite`를 친 다음에 덮어써요.
- 먼저 아메리카노의 담기를 한 번 눌러 봐요. 장바구니 1잔이 되면 준비가 끝났어요. 0잔 그대로면 `MenuList.tsx`의 카드 줄에서 `id`나 `onAdd`가 빠진 거예요. 아래와 같은지 보고, `MenuCard.tsx`도 `id`와 `onAdd`를 받는 10강 모양인지 확인해요.

```tsx
<MenuCard
  key={m.id}
  id={m.id}
  name={m.name}
  price={m.price}
  soldOut={m.soldOut}
  onAdd={onAdd}
/>
```

- 9강의 `useEffect(할 일, [언제])`, 자바스크립트 7강의 `JSON.stringify`와 `JSON.parse`, 자바스크립트 10강의 `try` `catch`, 자바스크립트 11강의 `??`를 배운 것으로 써요.
- 서버에서 메뉴를 받는 `fetch`는 13강에서 배워요. 이 챕터는 서버 없이 브라우저 안에서만 저장해요.
- 슬라이드의 화면과 Console은 실제 Vite 개발 서버를 Chromium으로 찍은 거예요. 찍은 환경은 수업과 같은 Node.js 26(v26.14.0)이고, Application 탭은 같은 값을 그림으로 다시 그렸어요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 들어가기 | 1~2 | 표지, 순서 |
| 1 · 왜 필요한가 | 3~5 | F5를 누르면 사라지는 장바구니, App이 처음부터 다시 실행되는 Console, 탭 밖 브라우저 서랍 큰 그림 |
| 2 · 서랍 쓰는 법 (Console) | 6~11 | 두 줄로 넣고 F5 뒤에도 꺼내기, `setItem` `getItem`, 없는 이름은 `null`, `removeItem`, 숫자도 글자로 나오는 것, 객체가 `[object Object]`가 되는 것, `JSON.stringify`와 `JSON.parse`, Application 탭 |
| 3 · useEffect 다시 보기 | 12~13 | 의존성 배열 세 가지, 개발 서버(StrictMode)에서 effect가 두 번 도는 것 |
| 4 · 장바구니에 붙이기 | 14~20 | `[cart]` effect로 저장(누를 때마다 바뀌는 서랍), 저장만 하면 서랍까지 비는 것, `[]` effect로 불러오기(수업 방식), 두 effect를 한 줄씩 따라가며 서랍이 `[]`로 덮이는 실제 Console, `useState(() => ...)` 처음 값으로 읽기, 새로고침 결과를 끌어서 비교, 언제 읽는지 비교 |
| 5 · 오류와 함정 | 21~25 | `stringify` 빠뜨림, `null`을 parse, 깨진 값의 빈 화면, `try` `catch`로 막기, 이름 오타 |
| 6 · 실제 상황 | 26~28 | 비우기 버튼과 서랍, 검색어 저장(`??`), state·localStorage·서버 비교 |
| 정리 | 29~31 | 막힐 때, 이럴 때 이렇게, 한 장 요약 |

## 핵심 개념

```mermaid
flowchart LR
    L[("localStorage<br/>cart")] -->|"처음 그릴 때<br/>getItem, JSON.parse"| C["App의 cart<br/>(state, 메모리)"]:::hot
    C -->|"cart가 바뀔 때<br/>JSON.stringify, setItem"| L
```

- `localStorage`는 이름과 글자가 한 짝인 브라우저 서랍이에요. 탭, 창, 컴퓨터를 꺼도 남고, 그 브라우저에만 있어요.
- 서랍에는 글자만 들어가요. 배열과 객체는 `JSON.stringify(cart)`로 글자로 바꿔 넣고, 꺼낼 때 `JSON.parse(saved)`로 되돌려요.
- 없는 이름을 꺼내면 `null`이에요. 그래서 `saved ? JSON.parse(saved) : []`로 대비해요.
- 저장은 `useEffect(() => { localStorage.setItem("cart", JSON.stringify(cart)); }, [cart]);`로 해요. `cart`가 바뀔 때마다 실행돼요.
- 불러오기는 처음 값 자리에서 하는 `useState(() => { ... })`가 안전해요. effect로 읽으면 3잔을 꺼내도 `cart`는 다음에 그릴 때 바뀌어요. 그사이 저장 effect가 처음 값 `[]`를 서랍에 써요. 개발 서버의 StrictMode는 effect를 한 번 더 실행하니, 두 번째에는 이미 덮인 `[]`를 읽어요.
- 배포한 앱에서는 effect를 한 번만 실행해서 3잔이 돌아와요. 그래도 저장 effect를 불러오기 effect보다 위에 적으면 배포한 앱에서도 0잔이 돼요. 처음 값 자리에서 읽으면 순서를 걱정하지 않아도 돼요.
- 서랍 값은 손님이 고칠 수도 있어요. 읽는 코드를 `try` `catch`로 감싸 두면 `{깨짐`처럼 JSON이 아닌 값에도 앱이 멈추지 않아요. `null`이나 `3`은 올바른 JSON이라서 `catch`로 가지 않고, 배열이 아니니 `cart.reduce`에서 멈춰요. 배열인지까지 확인하는 순서는 직접 해 보기에서 따라가 봐요.

## 실습

### 1. Console에서 서랍 써 보기

`npm run dev`를 켜고 `http://localhost:5173`에서 F12 Console을 열어요.

```bash
cd ~/my-cafe
npm run dev
```

```js
localStorage.setItem("count", 3)
localStorage.getItem("count")
typeof localStorage.getItem("count")
localStorage.getItem("menu")
```

한 줄씩 치면 차례로 `undefined`, `'3'`, `'string'`, `null`이 나와요. 숫자 3을 넣었는데 글자 `'3'`이 나오고, 넣은 적 없는 `menu`는 `null`이에요.

Application 탭의 Local Storage에서 `http://localhost:5173`을 눌러요. `count` 옆에 `3`이 보이면 Console로 돌아와서 지워요.

```js
localStorage.removeItem("count")
localStorage.getItem("count")
```

이번에는 `undefined`와 `null`이 나와요. Application 탭에서도 `count`가 없어졌어요.

### 2. 저장하기 (4파트)

`src/App.tsx`에 `useEffect`를 import하고 `cart` 아래에 저장 effect를 더해요.

```tsx
useEffect(() => {
  localStorage.setItem("cart", JSON.stringify(cart));
}, [cart]);
```

메뉴를 담으면 Application 탭의 `cart` 값이 바뀌어요.

### 3. 불러오기 (4파트)

`cart`의 처음 값을 함수로 바꿔요.

```tsx
const [cart, setCart] = useState<CartItem[]>(() => {
  const saved = localStorage.getItem("cart");
  return saved ? JSON.parse(saved) : [];
});
```

3잔을 담고 새로고침해도 3잔이 그대로예요. 수업 방식(`useEffect(..., [])`로 읽기)도 슬라이드 16~20쪽에서 비교해요.

### 4. 깨진 값 막기 (5파트)

읽는 부분을 `try` `catch`로 감싸요.

```tsx
const [cart, setCart] = useState<CartItem[]>(() => {
  try {
    const saved = localStorage.getItem("cart");
    return saved ? JSON.parse(saved) : [];
  } catch (error) {
    return [];
  }
});
```

Console에서 `localStorage.setItem("cart", "{깨짐")`을 치고 새로고침해도 빈 장바구니로 시작해요. 2강에서 본 `npm run lint`를 돌리면 `error`를 쓰지 않았다는 경고가 한 줄 나와요. 경고일 뿐이라 앱은 그대로 돌아가요. 무엇이 깨졌는지 보고 싶으면 `return []` 위에 `console.log(error);`를 적어요.

## 명령어 요약

| 명령 | 뜻 |
| --- | --- |
| `localStorage.setItem("cart", 글자)` | 서랍에 넣기 |
| `localStorage.getItem("cart")` | 꺼내기, 없으면 `null` |
| `localStorage.removeItem("cart")` | 빼기 |
| `JSON.stringify(cart)` | 배열과 객체를 글자로 |
| `JSON.parse(saved)` | 글자를 배열과 객체로 |
| `useEffect(() => { ... }, [cart])` | `cart`가 바뀔 때마다 저장 |
| `useState(() => { ... })` | 처음 그릴 때 한 번만 읽은 값으로 시작 |

## 문제 해결

| 증상 | 고치는 법 |
| --- | --- |
| 새로고침하면 비어요 | 읽는 코드가 있는지 보고, 처음 값 자리에서 읽어요. |
| 서랍 값까지 `[]`가 돼요 | 저장 effect가 처음 값을 덮었어요. 처음 값 함수로 읽어요. |
| `[object Object]`가 보여요 | `setItem`에 `JSON.stringify(cart)`로 넣어요. |
| 첫 방문에 화면이 멈춰요 | `getItem`이 `null`일 수 있어요. `saved ? ... : []`로 대비해요. |
| `SyntaxError: "[object Object]" is not valid JSON`이나 `SyntaxError: Expected property name or '}' in JSON at position 1` | 서랍에 깨진 값이 있어요. Application 탭에서 지우고, 읽는 코드를 `try` `catch`로 감싸요. |
| 오류는 없는데 값이 안 남아요 | 저장과 불러오기의 이름이 같은지 봐요. |

## 강사용

- 9강의 `useEffect`는 길게 다시 설명하지 않고 12~13쪽에서 의존성 세 가지만 짧게 봐요.
- 15~19쪽이 핵심이에요. 수업에서 한 effect 불러오기를 먼저 보여 주고, 17쪽에서 두 effect를 한 줄씩 따라가며 실제 Console 줄(처음 읽기 3잔, 저장 `[]`, 두 번째 읽기 `[]`)로 덮어쓰는 함정을 보여 줘요. 19쪽은 두 결과를 끌어서 비교하는 장이라 PDF에는 반씩 나눈 화면만 들어가요.
- 슬라이드의 Console 줄과 화면은 실제 실행 결과예요. Application 탭, 개발자 도구 창 모양은 그림으로 그렸어요.
- 서버에서 받기(`fetch`)는 13강, 로딩과 오류 state는 14강에서 다뤄요.

<!-- curriculum:nav -->

[← 이전: React 11강 · 목록 필터링 (filter)](../90-react-filter) · [커리큘럼](../README.md) · [다음: React 13강 · 서버에서 데이터 불러오기 →](../92-react-fetch)

<!-- /curriculum:nav -->
