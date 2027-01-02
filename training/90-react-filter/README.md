# React 11강 · 목록 필터링 (filter)

> 9강에서는 검색어 하나로 `filter`를 썼어요. 이번에는 같은 `filter`에 분류 버튼, 품절 빼기, 가격 조건을 더해 메뉴판을 완성해요. 원본 `menus`는 하나만 두고 고치지 않고, 그릴 때마다 조건에 맞는 것만 `shown`으로 걸러 그려요. 실습은 10강에서 완성한 `~/my-cafe`를 이어서 고쳐요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/90-react-filter/react-filter-slides.html) · [PDF 받기](https://axroadmap.com/decks/90-react-filter/react-filter-slides.pdf) | [React 10강 · 함수를 props로 전달하기](../89-react-function-props) | [React 12강 · localStorage에 데이터 저장하기](../91-react-localstorage) |

<!-- /curriculum:top -->

## 학습 목표

- 분류별로 목록을 복사해 두면 한 곳만 고치고 어긋나는 까닭을 말할 수 있어요.
- `filter`가 칸마다 `true`, `false`를 물어 `true`인 칸만 새 배열에 담고, 원본은 그대로라는 것을 알아요.
- `includes("")`가 늘 `true`라서 빈 검색어는 전부 통과하고, 끝의 공백은 `trim()`으로 지운다는 것을 알아요.
- 분류 버튼(`categories.map`), 품절 빼기(`!hideSold || !m.soldOut`), 가격 조건을 한 `filter` 안에서 `&&`로 이을 수 있어요.
- 한 번에 `&&`로 쓰는 방법과 `filter`를 이어 쓰는 방법이 같은 결과라는 것을 알아요.
- `shown.length`로 개수를 보여 주고, 0개일 때 안내 글을 보여 줄 수 있어요.
- 버튼을 누르면 컴포넌트 함수가 다시 불려 `shown`을 새로 거른다는 순서를 말할 수 있어요.
- 걸러 낸 결과를 state에 담지 않고 그릴 때 계산하는 까닭을 말할 수 있어요.
- 중괄호에 `return`이 없는 `filter`, `shown` 대신 `menus`를 그리기, 원본 덮어쓰기, 공백 때문에 0개가 되는 경우를 알아보고 고칠 수 있어요.

## 시작하기 전에

- 10강에서 완성한 `~/my-cafe`(작은 카페 앱)에서 시작해요. 앞 강의 파일이 없거나 다르면 [시작 파일](./start/)을 받아 `my-cafe` 폴더에 덮어써요. `my-cafe`부터 새로 만든다면 [2강 실습 1~2번](../81-vite-react)을 하고 `npm install tailwindcss @tailwindcss/vite`를 친 다음에 덮어써요.
- VS Code에서 `my-cafe` 폴더를 열고 터미널에서 `npm run dev`를 켜 둔 채 `http://localhost:5173`을 봐요.
- 8강의 `menus.map`, 9강의 `useState`와 검색칸(`keyword`, `includes`), 자바스크립트 5강·6강의 `filter`와 `map`, 자바스크립트 2강의 `&&` `||` `!`를 배운 것으로 써요.
- 이 챕터는 8강의 메뉴 데이터에 `category`(커피, 차, 디저트) 칸을 더하고 메뉴를 여덟 개로 늘려서 써요. 카드는 10강의 `MenuCard`를 고치지 않고 그대로 써요.
- 카드를 그리는 줄에는 10강에서 넘긴 `id={m.id}`와 `onAdd={onAdd}`를 꼭 남겨요. 하나라도 빠지면 담기를 눌러도 장바구니가 늘지 않아요. 슬라이드 화면은 거르기만 보이도록 담기 버튼을 뺀 카드로 찍었어요.
- 파일은 저장할 때 Prettier가 정리해요(큰따옴표와 세미콜론).
- 서버에서 메뉴를 받아 오는 일은 이 챕터에서 다루지 않아요. 메뉴는 `src/data/menu.ts`의 배열을 써요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 들어가기 | 1~2 | 표지, 순서 |
| 1 · 왜 필요한가 | 3~7 | 복사해 둔 커피 목록에서 라떼만 어긋나는 장면, 조건마다 목록을 만들면 끝이 없는 장면, 원본 하나와 조건이 `filter`를 지나 `shown`이 되는 큰 그림, 분류 state 하나로 걸러 보기, 버튼을 누르면 함수가 다시 불려 `shown`을 새로 거르는 순서(Console) |
| 2 · filter 하나씩 | 8~11 | 칸마다 `true`와 `false`, 새 배열을 돌려주고 원본은 그대로, `includes`와 `trim`, 9강의 검색 다시 보기 |
| 3 · 조건 넓히기 | 12~17 | 분류 버튼, 품절 빼기, 조건 셋을 `&&`로 모으기, 메뉴마다 세 조건의 답을 모은 표, `filter`를 이어 쓰기 비교, 개수와 안내 글 |
| 4 · state가 아니라 계산 | 18~21 | `shown`을 state에 담으면 한 글자 늦는 까닭, 화면이 한 번 전의 검색어로 걸러지는 표, state와 계산 나누기, pandas와 SQL 비교 |
| 5 · 오류와 함정 | 22~25 | `return`이 없는 `filter`, `menus`를 그리기, 원본 덮어쓰기, 끝의 공백 |
| 6 · 실제 상황 | 26~28 | 가격 조건과 조건 지우기 버튼으로 메뉴판 완성하기, 같은 `menus`에서 오늘의 추천 따로 거르기 |
| 정리 | 29~30 | 이렇게 보이면 이렇게 살펴봐요, 한 장 요약 |

## 핵심 개념

```mermaid
flowchart LR
    M["menus<br/>원본 8개,<br/>고치지 않아요"] --> F["filter"]:::hot
    K["state<br/>keyword, category,<br/>hideSold"] --> F
    F --> S["shown<br/>그릴 때마다 계산"]
    S -->|"shown.length"| N["개수"]
    S -->|"shown.map"| C["MenuCard"]
```

- 원본 목록은 하나만 두고, 보여 줄 때 `filter`로 걸러요. 복사본을 만들면 한 곳만 고쳤을 때 어긋나요.
- `filter`는 칸마다 함수를 불러 `true`가 나온 칸만 새 배열에 담아요. 원본은 줄어들지 않아요.
- 조건에 쓰는 값(`keyword`, `category`, `hideSold`)만 state로 두고, `shown`과 `shown.length`는 그릴 때마다 계산해요.
- 화살표 함수에 중괄호를 열면 `return`을 직접 써야 해요. 빠지면 오류 없이 0개가 남아요.
- 걸러서 쓰는 곳(개수, 안내, 카드)은 모두 `shown`을 써요.

## 실습

### 1. 데이터와 분류 걸러 보기 (1파트)

`src/data/menu.ts`의 `Menu` 타입에 `category: string;`을 더하고 메뉴를 여덟 개로 늘려요.

```ts
export type Menu = {
  id: number;
  name: string;
  price: number;
  soldOut: boolean;
  category: string;
};

export const menus: Menu[] = [
  { id: 1, name: "아메리카노", price: 4500, soldOut: false, category: "커피" },
  { id: 2, name: "라떼", price: 5000, soldOut: true, category: "커피" },
  { id: 3, name: "모카", price: 5500, soldOut: false, category: "커피" },
  { id: 4, name: "녹차", price: 4800, soldOut: false, category: "차" },
  { id: 5, name: "유자차", price: 5200, soldOut: false, category: "차" },
  { id: 6, name: "치즈케이크", price: 6500, soldOut: false, category: "디저트" },
  { id: 7, name: "마들렌", price: 3500, soldOut: true, category: "디저트" },
  { id: 8, name: "쿠키", price: 2800, soldOut: false, category: "디저트" },
];
```

`src/components/MenuList.tsx`의 import 줄 아래에 분류 이름과 버튼 모양을 적어요.

```tsx
const categories = ["전체", "커피", "차", "디저트"];
const activeBtn = "rounded-full bg-amber-700 px-4 py-1 font-bold text-white";
const idleBtn = "rounded-full bg-amber-200 px-4 py-1 font-bold text-amber-900";
```

`MenuList` 함수 안에 분류 state를 더하고, 9강에서 만든 `shown` 줄을 분류로 거르게 바꿔요. 검색 조건은 2번에서 다시 넣어요.

```tsx
const [category, setCategory] = useState("전체");

const shown = menus.filter((m) => category === "전체" || m.category === category);
```

`<SearchBox />` 바로 아래에 분류 버튼을 놓아요. 지금 고른 분류만 진한 색이에요.

```tsx
<div className="mt-4 flex justify-center gap-2">
  {categories.map((c) => (
    <button
      key={c}
      className={category === c ? activeBtn : idleBtn}
      onClick={() => setCategory(c)}
    >
      {c}
    </button>
  ))}
</div>
```

차를 누르면 녹차와 유자차 두 장만 남고, 전체를 누르면 여덟 장이 돌아와요.

### 2. 조건 넓히기 (3파트)

검색어, 분류, 품절 빼기 세 조건을 한 `filter`에 모아요. 조건마다 `true`나 `false`를 담는 변수를 만들고 `&&`로 이어요.

```tsx
const [keyword, setKeyword] = useState("");
const [category, setCategory] = useState("전체");
const [hideSold, setHideSold] = useState(false);

const shown = menus.filter((m) => {
  const matchName = m.name.includes(keyword.trim());
  const matchCategory = category === "전체" || m.category === category;
  const matchSold = !hideSold || !m.soldOut;
  return matchName && matchCategory && matchSold;
});
```

분류 버튼 아래에 품절 빼기 체크박스와 개수를 놓아요. 개수는 state로 두지 않고 `shown`에서 바로 얻어요.

```tsx
<label className="mt-4 flex items-center justify-center gap-2 text-amber-900">
  <input
    type="checkbox"
    checked={hideSold}
    onChange={(e) => setHideSold(e.target.checked)}
  />
  품절 빼기
</label>
<p className="mt-4 text-center text-amber-700">{shown.length}개</p>
```

그 아래의 안내 글과 카드는 10강에서 쓰던 그대로예요. 둘 다 `shown`을 보니 조건이 늘어도 고칠 것이 없어요.

```tsx
{shown.length === 0 && (
  <p className="mt-4 text-center text-amber-700">찾는 메뉴가 없어요</p>
)}
{shown.map((m) => (
  <MenuCard
    key={m.id}
    id={m.id}
    name={m.name}
    price={m.price}
    soldOut={m.soldOut}
    onAdd={onAdd}
  />
))}
```

커피를 누르고 품절 빼기를 체크하면 아메리카노와 모카 두 장이 남아요. 이 상태에서 모카의 담기를 눌러 위쪽 숫자가 장바구니 1잔이 되는지도 봐요. 0잔 그대로면 카드 줄에 `id`와 `onAdd`가 있는지 확인해요.

### 3. 메뉴판 완성하기 (6파트)

가격 조건을 담을 state를 더해요.

```tsx
const [maxPrice, setMaxPrice] = useState(10000);
```

`shown`을 만드는 `filter` 안에서는 가격을 묻는 줄을 더하고 `return` 줄을 바꿔요.

```tsx
const matchPrice = m.price <= maxPrice;
return matchName && matchCategory && matchSold && matchPrice;
```

`shown` 아래에 조건을 모두 처음으로 돌리는 `reset` 함수를 만들어요.

```tsx
function reset() {
  setKeyword("");
  setCategory("전체");
  setHideSold(false);
  setMaxPrice(10000);
}
```

분류 버튼과 품절 빼기 사이에 가격 버튼 두 개를 놓아요.

```tsx
<div className="mt-3 flex justify-center gap-2">
  <button
    className={maxPrice === 10000 ? activeBtn : idleBtn}
    onClick={() => setMaxPrice(10000)}
  >
    전체 가격
  </button>
  <button
    className={maxPrice === 5000 ? activeBtn : idleBtn}
    onClick={() => setMaxPrice(5000)}
  >
    5000원 이하
  </button>
</div>
```

개수 아래에는 조건 지우기 버튼을 놓아요. 누르면 방금 만든 `reset`이 불려요.

```tsx
<button
  className="mx-auto mt-4 block rounded-lg border border-amber-300 px-4 py-1 text-amber-900"
  onClick={reset}
>
  조건 지우기
</button>
```

디저트와 5000원 이하를 고르면 마들렌과 쿠키 두 장이 남고, 조건 지우기를 누르면 여덟 장이 돌아와요.

같은 `menus`에서 다른 조건으로 한 번 더 걸러 오늘의 추천을 만들어요. 원본이 그대로라서 걸러 낸 목록을 여러 개 만들어도 서로 섞이지 않아요. `picks`는 `shown` 아래에, 추천 글은 `<SearchBox />` 위에 적어요.

```tsx
const picks = menus.filter((m) => !m.soldOut && m.price <= 4500);
```

```tsx
<p className="mx-auto mt-4 max-w-sm rounded-xl bg-amber-100 px-4 py-2 text-center font-bold text-amber-900">
  오늘의 추천: {picks.map((m) => m.name).join(", ")}
</p>
```

추천에는 아메리카노와 쿠키가 나오고, 차를 눌러도 추천은 그대로예요. 다 만든 모양은 [React 12강의 시작 파일](../91-react-localstorage/start)에 있어요. 막히면 견줘 봐요.

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `npm run dev` | 개발 서버를 켜고 `http://localhost:5173`에서 화면을 봐요 |
| `menus.filter((m) => 조건)` | 조건이 `true`인 칸만 모은 새 배열을 만들어요 |
| `m.name.includes(keyword.trim())` | 이름에 검색어가 들어 있는지 물어요(앞뒤 공백은 지워요) |
| `category === "전체" \|\| m.category === category` | 전체이거나 분류가 같으면 통과시켜요 |
| `!hideSold \|\| !m.soldOut` | 품절 빼기를 안 눌렀거나 품절이 아니면 통과시켜요 |
| `return matchName && matchCategory && matchSold;` | 조건이 모두 `true`일 때만 남겨요 |
| `shown.length` | 걸러 낸 개수예요 |
| `shown.map((m) => ...)` | 걸러 낸 메뉴만 카드로 그려요 |

## 문제 해결

| 메시지 | 원인 | 해결 |
| --- | --- | --- |
| 카드가 하나도 안 나와요(오류 메시지 없음) | `filter` 함수에 `{ }`를 열고 `return`을 안 썼어요 | `return`을 쓰거나 `{ }` 없이 한 줄로 써요 |
| 걸러도 카드가 그대로예요 | `shown`을 만들고 `menus.map`으로 그렸어요 | `shown.map`으로 바꿔요 |
| 검색어를 지워도 메뉴가 안 돌아와요 | 걸러 낸 결과를 원본 state에 덮어썼어요 | 원본 `menus`는 두고 조건 state만 바꿔요 |
| 글자를 치면 한 번씩 늦게 걸러져요 | `shown`을 state에 담고 `set` 바로 다음 줄에서 `keyword`를 썼어요 | `shown`은 `const shown = menus.filter(...)`로 그릴 때 계산해요 |
| 담기를 눌러도 장바구니가 0잔이에요. Console에 `onAdd is not a function`이 나올 때도 있어요 | 카드를 그리는 줄에서 `id`나 `onAdd`를 빠뜨렸어요 | `id={m.id}`와 `onAdd={onAdd}`를 다시 적어요 |
| 검색어 끝에 공백이 있으면 0개예요 | `includes`가 공백도 글자로 찾아요 | `keyword.trim()`을 써요 |

## 강사용

<details>
<summary>파일 구조와 다시 만드는 법</summary>

```
start/             이 챕터를 시작할 때의 my-cafe 파일 (앞 챕터를 끝낸 모양)
slides/
  deck.json        슬라이드 순서와 파트 구분
  *.html           한 장에 한 파일 (1920×1080, 발표자 노트는 <aside>)
tools/
  pages.py         단계마다 my-cafe의 src 파일을 만들어요 (tools/pages/)
  demo.js          단계마다 Prettier, tsc, Vite 개발 서버, Chromium을 실제로 돌려 결과를 tools/out/에 저장해요
  node_demo.js     filter, includes 예제를 Node.js로 실행해 tools/out/node.json에 저장해요
  base.py          편집기, 브라우저, VS Code 그림
  gen.py, slides.py  장 생성
react-filter-slides.html   배포용 HTML
react-filter-slides.pdf    슬라이드 PDF
```

- 화면 캡처와 VS Code 밑줄 메시지는 `demo.js`가 실제로 실행한 값이에요. Vite 8.4.2, React 19.3.1, TypeScript 7.0.2, Tailwind CSS 4.3.5, Prettier 3.8.1, Chromium 158을 썼어요. Node.js는 v22.23.5로 돌렸고 수업은 Node.js 26이에요.
- 프로젝트는 `/Users/haneul/my-cafe`에서 실행했어요. VS Code 창 모양은 그림으로 그렸어요. 코드 칸은 저장할 때 Prettier가 정리한 모양이고, 긴 `className` 문자열은 `"…"`로 줄여 보여 줘요.
- 슬라이드의 화면과 `tools/pages`는 담기 버튼이 없는 카드(`name`, `price`, `soldOut`)로 만들었어요. 수강생은 10강의 `MenuCard`를 그대로 쓰고, `MenuList`에서 `id={m.id}`와 `onAdd={onAdd}`를 함께 넘겨요. `onAdd`만 더하고 `id`를 빼면 오류 글 없이 0잔 그대로예요.
- pandas와 SQL 비교 장(21쪽)의 코드는 데이터 분석 1강, SQL 1강에서 배운 모양을 나란히 적은 것이고 실행 결과는 넣지 않았어요.
- 7쪽 Console 줄이 두 번씩 찍히는 것은 개발 중 `StrictMode` 때문이에요(7강에서 설명).
- 15쪽 조건 표는 `node_demo.js`의 `truth` 예제를 Node.js로 실행한 출력이에요.
- 5파트 `return` 빠진 `filter`는 TypeScript가 오류로 알려 주지 않아요. 화면이 비는 것과 Node 출력 `0 3`으로 보여 줘요.

```bash
python3 tools/pages.py
node tools/demo.js
node tools/node_demo.js
python3 tools/gen.py slides
node ../tools/check.js slides shots
node ../tools/build_player.js slides react-filter-slides.html
node ../tools/export.js slides react-filter-slides.pdf
```

</details>

---

<!-- curriculum:nav -->

[← 이전: React 10강 · 함수를 props로 전달하기](../89-react-function-props) · [커리큘럼](../README.md) · [다음: React 12강 · localStorage에 데이터 저장하기 →](../91-react-localstorage)

<!-- /curriculum:nav -->
