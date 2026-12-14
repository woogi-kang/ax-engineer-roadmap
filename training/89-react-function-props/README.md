# 89 · React 10: 부모 함수를 자식에서 부르기

> 88에서는 카드마다 `useState`로 잔 수를 따로 셌어요. 그런데 `Header`에 "장바구니 3잔"처럼 모두 합친 숫자를 띄우려니 아는 컴포넌트가 하나도 없어요. 이번에는 장바구니 state를 부모인 `App`에 두고, `App`이 만든 함수를 props로 `MenuList`에 넘겨요. `MenuList`는 받은 함수를 그대로 카드에 건네요. 카드는 담기를 누르면 받은 함수를 불러 알리기만 해요. 끝에는 86의 props, 87의 `map`, 88의 `useState`를 모아 작은 카페 앱을 완성해요. 실습은 81에서 만든 `~/my-cafe`를 이어서 고쳐요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://woogi-kang.github.io/fullstack-ax-ai-engineer/89-react-function-props/react-function-props-slides.html) · [PDF 받기](https://woogi-kang.github.io/fullstack-ax-ai-engineer/89-react-function-props/react-function-props-slides.pdf) | [88 · React 9: useState와 useEffect](../88-react-state-effect) | [90 · React 11: filter로 메뉴 걸러 보여 주기](../90-react-filter) |

<!-- /curriculum:top -->

## 학습 목표

- 자식 안에 만든 state를 부모에서 쓸 수 없는 까닭을 말할 수 있어요.
- 여러 컴포넌트가 같이 보는 값을 그 컴포넌트들을 모두 그리는 가장 가까운 부모에 둘 수 있어요.
- 부모가 만든 함수를 `onAdd={handleAdd}`처럼 괄호 없이 props로 넘길 수 있어요.
- props 타입에 `onAdd: () => void`, `onAdd: (id: number) => void`처럼 함수 모양을 적을 수 있어요.
- 버튼에 `onClick={onAdd}`와 `onClick={() => onAdd(id)}`를 언제 쓰는지 구별해요.
- `onAdd={handleAdd()}`, `onClick={onAdd(id)}`처럼 괄호를 붙이면 그리는 동안 실행된다는 것을 알아요.
- 받는 쪽 이름은 `on~`, 넘기는 함수 이름은 `handle~`로 짓는 약속을 지킬 수 있어요.
- `Too many re-renders`, `Cannot update a component`, `Property 'onAdd' is missing`, `Expected 0 arguments, but got 1` 같은 메시지를 읽고 고칠 수 있어요.

## 시작하기 전에

