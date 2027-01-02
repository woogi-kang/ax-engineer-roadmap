# React 9강 · useState와 useEffect

> 8강에서 메뉴 배열을 `map`으로 그려 카드 네 장을 만들었어요. 이번에는 카드마다 + 버튼을 달아 몇 잔인지 세어 봐요. 그냥 변수를 올려서는 화면이 바뀌지 않아서, React가 기억하는 값인 state(`useState`)를 써요. 검색창의 글자도 state에 담아 메뉴를 거르고, 화면을 그린 다음에 할 일(탭 제목, 타이머)은 `useEffect`에 맡겨요. 실습은 2강에서 만든 `~/my-cafe`를 이어서 고쳐요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/88-react-state-effect/react-state-effect-slides.html) · [PDF 받기](https://axroadmap.com/decks/88-react-state-effect/react-state-effect-slides.pdf) | [React 8강 · 리스트 렌더링 (map)](../87-react-lists) | [React 10강 · 함수를 props로 전달하기](../89-react-function-props) |

<!-- /curriculum:top -->

## 학습 목표

- 그냥 변수(`let`)를 바꾸면 화면이 그대로인 까닭을 말할 수 있어요. React는 컴포넌트 함수를 다시 불러서 화면을 그려요.
- `use`로 시작하는 React 함수를 hook이라고 부르고, 컴포넌트 함수 맨 위에서 부른다는 것을 알아요.
- `const [qty, setQty] = useState(0);`을 지금 값, 바꾸는 함수, 처음 값으로 나눠 읽을 수 있어요.
- `setQty(qty + 1)`을 두 번 불러도 1만 오르는 까닭을 알고, `setQty((prev) => prev + 1)`로 이어서 바꿀 수 있어요.
- 배열과 객체 state는 `push`로 고치지 않고 자바스크립트 11강의 펼치기(`[...orders, "라떼"]`, `{ ...option, size: "L" }`)로 새로 만들어 넘겨요.
- 빈 배열로 시작하는 state에 `useState<string[]>([])`처럼 타입을 적을 수 있어요.
- 입력창의 `value`와 `onChange`로 친 글자를 state에 담고, `filter`와 `map`으로 메뉴를 거를 수 있어요.
- `useEffect`의 대괄호를 비울 때, 값을 적을 때, 아예 뺄 때 언제 실행되는지 구별해요.
- 타이머처럼 켠 것은 `useEffect`가 돌려주는 정리 함수에서 꺼요.
- `Too many re-renders`, `Maximum update depth exceeded`, `useState is not defined` 같은 오류를 읽고 고칠 수 있어요.

## 시작하기 전에

- 2강에서 만든 `~/my-cafe`(Vite, React, TypeScript)와 5강의 Tailwind 설정을 그대로 써요. VS Code에서 `my-cafe` 폴더를 열고 터미널에서 `npm run dev`를 켜 둔 채 `http://localhost:5173`을 브라우저로 봐요.
- 8강의 마지막 코드에서 출발해요. `App.tsx`는 `Header`, `MenuList`, `Footer`를 놓고, `src/components/MenuList.tsx`가 `src/data/menu.ts`의 `menus`를 `map`으로 돌려 `MenuCard`(props `name`, `price`, `soldOut`) 네 장을 그려요. 카드의 버튼 자리는 품절이면 안내 글, 아니면 `OrderButton`(담기)이에요. 오늘은 그 자리에 −, 잔 수, +를 놓아요.
- Console은 브라우저 F12(Mac `Cmd+Option+I`)의 Console 탭에서 봐요.
- 자바스크립트 4강의 화살표 함수와 콜백, `setTimeout`, 자바스크립트 5강의 `filter`와 `push`, 자바스크립트 6강의 배열 구조 분해, 자바스크립트 9강의 이벤트와 `input`, 자바스크립트 11강의 펼치기를 이어서 써요.
- 버튼에 함수를 넘기는 `onClick` 모양은 오늘 그대로 따라 쓰고, 부모가 만든 함수를 자식에게 넘기는 방법은 10강에서 배워요.
- 서버에서 데이터를 받아 오는 `fetch`는 아직 배우지 않았어요. 4파트에서 이름만 보여 줘요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 들어가기 | 1~2 | 표지, 순서 |
| 1 · 왜 state가 필요할까요 | 3~6 | 변수를 올려도 0잔 그대로인 카드, 함수를 다시 불러 그리는 큰 그림, 가장 작은 `useState`, hook이란 |
| 2 · useState 하나씩 | 7~17 | 두 칸 읽기, +를 누른 카드만 다시 불리기, 카드마다 따로인 qty, setQty 다음 줄의 옛값, 두 번 불러도 1, `prev`, `push`와 펼치기, `useState<string[]>`, 객체 state, 자바스크립트 9강과 비교 |
| 3 · 입력창과 state | 18~19 | `value`와 `onChange`, 친 글자로 메뉴 거르기 |
| 4 · useEffect | 20~25 | 그린 다음에 할 일, `useEffect(할 일, [언제])`와 탭 제목, 대괄호 세 가지, StrictMode의 두 번 실행, 정리하지 않은 타이머, 정리 함수 |
| 5 · 오류와 함정 | 26~30 | -2잔과 `if`, `Too many re-renders`, `Maximum update depth exceeded`, `onChange` 없는 `value`, `useState is not defined` |
| 6 · 실제 상황 | 31~32 | 수량, 품절, 검색, 탭 제목을 모은 메뉴판, 3초마다 바뀌는 오늘의 추천 |
| 정리 | 33~35 | 막힐 때, 언제 무엇을 쓰는지와 10강 예고, 한 장 요약 |

## 핵심 개념

```mermaid
flowchart LR
    A["버튼 + 누름"] --> B["setQty(1)"] --> C["React가 MenuCard()를<br/>다시 불러요<br/>qty는 React가<br/>기억해 둔 1"]:::hot --> D["화면 1잔"]
```

### 변수를 올렸는데 왜 화면은 0잔일까요?

`let qty = 0;`을 만들고 버튼에서 `qty = qty + 1`을 하면, Console에는 1, 2, 3이 찍히는데 카드는 계속 0잔이에요. React는 컴포넌트 함수를 불러 돌려받은 JSX로 화면을 그려요. 변수만 바꾸면 React가 몰라서 함수를 다시 부르지 않아요. 다시 부른다고 해도 첫 줄에서 0으로 돌아가요.

`const [qty, setQty] = useState(0);`은 `[지금 값, 바꾸는 함수]` 두 칸을 돌려줘요. `setQty`를 부르면 React가 새 값을 기억해 두고 함수를 다시 불러요. 괄호 안의 `0`은 맨 처음에만 써요. `use`로 시작하는 이런 함수를 hook이라고 부르고, `if`나 `for` 안이 아니라 컴포넌트 함수 맨 위에 적어요.

### 버튼을 한 번 눌렀는데 왜 한 잔만 늘까요?

두 잔씩 올리려고 `setQty(qty + 1);`을 두 줄 적었어요. 0잔에서 한 번 누르면 2잔이 아니라 1잔이에요. `setQty`는 지금 `qty`를 고치지 않고, 다음에 그릴 때 쓸 값을 부탁만 해요. 이번 클릭이 끝날 때까지 `qty`는 0이라서 두 줄 모두 "1로 바꿔 주세요"가 돼요. 바로 다음 줄에서 `console.log(qty)`를 해도 0이 찍혀요.

앞의 결과에 이어서 바꾸려면 값 대신 함수를 넘겨요. `setQty((prev) => prev + 1);`을 두 줄 적으면 첫 번째가 0을 받아 1을, 두 번째가 그 1을 받아 2를 돌려줘요. 3잔에서 시작하면 두 방식은 각각 몇 잔이 될까요? 먼저 예상하고 '직접 해 보기'의 1번 장면에서 맞춰 보세요.

### 어느 함수가 다시 불릴까요?

state가 바뀌면 그 state를 가진 컴포넌트가 다시 불리고, 그 안에서 그리는 자식 컴포넌트도 따라 불려요.

| 바꾼 것 | state가 있는 곳 | 다시 불리는 함수 |
| --- | --- | --- |
| 모카 카드의 + | 모카 카드의 `qty` | 모카 카드의 `MenuCard` 하나 |
| 검색창의 글자 | `MenuList`의 `keyword` | `MenuList`와 그 안에 보이는 `MenuCard` 모두 |

카드 네 장은 같은 함수로 그리지만 `qty`는 카드마다 따로 있어요. React는 카드가 화면에 있는 동안만 그 카드의 `qty`를 기억해요. 검색으로 카드가 화면에서 빠지면 수량도 버려지고, 다시 나타난 카드는 0잔에서 시작해요. '직접 해 보기'의 2번 장면에서 볼 수 있어요.

### 배열에 넣었는데 왜 화면이 그대로일까요?

`orders.push("라떼"); setOrders(orders);`라고 적으면 화면이 안 바뀌어요. 넘긴 배열이 아까 그 배열이라서, React는 바뀐 것이 없다고 보고 다시 그리지 않아요. 자바스크립트 11강의 펼치기로 새 배열을 만들어 `setOrders([...orders, "라떼"]);`처럼 넘겨요. 객체도 `setOption({ ...option, size: "L" });`처럼 새로 만들어요.

### 입력창에 친 글자는 어디에 있을까요?

`value={keyword}`를 적은 칸에는 친 글자가 아니라 state의 값이 보여요. 그래서 `onChange`를 빼면 아무리 쳐도 칸이 그대로예요. `onChange`에서 `setKeyword(e.target.value)`를 불러야 글자가 state에 담기고, `MenuList`가 다시 불리면서 칸과 목록이 같이 바뀌어요. 거른 목록 `shown`은 `keyword`로 그때그때 계산할 수 있어서 state로 따로 두지 않아요.

### 탭 제목이나 타이머는 어디에 적을까요?

`setInterval(할 일, 1000)`은 할 일을 1초(1000밀리초)마다 되풀이해서 불러요. 자바스크립트 4강의 `setTimeout`은 한 번만 불렀어요. 켠 타이머를 끄려면 `setInterval`이 돌려준 번호를 `id`에 담아 두었다가 `clearInterval(id)`를 불러요.

컴포넌트 함수는 그릴 때마다 다시 불려요. 함수 몸통에 `setInterval`을 적으면 그릴 때마다 타이머가 하나씩 늘어요. `document.title`을 바꾸거나 타이머를 켜는 일은 `useEffect(() => { 할 일 }, [값])`에 맡기고, 언제 실행할지 대괄호로 정해요.

React는 화면의 HTML을 고친 다음에 `useEffect`를 실행해요. 자료에서 "그린 다음"이라고 하면 이 뜻이에요. 바뀐 화면이 눈에 보이기 전에 실행될 때도 있고, 보인 뒤에 실행될 때도 있어요. 그래서 탭 제목처럼 조금 늦게 바뀌어도 괜찮은 일을 맡겨요. `모`를 붙여 넣으면 목록이 먼저 바뀌고 탭 제목이 나중에 바뀌어요. '직접 해 보기'의 3번 장면이 이 순서예요.

| 대괄호 | 실행되는 때 |
| --- | --- |
| 없음 | 그릴 때마다 |
| `[]` | 처음 한 번 |
| `[qty]` | 처음, 그리고 `qty`가 바뀔 때 |

대괄호에 `[qty]`를 적은 `useEffect` 안에서 `setQty(qty + 1)`을 부르면 끝없이 돌아요. `qty`가 바뀌어서 다시 실행되고, 실행되면서 `qty`를 또 바꾸거든요. 대괄호를 아예 빼도 그릴 때마다 실행되니 똑같이 끝나지 않아요. 누를 때 바꿀 값이면 `useEffect`가 아니라 `onClick`에서 바꿔요.

### 타이머가 왜 1초에 2씩 올라갈까요?

실습 4에서 1초에 1씩 올라가는 타이머를 만들어요. 그런데 타이머를 끄는 코드를 빠뜨리면 1초에 2씩 올라가요. `npm run dev`로 개발할 때는 `main.tsx`의 `<StrictMode>`가 컴포넌트 함수를 그릴 때마다 두 번 부르고, `useEffect`를 처음에 한 번 더 실행하기 때문이에요. 끄는 코드가 없으니 타이머 두 개가 같이 돌아요. `useEffect`에서 함수를 돌려주면 정리 함수가 돼요. 다시 실행하기 직전과 화면에서 사라질 때 불리니, 여기서 `clearInterval`로 타이머를 꺼요. Console이 두 번씩 찍히는 것은 정상이라 `<StrictMode>`는 지우지 않아요.

## 실습

### 1. 개발 서버 켜기

```bash
cd ~/my-cafe
npm run dev
```

```
> my-cafe@0.0.0 dev
> vite

  VITE v8.4.1  ready in 155 ms

  ➜  Local:   http://localhost:5173/
  ➜  Network: use --host to expose
```

`ready in` 뒤의 숫자는 컴퓨터마다 달라요.

### 2. 카드에 수량 세기 달기

`src/components/MenuCard.tsx`를 아래처럼 바꿔요. 맨 위에서 `useState`를 가져오고, 함수 첫 줄에서 `qty` state를 만들어요. 8강의 삼항에서 `<OrderButton />` 자리를 −, 잔 수, + 줄로 바꾸고, 쓰지 않게 된 `import OrderButton` 줄은 지워요(`OrderButton.tsx` 파일은 그대로 둬도 돼요). − 버튼은 `if`로 0잔 밑으로 안 내려가게 막아요.

```tsx
import { useState } from "react";

type MenuCardProps = {
  name: string;
  price: number;
  soldOut: boolean;
};

function MenuCard({ name, price, soldOut }: MenuCardProps) {
  const [qty, setQty] = useState(0);

  function minus() {
    if (qty > 0) {
      setQty(qty - 1);
    }
  }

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
        <div className="mt-4">
          <button
            className="rounded-lg bg-amber-700 px-4 py-2 font-bold text-white"
            onClick={() => minus()}
          >
            −
          </button>
          <span className="mx-4 text-xl font-bold text-amber-900">{qty}잔</span>
          <button
            className="rounded-lg bg-amber-700 px-4 py-2 font-bold text-white"
            onClick={() => setQty(qty + 1)}
          >
            +
          </button>
        </div>
      )}
    </div>
  );
}

export default MenuCard;
```

아메리카노의 +를 두 번, 모카의 +를 한 번 누르면 아메리카노 2잔, 모카 1잔이에요. 녹차는 0잔 그대로예요. 라떼는 품절이라 잔 수 대신 `오늘은 품절이에요`가 보여요.

### 3. 검색창과 탭 제목 달기

`src/components/MenuList.tsx`를 아래처럼 바꿔요. `App.tsx`, `Header.tsx`, `Footer.tsx`는 8강 그대로 둬요. `keyword` state로 입력창의 글자를 쥐고, `filter`로 거른 `shown`을 `map`으로 그려요. `useEffect`는 `keyword`가 바뀔 때마다 브라우저 탭 제목을 바꿔요.

```tsx
import { useEffect, useState } from "react";
import MenuCard from "./MenuCard";
import { menus } from "../data/menu";

function MenuList() {
  const [keyword, setKeyword] = useState("");
  const shown = menus.filter((m) => m.name.includes(keyword));

  useEffect(() => {
    document.title = keyword ? `${keyword} 찾는 중 - 우리 카페` : "우리 카페";
  }, [keyword]);

  return (
    <section>
      <input
        className="mx-auto mt-6 block w-full max-w-sm rounded-lg border border-amber-300 bg-white px-4 py-2"
        placeholder="메뉴 찾기"
        value={keyword}
        onChange={(e) => setKeyword(e.target.value)}
      />
      {shown.length === 0 && (
        <p className="mt-4 text-center text-amber-700">찾는 메뉴가 없어요</p>
      )}
      {shown.map((m) => (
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

검색창에 `모`를 치면 모카 카드만 남고 탭 제목이 `모 찾는 중 - 우리 카페`로 바뀌어요. 칸을 비우면 네 메뉴가 다시 보이고 탭 제목은 `우리 카페`예요.

이번에는 아메리카노를 2잔, 모카를 1잔으로 만든 다음 자판으로 `모`를 쳤다가 지워 보세요. 두 카드는 몇 잔으로 보일까요? 먼저 예상하고 눌러 봐요.

<details>
<summary>결과와 까닭 보기</summary>

둘 다 0잔이에요. 코드를 잘못 적은 것이 아니에요. `모`를 치면 `ㅁ`이 먼저 들어가는데, 낱글자 `ㅁ`이 이름에 든 메뉴는 없어서 카드 네 장이 모두 화면에서 빠져요. 화면에서 빠진 카드의 `qty`는 버려지고, 다시 나타난 카드는 0잔에서 시작해요. `모`를 붙여 넣으면 모카는 계속 화면에 있어서 1잔이 남아요.

검색해도 수량이 남게 하려면 수량을 카드가 아니라 부모에 둬야 해요. 그 방법은 10강에서 배워요.

</details>

### 4. 정리 함수가 있는 타이머 (덤)

1초마다 숫자가 올라가는 타이머를 만들어요. `src/components/WaitTimer.tsx`를 만들고 아래 코드를 적어요.

```tsx
import { useEffect, useState } from "react";

function WaitTimer() {
  const [sec, setSec] = useState(0);

  useEffect(() => {
    const id = setInterval(() => {
      setSec((prev) => prev + 1);
    }, 1000);

    return () => {
      clearInterval(id);
    };
  }, []);

  return (
    <div className="mx-auto mt-6 max-w-sm rounded-2xl border border-amber-200 bg-white p-6 shadow-md hover:bg-amber-100">
      <p className="text-lg text-amber-700">주문한 지</p>
      <p className="mt-2 text-4xl font-bold text-amber-900">{sec}초</p>
    </div>
  );
}

export default WaitTimer;
```

1. `App.tsx` 맨 위에 `import WaitTimer from "./components/WaitTimer";`를 적고, `<main>` 안에 `<WaitTimer />`를 넣어요. 숫자가 1초에 1씩 올라가요.
2. `WaitTimer.tsx`에서 정리 함수(`return () => {`부터 `};`까지 세 줄)를 지우고 저장한 다음 페이지를 새로 고침해요. 이번에는 1초에 2씩 올라가요. 저장만 하면 타이머가 하나만 다시 켜져서 그대로 1씩 올라가니, 꼭 새로 고침해요.
3. 정리 함수를 되돌려 놓고 저장한 다음 다시 새로 고침해요. 1초에 1씩으로 돌아와요.

## 명령어 요약

| 코드 | 하는 일 |
| --- | --- |
| `import { useEffect, useState } from "react";` | hook 두 개를 가져와요 |
| `const [qty, setQty] = useState(0);` | 처음 값이 0인 state를 만들어요 |
| `setQty(qty + 1);` | 값을 바꾸고 다시 그려 달라고 해요 |
| `setQty((prev) => prev + 1);` | 앞의 결과에 이어서 바꿔요 |
| `useState<string[]>([])` | 빈 배열로 시작할 때 담을 타입을 적어요 |
| `setOrders([...orders, "라떼"]);` | 새 배열을 만들어 넘겨요 |
| `setOption({ ...option, size: "L" });` | 새 객체를 만들어 넘겨요 |
| `onChange={(e) => setKeyword(e.target.value)}` | 칸에 친 글자를 state에 담아요 |
| `useEffect(() => { ... }, [keyword]);` | 그린 다음, `keyword`가 바뀔 때 실행해요 |
| `useEffect(() => { ... }, []);` | 그린 다음 처음 한 번만 실행해요 |
| `return () => { clearInterval(id); };` | 정리 함수로 타이머를 꺼요 |

## 문제 해결

| 메시지 | 원인 | 해결 |
| --- | --- | --- |
| 값은 바뀌는데 화면이 그대로 | 그냥 변수(`let`)를 바꿨거나, 배열과 객체를 `push`나 `option.size =`로 고쳐서 같은 것을 넘겼어요 | `useState`를 쓰고, 펼치기로 새 배열과 새 객체를 만들어 넘겨요 |
| 두 번 불렀는데 1만 올라요 | 이번 클릭 동안 `qty`는 옛값 그대로예요 | `setQty((prev) => prev + 1)` |
| `Type 'string' is not assignable to type 'never'.` | 빈 배열 `useState([])`라서 무엇을 담을지 몰라요 | `useState<string[]>([])` |
| `Too many re-renders. React limits the number of renders to prevent an infinite loop.` | 함수 몸통에서 `setQty`를 불러 그릴 때마다 또 바꿔요. `onClick={setQty(qty + 1)}`처럼 적어도 누르기 전에, 그리는 동안 바로 불려요 | 버튼의 `onClick` 안으로 옮기고, `onClick={() => setQty(qty + 1)}`처럼 화살표 함수로 감싸요 |
| `Maximum update depth exceeded.` | `useEffect`가 자기를 다시 돌게 하는 state를 바꿔요. 대괄호가 없을 때도, 그 state를 대괄호에 적었을 때도 끝없이 돌아요 | 누를 때 바꿀 값이면 `onClick`으로 옮겨요 |
| 검색했다 지우면 수량이 0잔이에요 | 카드가 화면에서 빠질 때 그 카드의 state도 버려져요 | 오류가 아니에요. 수량을 부모에 두는 방법은 10강에서 배워요 |
| ``You provided a `value` prop to a form field without an `onChange` handler.`` | `value`만 있고 `onChange`가 없어서 글자가 안 쳐져요 | `onChange={(e) => setKeyword(e.target.value)}`를 같이 적어요 |
| `useState is not defined`, `Cannot find name 'useState'.` | 맨 위 `import` 줄이 빠졌어요 | `import { useState } from "react";` |
| Console이 두 번씩 찍혀요 | 개발 중 `<StrictMode>`가 한 번 더 실행해 봐요 | 그대로 둬요. 타이머는 정리 함수로 꺼요 |
| 타이머가 1초에 2씩 올라요 | 정리 함수가 없어서 StrictMode가 켠 타이머 두 개가 같이 돌아요 | `return () => { clearInterval(id); };`를 적고 페이지를 새로 고침해요 |

## 강사용

<details>
<summary>파일 구조와 다시 만드는 법</summary>

```
slides/
  deck.json        슬라이드 순서와 파트 구분
  *.html           한 장에 한 파일 (1920×1080, 발표자 노트는 <aside>)
tools/
  pages.py         장마다 쓰는 my-cafe 상태 30가지(파일과 누를 버튼)를 tools/pages/에 써요
  demo.js          상태마다 파일을 my-cafe에 넣고 Prettier, tsc, npm run dev, Chromium으로 실제로 찍어요
  base.py          편집기, 브라우저, Console 그림
  gen.py           장 생성 (slides.py, slides2.py를 불러요)
react-state-effect-slides.html   배포용 HTML
react-state-effect-slides.pdf    슬라이드 PDF
```

- 화면, Console, 오류 메시지는 `tools/demo.js`가 실제 Node.js v26.14.0(npm 11.21.3), Vite 8.4.1, React 19.3.1, TypeScript 7.0.2, Tailwind 4.3.5, Prettier 3.8.1로 `/Users/haneul/my-cafe`에서 실행하고 Playwright Chromium으로 찍은 값이에요. Console의 Vite와 React DevTools 안내 줄은 뺐어요.
- 데모는 포트를 고정하려고 `vite --port 5173 --strictPort`로 켰어요. 실습 출력의 `> vite` 줄은 수강생 화면처럼 적었어요.
- VS Code 창, F12 창, 브라우저 탭 모양은 그림이고, 탭 글자는 그때 `document.title`을 읽은 실제 값이에요.

```bash
python3 tools/pages.py
node tools/demo.js            # 모든 상태, 이름을 주면 그 상태만
python3 tools/gen.py slides
node ../tools/check.js slides shots
node ../tools/boxcheck.js slides
node ../tools/build_player.js slides react-state-effect-slides.html
node ../tools/export.js slides react-state-effect-slides.pdf
```

</details>

---

---

<!-- curriculum:nav -->

[← 이전: React 8강 · 리스트 렌더링 (map)](../87-react-lists) · [커리큘럼](../README.md) · [다음: React 10강 · 함수를 props로 전달하기 →](../89-react-function-props)

<!-- /curriculum:nav -->
