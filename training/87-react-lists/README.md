# React 8강 · 리스트 렌더링 (map)

> 7강에서 메뉴 카드를 `<MenuCard name="라떼" price={5000} />`처럼 props로 받게 만들었어요. 그런데 메뉴가 20개면 이 줄도 20번 적어야 하고, 메뉴를 바꿀 때마다 화면 코드를 열어야 해요. 이번에는 메뉴 데이터를 `src/data/menu.ts`의 배열로 떼어 내고, 자바스크립트 5강에서 배운 `map`으로 카드를 한 번에 그려요. 목록에 붙이는 `key`가 왜 필요한지, 품절 메뉴를 빼거나 표시하는 법도 같이 봐요. 실습은 2강에서 만든 `~/my-cafe`를 이어서 고쳐요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/87-react-lists/react-lists-slides.html) · [PDF 받기](https://axroadmap.com/decks/87-react-lists/react-lists-slides.pdf) | [React 7강 · props로 데이터 전달하기](../86-react-props) | [React 9강 · useState와 useEffect](../88-react-state-effect) |

<!-- /curriculum:top -->

## 학습 목표

- 같은 컴포넌트를 줄마다 복사하면 무엇이 불편한지 말할 수 있어요.
- 메뉴 데이터를 `src/data/menu.ts`에 타입과 배열로 적고 `import { menus }`로 가져올 수 있어요.
- JSX의 `{ }` 안에서 `menus.map((m) => <MenuCard ... />)`로 카드를 배열 칸 수만큼 그릴 수 있어요.
- 화살표 함수 몸통 두 가지(`=> 값`과 `=> { return 값; }`)의 차이와, 객체를 바로 돌려줄 때 `({ })`로 감싸는 까닭을 알아요.
- `key`가 하는 일을 알고, `index` 대신 데이터의 `id`를 `key`로 써야 하는 까닭을 실제 화면으로 설명할 수 있어요.
- `filter`로 품절 메뉴를 빼고 그리고, `&&`와 삼항 연산자로 품절 배지와 안내 글을 골라 그릴 수 있어요.
- `Each child in a list should have a unique "key" prop.`, `Encountered two children with the same key`, `Type 'void[]' is not assignable to type 'ReactNode'.` 같은 메시지를 읽고 고칠 수 있어요.

## 시작하기 전에

- 2강에서 만든 `~/my-cafe`(Vite, React, TypeScript)와 5강의 Tailwind 설정, 6강의 `components` 폴더(`Header`, `MenuList`, `Footer`, `OrderButton`), 7강의 `MenuCard`(props `name`, `price`)를 그대로 써요. 앞 강의 파일이 없거나 다르면 [시작 파일](./start/)을 받아 `my-cafe` 폴더에 덮어써요. `my-cafe`부터 새로 만든다면 [2강 실습 1~2번](../81-vite-react)을 하고 `npm install tailwindcss @tailwindcss/vite`를 친 다음에 덮어써요.
- 7강에서 더한 사이즈와 커피 구역은 이번에 빼요. 3번과 4번 코드로 바꾸면 화면에서 사라져요. `MenuSection.tsx`는 쓰지 않지만 그대로 둬도 돼요.
- VS Code에서 `my-cafe` 폴더를 열고 터미널에서 `npm run dev`를 켜 둔 채 `http://localhost:5173`을 브라우저로 봐요. Console은 F12(Mac `Cmd+Option+I`)로 열어요.
- 파일은 저장할 때 Prettier가 정리해요(큰따옴표, 세미콜론, 긴 줄 나누기).
- 자바스크립트 5강의 `map` `filter`와 객체 배열, 자바스크립트 4강의 화살표 함수, 자바스크립트 6강의 `reduce`, 자바스크립트 2강의 `&&`와 삼항 연산자, 4강의 `type`을 이어서 써요.
- 버튼을 눌러 화면을 바꾸는 state(`useState`)는 다음 챕터에서 배워요. 이 챕터는 데이터 파일을 고치고 저장해서 화면을 바꿔요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 들어가기 | 1~2 | 표지, 순서 |
| 1 · 왜 map인가요 | 3~5 | `MenuCard` 20줄, 줄마다 같은 모양과 다른 값, 데이터 배열이 map을 지나 카드 배열이 되는 큰 그림 |
| 2 · 배열을 map으로 그려요 | 6~16 | 자바스크립트 5강의 map 다시 보기, 이름 세 개로 `<p>` 그리기와 key 경고, `key` 붙이기, 객체 배열과 `m.name`, map이 칸마다 도는 순서, 화살표 함수 몸통 두 가지, `({ })`, reduce와 언제 어느 쪽을 쓰는지, `src/data/menu.ts`로 떼어 내기, 한 줄 더해 카드 넷, 자바스크립트 8강의 반복문과 비교 |
| 3 · key 제대로 쓰기 | 17~20 | key로 짝을 짓는 그림, index를 key로 쓰면 글자가 엉뚱한 카드로 가는 실제 화면, id를 key로 쓰면 따라가는 화면, key로 쓸 값 고르기 |
| 4 · 골라서 그려요 | 21~25 | `soldOut` 칸 더하기와 TypeScript 알림, `filter`로 빼고 그리기, `&&`로 품절 배지, 삼항으로 버튼 대신 안내 글, 세 가지 비교 |
| 5 · 오류와 함정 | 26~30 | `{ }` 몸통에 빠진 `return`, `{ }` 없이 적은 map, 겹친 key, 엉뚱한 자리의 key, `&&` 앞의 숫자 0 |
| 6 · 실제 상황 | 31~33 | 디저트 목록, 공지 글 목록, 주문할 수 있는 메뉴 수 세기 |
| 정리 | 34~36 | 막힐 때, 언제 무엇을 쓰는지와 다음에 배울 useState, 한 장 요약 |

## 핵심 개념

```mermaid
flowchart TB
    A["src/data/menu.ts<br/>menus 배열 (데이터)"] -->|"menus.map((m) =#gt;<br/>#lt;MenuCard key={m.id} ... /#gt;)"| B["src/components/<br/>MenuList.tsx"]:::hot
    B -->|"카드 배열을 React가<br/>차례로 그려요"| C["화면<br/>아메리카노 / 라떼 품절 / 모카 / 녹차"]
```

- 모양(`MenuCard`)은 한 번만 적고, 값은 데이터 배열에 모아요. `map`이 배열의 칸마다 카드 하나를 돌려주고, JSX `{ }` 안에 놓인 카드 배열을 React가 차례로 그려요.
- 화살표 함수 뒤에 값을 바로 두면 그 값을 돌려줘요. `{ }`로 열면 여러 줄을 쓸 수 있지만 `return`을 꼭 적어요. JSX가 여러 줄이면 `( )`로 묶어서 바로 돌려줘요. 객체를 바로 돌려줄 때는 `({ name: m.name })`처럼 소괄호로 감싸요.
- `key`는 목록 안에서 서로 겹치지 않는 값이고, map이 돌려주는 맨 바깥 태그에 적어요. 목록이 바뀌면 React는 key가 같은 카드끼리 짝을 지어요. 데이터에 붙은 `id`를 쓰고, 순서가 바뀔 수 있는 목록에는 `index`를 쓰지 않아요.
- 골라 그리기는 세 가지예요. 목록에서 아예 빼려면 `filter`, 있거나 없거나는 `&&`, 둘 중 하나는 삼항 연산자 `? :`를 써요. `&&` 앞에 숫자가 오면 0이 화면에 찍히니 `count > 0 &&`처럼 참 거짓으로 적어요.

## 실습

### 1. 개발 서버 켜기

```bash
cd ~/my-cafe
npm run dev
```

서버를 켜 둔 채로 파일을 저장하면 브라우저가 바로 바뀌어요.

### 2. 메뉴 데이터 파일 만들기

탐색기에서 `src` 폴더를 오른쪽 클릭(Mac은 control을 누른 채 클릭)하고 New Folder로 `data`를 만들어요. 그 안에 New File로 `menu.ts`를 만들어요. JSX가 없는 파일이라 끝이 `.ts`예요.

`src/data/menu.ts`

```tsx
export type Menu = {
  id: number;
  name: string;
  price: number;
  soldOut: boolean;
};

export const menus: Menu[] = [
  { id: 1, name: "아메리카노", price: 4500, soldOut: false },
  { id: 2, name: "라떼", price: 5000, soldOut: true },
  { id: 3, name: "모카", price: 5500, soldOut: false },
  { id: 4, name: "녹차", price: 4800, soldOut: false },
];
```

### 3. map으로 카드 그리기

`src/components/MenuList.tsx`를 아래처럼 바꿔요. `menus`는 이름 붙여 내보냈으니 중괄호로 가져와요(6강).

```tsx
import MenuCard from "./MenuCard";
import { menus } from "../data/menu";

function MenuList() {
  return (
    <section>
      {menus.map((m) => (
        <MenuCard
          key={m.id}
          name={m.name}
          price={m.price}
          soldOut={m.soldOut}
        />
      ))}
    </section>
  );
}

export default MenuList;
```

저장하면 카드가 네 장 나와요. `soldOut` 아래에 생기는 빨간 밑줄은 4번에서 `MenuCard`가 `soldOut`을 받으면 없어져요.

### 4. 품절 배지와 안내 글

`src/components/MenuCard.tsx`의 props에 `soldOut: boolean`을 더하고, 이름 옆 배지는 `&&`, 버튼 자리는 삼항 연산자로 골라 그려요.

```tsx
import OrderButton from "./OrderButton";

type MenuCardProps = {
  name: string;
  price: number;
  soldOut: boolean;
};

function MenuCard({ name, price, soldOut }: MenuCardProps) {
  return (
    <div className="mx-auto mt-6 max-w-sm rounded-2xl border border-amber-200 bg-white p-6 shadow-md hover:bg-amber-100">
      <h2 className="text-2xl font-bold text-amber-900">
        {name}
        {soldOut && (
          <span className="ml-2 rounded-full bg-red-100 px-3 py-1 text-sm font-bold text-red-700">
            품절
          </span>
        )}
      </h2>
      <p className="mt-2 text-lg text-amber-700">{price}원</p>
      {soldOut ? (
        <p className="mt-4 font-bold text-gray-400">오늘은 품절이에요</p>
      ) : (
        <OrderButton />
      )}
    </div>
  );
}

export default MenuCard;
```

저장하면 라떼 카드에만 품절 배지가 붙고, 담기 버튼 대신 "오늘은 품절이에요"가 나와요.

### 5. 품절 메뉴를 아예 빼 보기

`MenuList.tsx`의 `menus.map`을 `menus.filter((m) => !m.soldOut).map`으로 바꾸면 라떼 카드가 사라져요. 확인했으면 되돌려 둬요.

```tsx
{menus
  .filter((m) => !m.soldOut)
  .map((m) => (
    <MenuCard key={m.id} name={m.name} price={m.price} soldOut={m.soldOut} />
  ))}
```

### 6. 화살표 함수 몸통 비교 (Node로 확인)

자바스크립트 1강의 `~/js-basics/main.js`에 아래를 적고 `node main.js`로 실행해요.

```javascript
const menus = [
  { id: 1, name: "아메리카노", price: 4500 },
  { id: 2, name: "라떼", price: 5000 },
  { id: 3, name: "모카", price: 5500 },
];

const a = menus.map((m) => m.name);
const b = menus.map((m) => {
  return m.name;
});
const c = menus.map((m) => {
  m.name;
});
console.log(a);
console.log(b);
console.log(c);
```

```
[ '아메리카노', '라떼', '모카' ]
[ '아메리카노', '라떼', '모카' ]
[ undefined, undefined, undefined ]
```

`c`는 `{ }`로 열고 `return`을 빼서 돌려준 값이 없어요.

### 7. 더 해 보기: 디저트 목록

31쪽의 디저트 목록이에요. `src/data/menu.ts` 맨 아래에 배열을 하나 더해요.

```tsx
export const desserts: Menu[] = [
  { id: 101, name: "치즈케이크", price: 6000, soldOut: false },
  { id: 102, name: "쿠키", price: 3000, soldOut: false },
];
```

`src/components/DessertList.tsx`

```tsx
import MenuCard from "./MenuCard";
import { desserts } from "../data/menu";

function DessertList() {
  return (
    <section>
      <h2 className="mt-10 text-center text-3xl font-bold text-amber-900">
        디저트
      </h2>
      {desserts.map((m) => (
        <MenuCard
          key={m.id}
          name={m.name}
          price={m.price}
          soldOut={m.soldOut}
        />
      ))}
    </section>
  );
}

export default DessertList;
```

`App.tsx`에 `import DessertList from "./components/DessertList";`를 더하고 `<MenuList />` 바로 아래에 `<DessertList />`를 놓아요. 메뉴 아래에 치즈케이크와 쿠키 카드가 나와요.

9강은 4번까지 한 모양에서 시작해요. 해 봤으면 `App.tsx`에 더한 두 줄을 빼고 `DessertList.tsx`를 지워요. 남겨 두면 10강에서 카드에 새 props를 더한 뒤 `npm run build`가 이 파일 때문에 멈춰요. `desserts` 배열은 남겨도 돼요.

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `npm run dev` | 개발 서버를 켜고 `http://localhost:5173`에서 화면을 봐요 |
| `export const menus: Menu[] = [ ... ];` | 메뉴 데이터를 배열로 내보내요 |
| `import { menus } from "../data/menu";` | 데이터 배열을 가져와요 |
| `{menus.map((m) => <MenuCard key={m.id} name={m.name} />)}` | 배열 칸마다 카드를 하나씩 그려요 |
| `(m) => { return 값; }` | 여러 줄 몸통에서 값을 돌려줘요 |
| `(m) => ({ name: m.name })` | 객체를 바로 돌려줘요 |
| `menus.filter((m) => !m.soldOut).map(...)` | 품절 메뉴를 빼고 그려요 |
| `{soldOut && <span>품절</span>}` | 참일 때만 그려요 |
| `{soldOut ? <p>품절</p> : <OrderButton />}` | 둘 중 하나를 그려요 |

## 문제 해결

| 메시지 | 원인 | 해결 |
| --- | --- | --- |
| `Each child in a list should have a unique "key" prop.`(Console) | map이 돌려주는 태그에 `key`가 없거나 안쪽 태그에 붙였어요 | map이 돌려주는 맨 바깥 태그에 `key={m.id}`를 적어요 |
| ``Encountered two children with the same key, `2`.`` | 데이터의 `id`가 겹쳐요 | 겹치지 않게 번호를 고쳐요 |
| ``[PARSE_ERROR] Unexpected token. Did you mean `{'>'}` or `&gt;`?``(Vite 빨간 화면) | 태그 사이에 map을 `{ }` 없이 적었어요 | `{menus.map(...)}`처럼 중괄호로 감싸요 |
| `Type 'void[]' is not assignable to type 'ReactNode'.`(VS Code 빨간 밑줄), 카드가 하나도 안 나와요 | 화살표 뒤를 `{ }`로 열고 `return`을 빠뜨렸어요 | `( )`로 바꾸거나 `return`을 적어요 |
| `Property 'soldOut' is missing in type ... but required in type 'Menu'.` | 데이터 한 줄에 칸이 빠졌어요 | 그 줄에 `soldOut: false`를 적어요 |
| 화면 위쪽에 0이 찍혀요 | `&&` 앞이 숫자 0이에요 | `count > 0 &&`처럼 참 거짓으로 적어요 |
| 입력한 글자가 다른 카드로 옮겨 가요 | `key={index}`를 썼는데 목록 순서가 바뀌었어요 | 데이터의 `id`를 key로 써요 |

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
  arrow/           화살표 함수 몸통 비교에 쓴 main.js (node main.js로 실행)
  base.py          편집기, 탐색기, 브라우저, Console, Vite 오류 화면 그림
  gen.py           장 생성 (slides.py, slides2.py, slides_arrow.py, slides3.py를 차례로 실행)
react-lists-slides.html   배포용 HTML
react-lists-slides.pdf    슬라이드 PDF
start/                    실습을 시작할 때의 my-cafe 파일 (7강 끝)
```

- 화면 캡처, Console, Vite 빨간 화면, VS Code 빨간 밑줄 메시지는 모두 `demo.js`가 실제로 실행한 값이에요. Node.js v22.23.5, create-vite 9.4.0(Vite 8.4.1), React 19.3.1, TypeScript 7.0.2, Tailwind CSS 4.3.5, Prettier 3.8.1, Chromium 158을 썼어요. 수업은 Node.js 26을 쓰지만 화면에 나오는 결과는 같아요.
- index와 id를 key로 쓸 때의 차이는 state 없이 보여 주려고 카드마다 입력칸을 붙이고, 라떼 카드에 글자를 친 뒤 `menu.ts` 맨 앞에 콜드브루를 넣어 저장(Vite HMR)한 화면을 찍었어요.
- 화살표 함수 몸통 비교 3장(11~13쪽)은 강사 요청으로 넣었어요. 자바스크립트 4강, 5강, 6강에서 배운 내용을 map과 reduce로 다시 봐요.
- useState, useEffect, 이벤트, 서버에서 데이터 받기(fetch)는 넣지 않았어요.

```bash
python3 tools/pages.py
PROJ=/Users/haneul/my-cafe node tools/demo.js
python3 tools/gen.py slides
node ../tools/check.js slides shots
node ../tools/boxcheck.js slides
node ../tools/build_player.js slides react-lists-slides.html
node ../tools/export.js slides react-lists-slides.pdf
```

</details>

---

<!-- curriculum:nav -->

[← 이전: React 7강 · props로 데이터 전달하기](../86-react-props) · [커리큘럼](../README.md) · [다음: React 9강 · useState와 useEffect →](../88-react-state-effect)

<!-- /curriculum:nav -->