- 81의 `~/my-cafe`(Vite, React, TypeScript)와 84의 Tailwind 설정을 그대로 써요. VS Code에서 `my-cafe` 폴더를 열고 터미널에서 `npm run dev`를 켜 둔 채 `http://localhost:5173`을 봐요.
- 86의 props(`MenuCard`에 `name`, `price`, `soldOut` 넘기기), 87의 `src/data/menu.ts`와 `menus.map`, 88의 `useState`와 배열 state(`useState<string[]>([])`처럼 꺾쇠로 타입 적기)를 배운 것으로 써요.
- 69의 콜백(함수를 괄호 없이 넘기기), 75의 `addEventListener`, 71의 `find` `reduce`, 70의 `filter`, 77의 펼치기 `...`를 이어서 생각해요.
- 파일은 저장할 때 Prettier가 정리해요(큰따옴표와 세미콜론).
- 서버에서 메뉴를 받아 오는 `fetch`는 아직 배우지 않았어요. 메뉴는 87처럼 `menu.ts` 파일에 적어 둔 배열을 써요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 들어가기 | 1~2 | 표지, 순서 |
| 1 · 왜 부모가 갖나요 | 3~8 | 카드마다 따로 센 잔 수, `Header`에서 `qty`를 쓰면 나는 `Cannot find name 'qty'`, 값은 아래로 부탁은 위로 가는 큰 그림, App이 `count`와 `handleAdd`를 만들어 넘기기, `MenuList`가 받은 `onAdd`를 카드에 그대로 건네기, 카드가 `onClick={onAdd}`로 붙이기 |
| 2 · 함수를 props로 넘기기 | 9~12 | `onAdd: () => void` 읽기, 69 75와 같은 이름만 넘기기, `handleAdd()`로 괄호를 붙이면 나는 `Too many re-renders`, `on~`과 `handle~` 이름 약속 |
| 3 · 값을 들고 부르기 | 13~17 | 세 카드가 같은 줄을 찍는 Console, `() => onAdd(id)`, 그릴 때와 누를 때 비교표, 한 번 누르면 일어나는 다섯 단계, 장바구니 배열과 합계 |
| 4 · state는 누가 갖나요 | 18~20 | 카드와 장바구니가 같이 보는 값, 어디에 둘지 묻는 두 질문과 88 비교(검색어는 `MenuList`에 그대로), 69 75 89 나란히 보기 |
| 5 · 오류와 함정 | 21~24 | 카드에서 `onClick={onAdd(id)}`, `MenuList`에서 빠뜨린 `onAdd`, `MenuCard`에 붙인 `onClick`, 타입의 빈 괄호 |
| 6 · 실제 상황 | 25~27 | `Cart` 컴포넌트로 장바구니 목록 보여 주기, 빼기와 비우기, 86~89를 모은 작은 카페 앱 |
| 정리 | 28~30 | 막힐 때, 이럴 때 이렇게, 한 장 요약 |

## 핵심 개념

```
App            cart · handleAdd          (state와 바꾸는 함수는 부모에)
 ├─ Header     ↓ count
 ├─ MenuList   ↓ onAdd={handleAdd}       (검색어 keyword는 MenuList 안에)
 │   └─ MenuCard × 4   ↓ onAdd={onAdd}   (받은 함수를 그대로 건네요)
 │                     ↑ onAdd(id)         (카드는 불러서 알리기만)
 └─ Footer
```

- 자식 안에서 만든 state는 그 컴포넌트 함수 안의 변수라서 부모가 못 봐요(69의 지역 변수와 같아요). 여러 컴포넌트가 같이 보는 값은 그 컴포넌트들을 모두 그리는 가장 가까운 부모에 둬요.
- 함수도 값이라서 props로 넘길 수 있어요. 넘길 때는 `onAdd={handleAdd}`처럼 괄호 없이 이름만 적어요. `handleAdd()`라고 적으면 그리는 순간 실행돼요.
- 가운데 컴포넌트(`MenuList`)는 받은 함수를 `onAdd={onAdd}`로 그대로 아래에 넘겨요. 이 한 줄이 빠지면 카드는 함수를 못 받아요.
- 받는 쪽 타입에는 함수 모양을 적어요. `() => void`는 넘기는 값도 돌려주는 값도 없는 함수, `(id: number) => void`는 숫자 하나를 받는 함수예요.
- 값 없이 알릴 때는 `onClick={onAdd}`, 번호를 들고 알릴 때는 `onClick={() => onAdd(id)}`처럼 화살표 함수로 감싸요. 감싸지 않은 `onClick={onAdd(id)}`는 그리는 동안 실행돼요.
- 받는 쪽 이름은 `on~`(`onAdd`, `onRemove`), 넘기는 함수는 `handle~`(`handleAdd`)로 지어요. `setKeyword`처럼 set 함수를 그대로 넘겨도 돼요.
- 자식은 state를 직접 바꾸지 않아요. 바꾸는 코드는 모두 부모에 있어서 고칠 곳이 한 군데예요.

## 실습

### 1. 개발 서버 켜기

```bash
cd ~/my-cafe
npm run dev
```

브라우저에서 `http://localhost:5173`을 열어 두고, 파일을 저장할 때마다 화면이 바뀌는지 봐요. 88을 끝낸 `App.tsx`(`Header`, `MenuList`, `Footer`)에서 시작해요.

### 2. 함수를 넘기고 부르기 (1~2파트)

`src/App.tsx`에서 숫자와 바꾸는 함수를 만들고 `MenuList`에 넘겨요.

```tsx
import { useState } from "react";
import Header from "./components/Header";
import MenuList from "./components/MenuList";
import Footer from "./components/Footer";

function App() {
  const [count, setCount] = useState(0);

  function handleAdd() {
    setCount(count + 1);
  }

  return (
    <main className="min-h-screen bg-amber-50 p-10">
      <Header count={count} />
      <MenuList onAdd={handleAdd} />
      <Footer />
    </main>
  );
}

export default App;
```

`src/components/Header.tsx`는 `type HeaderProps = { count: number };`를 더하고 `장바구니 {count}잔`을 보여 줘요. `src/components/MenuList.tsx`는 타입에 `onAdd: () => void;`를 적고, 카드를 그리는 줄에 `onAdd={onAdd}`를 더해요.

```tsx
type MenuListProps = {
  onAdd: () => void;
};

function MenuList({ onAdd }: MenuListProps) {
```

`src/components/MenuCard.tsx`도 타입에 `onAdd: () => void;`를 더하고, 담기 버튼에 `onClick={onAdd}`를 붙여요. 아메리카노 담기를 두 번, 모카 담기를 한 번 누르면 위쪽 숫자가 3잔이 돼요.

### 3. 번호를 들고 부르기 (3파트)

`MenuList`에서 카드에 `id={m.id}`를 넘기고, `MenuList`와 `MenuCard`의 타입을 둘 다 `onAdd: (id: number) => void;`로 바꾼 뒤 카드 버튼을 `onClick={() => onAdd(id)}`로 고쳐요. `App`은 `count` 대신 장바구니 배열을 가져요.

```tsx
const [cart, setCart] = useState<Menu[]>([]);

function handleAdd(id: number) {
  const menu = menus.find((m) => m.id === id);
  if (menu) {
    setCart([...cart, menu]);
  }
}

const total = cart.reduce((sum, m) => sum + m.price, 0);
```

`Menu` 타입과 `menus`는 `import { menus, type Menu } from "./data/menu";`로 가져오고, `Header`에는 `count={cart.length}`를 넘겨요. 아메리카노, 모카, 녹차를 하나씩 담으면 이렇게 보여요.

```
장바구니 3잔
합계 14800원
```

### 4. 작은 카페 앱 완성 (6파트)

`src/components`에 `SearchBox.tsx`, `Cart.tsx`를 만들고, `MenuList`의 검색 칸을 `SearchBox`로 바꿔요. `menu.ts`(87), `Footer.tsx`(85), `Header.tsx`(2번)는 그대로 쓰고, `MenuCard.tsx`는 3번에서 고친 모양이에요. 아래는 실제로 실행한 코드예요.

`src/components/SearchBox.tsx`

```tsx
type SearchBoxProps = {
  keyword: string;
  onSearch: (text: string) => void;
};

function SearchBox({ keyword, onSearch }: SearchBoxProps) {
  return (
    <input
      className="mx-auto mt-6 block w-full max-w-sm rounded-lg border border-amber-300 bg-white px-4 py-2"
      placeholder="메뉴 찾기"
      value={keyword}
      onChange={(e) => onSearch(e.target.value)}
    />
  );
}

export default SearchBox;
```

`src/components/MenuList.tsx`

```tsx
import { useEffect, useState } from "react";
import MenuCard from "./MenuCard";
import SearchBox from "./SearchBox";
import { menus } from "../data/menu";

type MenuListProps = {
  onAdd: (id: number) => void;
};

function MenuList({ onAdd }: MenuListProps) {
  const [keyword, setKeyword] = useState("");
  const shown = menus.filter((m) => m.name.includes(keyword));

  useEffect(() => {
    document.title = keyword ? `${keyword} 찾는 중 - 우리 카페` : "우리 카페";
  }, [keyword]);

  return (
    <section>
      <SearchBox keyword={keyword} onSearch={setKeyword} />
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
    </section>
  );
}

export default MenuList;
```

`src/components/Cart.tsx`

```tsx
export type CartItem = {
  id: number;
  name: string;
  price: number;
  qty: number;
};

type CartProps = {
  items: CartItem[];
  onRemove: (id: number) => void;
  onClear: () => void;
};

function Cart({ items, onRemove, onClear }: CartProps) {
  const total = items.reduce((sum, c) => sum + c.price * c.qty, 0);

  return (
    <section className="mx-auto mt-6 max-w-sm rounded-2xl bg-white p-6 shadow-md">
      <h2 className="text-2xl font-bold text-amber-900">장바구니</h2>
      {items.length === 0 && (
        <p className="mt-2 text-amber-700">아직 담은 메뉴가 없어요</p>
      )}
      <ul>
        {items.map((c) => (
          <li key={c.id} className="mt-3 text-lg">
            {c.name} × {c.qty} · {c.price * c.qty}원
            <button
              className="ml-3 rounded-full bg-amber-200 px-3 py-1 text-sm font-bold text-amber-900"
              onClick={() => onRemove(c.id)}
            >
              빼기
            </button>
          </li>
        ))}
      </ul>
      <p className="mt-4 text-xl font-bold text-amber-900">합계 {total}원</p>
      <button
        className="mt-4 rounded-full bg-amber-900 px-5 py-2 font-bold text-white"
        onClick={onClear}
      >
        비우기
      </button>
    </section>
  );
}

export default Cart;
```

`src/App.tsx`

```tsx
import { useState } from "react";
import Header from "./components/Header";
import MenuList from "./components/MenuList";
import Cart, { type CartItem } from "./components/Cart";
import Footer from "./components/Footer";
import { menus } from "./data/menu";

function App() {
  const [cart, setCart] = useState<CartItem[]>([]);

  function handleAdd(id: number) {
    const inCart = cart.find((c) => c.id === id);
    if (inCart) {
      setCart(cart.map((c) => (c.id === id ? { ...c, qty: c.qty + 1 } : c)));
      return;
    }
    const menu = menus.find((m) => m.id === id);
    if (menu) {
      setCart([
        ...cart,
        { id: menu.id, name: menu.name, price: menu.price, qty: 1 },
      ]);
    }
  }

  function handleRemove(id: number) {
    setCart(cart.filter((c) => c.id !== id));
  }

  function handleClear() {
    setCart([]);
  }

  const count = cart.reduce((sum, c) => sum + c.qty, 0);

  return (
    <main className="min-h-screen bg-amber-50 p-10">
      <Header count={count} />
      <MenuList onAdd={handleAdd} />
      <Cart items={cart} onRemove={handleRemove} onClear={handleClear} />
      <Footer />
    </main>
  );
}

export default App;
```

아메리카노를 두 번, 모카를 한 번 담고 검색 칸에 `라`를 치면 메뉴는 라떼만 남고 장바구니는 그대로예요. 검색어는 `MenuList` 안의 state라서 `App`의 장바구니와 따로 움직여요.

```
장바구니 3잔
아메리카노 × 2 · 9000원
모카 × 1 · 5500원
합계 14500원
```

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `npm run dev` | 개발 서버를 켜고 `http://localhost:5173`에서 화면을 봐요 |
| `onAdd={handleAdd}` | 부모가 만든 함수를 괄호 없이 props로 넘겨요 |
| `onAdd={onAdd}` | 가운데 컴포넌트가 받은 함수를 그대로 아래로 넘겨요 |
| `onAdd: () => void;` | 값 없이 부르는 함수를 받는다고 타입에 적어요 |
| `onAdd: (id: number) => void;` | 숫자 하나를 넣어 부르는 함수를 받는다고 적어요 |
| `onClick={onAdd}` | 누르면 받은 함수를 값 없이 불러요 |
| `onClick={() => onAdd(id)}` | 누르면 번호를 넣어 불러요 |
| `onSearch={setKeyword}` | set 함수를 그대로 넘겨요 |

## 문제 해결

| 메시지 | 원인 | 해결 |
| --- | --- | --- |
| `Cannot find name 'qty'.`(VS Code), `qty is not defined`(Console, 화면이 하얘요) | 자식 안에서 만든 state를 부모에서 썼어요 | state를 부모로 옮기고 자식에는 props로 넘겨요 |
| `Too many re-renders. React limits the number of renders to prevent an infinite loop.` | `onAdd={handleAdd()}`처럼 괄호를 붙여 그리는 동안 실행했어요 | `onAdd={handleAdd}`로 괄호를 빼요 |
| `` Cannot update a component (`App`) while rendering a different component (`MenuCard`) ``, Console이 멈추지 않아요 | 카드 버튼에 `onClick={onAdd(id)}`라고 적었어요 | `onClick={() => onAdd(id)}`로 감싸요 |
| `Property 'onAdd' is missing in type ... but required in type 'MenuCardProps'.` | `MenuList`가 카드에 함수를 건네지 않았어요. 눌러도 아무 일이 없어요 | `MenuList`에서 `<MenuCard ... onAdd={onAdd} />`를 넣어요 |
| `Property 'onClick' does not exist on type 'IntrinsicAttributes & MenuCardProps'.` | 타입에 없는 이름으로 넘겼어요 | 타입에 적은 이름 `onAdd`로 넘겨요 |
| `Expected 0 arguments, but got 1.` | 타입은 `() => void`인데 `onAdd(id)`로 불렀어요 | 타입을 `(id: number) => void`로 고쳐요 |

## 강사용

<details>
<summary>파일 구조와 다시 만드는 법</summary>

```
slides/
  deck.json        슬라이드 순서와 파트 구분
  *.html           한 장에 한 파일 (1920×1080, 발표자 노트는 <aside>)
tools/
  pages.py         단계마다 my-cafe의 src 파일을 만들어요 (tools/pages/)
  demo.js          단계마다 Prettier, tsc, Vite 개발 서버, Chromium을 실제로 돌려 결과를 tools/out/에 저장해요
  base.py          편집기, 브라우저, Console, VS Code 밑줄 메시지 그림
  gen.py           장 생성 (slides.py, slides2.py를 차례로 실행)
react-function-props-slides.html   배포용 HTML
react-function-props-slides.pdf    슬라이드 PDF
```

- 화면 캡처, Console, VS Code 빨간 밑줄 메시지는 모두 `demo.js`가 실제로 실행한 값이에요. Node.js v26.14.0, Vite 8.4.1, React 19.3.1, TypeScript 7.0.2, Tailwind CSS 4.3.5, Prettier 3.8.1, Chromium 158을 썼어요.
- 프로젝트는 `/Users/haneul/my-cafe`에 두고 실행했어요. VS Code 창 모양은 그림으로 그렸어요.
- `onClick={onAdd(id)}` 장의 Console 줄 수는 페이지를 연 뒤 2초 남짓 동안 찍힌 수라서 실행할 때마다 달라요.
- 이 덱은 86 `MenuCard`(name, price, soldOut), 87 `menu.ts`, 88의 끝 코드(`Header`, `MenuList`에 검색어 state, `Footer`, 카드 안 `qty` state)를 그대로 이어 써요. 88의 끝 코드가 바뀌면 `tools/pages.py`의 카드와 MenuList를 같이 고쳐요.

```bash
python3 tools/pages.py
node tools/demo.js
python3 tools/gen.py slides
node ../tools/check.js slides shots
node ../tools/build_player.js slides react-function-props-slides.html
node ../tools/export.js slides react-function-props-slides.pdf
```

</details>

---

<!-- curriculum:nav -->

[← 이전: 88 · React 9: useState와 useEffect](../88-react-state-effect) · [커리큘럼](../README.md) · [다음: 90 · React 11: filter로 메뉴 걸러 보여 주기 →](../90-react-filter)

<!-- /curriculum:nav -->
