# 88 · React 9: useState와 useEffect

> 87에서 메뉴 배열을 `map`으로 그려 카드 네 장을 만들었어요. 이번에는 카드마다 + 버튼을 달아 몇 잔인지 세요. 그냥 변수를 올려서는 화면이 바뀌지 않아서, React가 기억하는 값인 state(`useState`)를 써요. 검색창의 글자도 state에 담아 메뉴를 거르고, 화면을 그린 다음에 할 일(탭 제목, 타이머)은 `useEffect`에 맡겨요. 실습은 81에서 만든 `~/my-cafe`를 이어서 고쳐요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://woogi-kang.github.io/fullstack-ax-ai-engineer/88-react-state-effect/react-state-effect-slides.html) · [PDF 받기](https://woogi-kang.github.io/fullstack-ax-ai-engineer/88-react-state-effect/react-state-effect-slides.pdf) | [87 · React 8: map으로 컴포넌트 여러 개 그리기](../87-react-lists) | [89 · React 10: 부모 함수를 자식에서 부르기](../89-react-function-props) |

<!-- /curriculum:top -->

## 학습 목표

- 그냥 변수(`let`)를 바꾸면 화면이 그대로인 까닭을 말할 수 있어요. React는 컴포넌트 함수를 다시 불러서 화면을 그려요.
- `use`로 시작하는 React 함수를 hook이라고 부르고, 컴포넌트 함수 맨 위에서 부른다는 것을 알아요.
- `const [qty, setQty] = useState(0);`을 지금 값, 바꾸는 함수, 처음 값으로 나눠 읽을 수 있어요.
- `setQty(qty + 1)`을 두 번 불러도 1만 오르는 까닭을 알고, `setQty((prev) => prev + 1)`로 이어서 바꿀 수 있어요.
- 배열과 객체 state는 `push`로 고치지 않고 77의 펼치기(`[...orders, "라떼"]`, `{ ...option, size: "L" }`)로 새로 만들어 넘겨요.
- 빈 배열로 시작하는 state에 `useState<string[]>([])`처럼 타입을 적을 수 있어요.
- 입력창의 `value`와 `onChange`로 친 글자를 state에 담고, `filter`와 `map`으로 메뉴를 거를 수 있어요.
- `useEffect`의 대괄호를 비울 때, 값을 적을 때, 아예 뺄 때 언제 실행되는지 구별해요.
- 타이머처럼 켠 것은 `useEffect`가 돌려주는 정리 함수에서 꺼요.
- `Too many re-renders`, `Maximum update depth exceeded`, `useState is not defined` 같은 오류를 읽고 고칠 수 있어요.

## 시작하기 전에

- 81에서 만든 `~/my-cafe`(Vite, React, TypeScript)와 84의 Tailwind 설정을 그대로 써요. VS Code에서 `my-cafe` 폴더를 열고 터미널에서 `npm run dev`를 켜 둔 채 `http://localhost:5173`을 브라우저로 봐요.
- 87의 마지막 코드에서 출발해요. `App.tsx`는 `Header`, `MenuList`, `Footer`를 놓고, `src/components/MenuList.tsx`가 `src/data/menu.ts`의 `menus`를 `map`으로 돌려 `MenuCard`(props `name`, `price`, `soldOut`) 네 장을 그려요. 카드의 버튼 자리는 품절이면 안내 글, 아니면 `OrderButton`(담기)이에요. 오늘은 그 자리에 −, 잔 수, +를 놓아요.
- Console은 브라우저 F12(Mac `Cmd+Option+I`)의 Console 탭에서 봐요.
- 69의 화살표 함수와 콜백, `setTimeout`, 70의 `filter`와 `push`, 71의 배열 구조 분해, 75의 이벤트와 `input`, 77의 펼치기를 이어서 써요.
- 버튼에 함수를 넘기는 `onClick` 모양은 오늘 그대로 따라 쓰고, 부모가 만든 함수를 자식에게 넘기는 방법은 89에서 배워요.
- 서버에서 데이터를 받아 오는 `fetch`는 아직 배우지 않았어요. 4파트에서 이름만 보여 줘요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 들어가기 | 1~2 | 표지, 순서 |
| 1 · 왜 state가 필요할까요 | 3~6 | 변수를 올려도 0잔 그대로인 카드, 함수를 다시 불러 그리는 큰 그림, 가장 작은 `useState`, hook이란 |
| 2 · useState 하나씩 | 7~17 | 두 칸 읽기, 누른 카드만 다시 불리기, 카드마다 따로인 qty, setQty 다음 줄의 옛값, 두 번 불러도 1, `prev`, `push`와 펼치기, `useState<string[]>`, 객체 state, 75와 비교 |
| 3 · 입력창과 state | 18~19 | `value`와 `onChange`, 친 글자로 메뉴 거르기 |
| 4 · useEffect | 20~25 | 그린 다음에 할 일, `useEffect(할 일, [언제])`와 탭 제목, 대괄호 세 가지, StrictMode의 두 번 실행, 정리하지 않은 타이머, 정리 함수 |
| 5 · 오류와 함정 | 26~30 | -2잔과 `if`, `Too many re-renders`, `Maximum update depth exceeded`, `onChange` 없는 `value`, `useState is not defined` |
| 6 · 실제 상황 | 31~32 | 수량, 품절, 검색, 탭 제목을 모은 메뉴판, 3초마다 바뀌는 오늘의 추천 |
| 정리 | 33~35 | 막힐 때, 언제 무엇을 쓰는지와 89 예고, 한 장 요약 |

## 핵심 개념

```
+ 누름 ─▶ setQty(1) ─▶ React가 MenuCard()를 다시 불러요 ─▶ 화면 1잔
                         (qty는 React가 기억해 둔 1)
```

- React는 컴포넌트 함수를 불러 돌려받은 JSX로 화면을 그려요. `let qty = 0`을 바꿔도 React는 몰라서 다시 그리지 않고, 다시 불러도 첫 줄에서 0으로 돌아가요.
- `useState(처음 값)`은 `[지금 값, 바꾸는 함수]` 두 칸을 돌려줘요. 바꾸는 함수를 부르면 React가 값을 바꿔 두고 그 컴포넌트를 다시 불러요. state가 바뀐 컴포넌트만 다시 불리고, 카드마다 state 칸이 따로 있어요.
- `setQty`는 지금 `qty` 변수를 바꾸지 않아요. 바뀐 값은 다음에 그릴 때 받아요. 그래서 바로 다음 줄의 `qty`는 옛값이고, `setQty(qty + 1)`을 두 번 적어도 1만 올라요. 앞의 결과에 이어서 바꿀 때는 `setQty((prev) => prev + 1)`로 적어요.
- 배열과 객체 state는 원래 것을 고쳐서 넘기면 React가 같은 것으로 보고 다시 그리지 않아요. 77의 펼치기로 새 배열, 새 객체를 만들어 넘겨요.
- 입력창은 `value={keyword}`로 state를 보여 주고, `onChange`에서 `setKeyword(e.target.value)`로 바꿔요. 둘은 늘 같이 적어요.
- `useEffect(() => { 할 일 }, [값])`은 화면을 그린 다음에 할 일을 맡아요. 대괄호에 적은 값이 바뀌었을 때만 다시 실행해요.

| 대괄호 | 실행되는 때 |
| --- | --- |
| 없음 | 그릴 때마다 |
| `[]` | 처음 한 번 |
| `[qty]` | 처음, 그리고 `qty`가 바뀔 때 |

- `useEffect`에서 함수를 돌려주면 정리 함수가 돼요. 다시 실행하기 직전과 화면에서 사라질 때 불려서, `setInterval`로 켠 타이머를 `clearInterval`로 꺼요.
- `npm run dev`로 개발할 때는 `main.tsx`의 `<StrictMode>`가 컴포넌트와 `useEffect`를 처음에 한 번 더 실행해 봐요. Console이 두 번씩 찍혀도 지우지 않아요. 정리 함수를 빠뜨리면 이때 드러나요.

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

`src/components/MenuCard.tsx`를 아래처럼 바꿔요. 맨 위에서 `useState`를 가져오고, 함수 첫 줄에서 `qty` state를 만들어요. 87의 삼항에서 `<OrderButton />` 자리를 −, 잔 수, + 줄로 바꾸고, 쓰지 않게 된 `import OrderButton` 줄은 지워요(`OrderButton.tsx` 파일은 그대로 둬도 돼요). − 버튼은 `if`로 0잔 밑으로 안 내려가게 막아요.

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

아메리카노의 +를 두 번, 모카의 +를 한 번 누르면 아메리카노 2잔, 모카 1잔이에요. 라떼와 녹차는 0잔 그대로예요.

### 3. 검색창과 탭 제목 달기

`src/components/MenuList.tsx`를 아래처럼 바꿔요. `App.tsx`, `Header.tsx`, `Footer.tsx`는 87 그대로 둬요. `keyword` state로 입력창의 글자를 쥐고, `filter`로 거른 `shown`을 `map`으로 그려요. `useEffect`는 `keyword`가 바뀔 때마다 브라우저 탭 제목을 바꿔요.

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

### 4. 정리 함수가 있는 타이머 (덤)

`src/components/WaitTimer.tsx`를 만들고 `App.tsx`의 `<main>` 안에 `<WaitTimer />`를 넣어 보세요(맨 위에 `import WaitTimer from "./components/WaitTimer";`). 1초에 1씩 올라가요. 정리 함수(`return () => { ... }`)를 지우고 저장하면 1초에 2씩 올라가는 것도 확인해 봐요.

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
| `Too many re-renders. React limits the number of renders to prevent an infinite loop.` | 함수 몸통에서 `setQty`를 불러 그릴 때마다 또 바꿔요 | 버튼의 `onClick` 안으로 옮겨요 |
| `Maximum update depth exceeded.` | 대괄호 없는 `useEffect`에서 state를 바꿔요 | `useEffect` 안에서 그 state를 바꾸지 않거나 대괄호를 적어요 |
| `You provided a `value` prop to a form field without an `onChange` handler.` | `value`만 있고 `onChange`가 없어서 글자가 안 쳐져요 | `onChange={(e) => setKeyword(e.target.value)}`를 같이 적어요 |
| `useState is not defined`, `Cannot find name 'useState'.` | 맨 위 `import` 줄이 빠졌어요 | `import { useState } from "react";` |
| Console이 두 번씩 찍혀요 | 개발 중 `<StrictMode>`가 한 번 더 실행해 봐요 | 그대로 둬요. 타이머는 정리 함수로 꺼요 |
| 타이머가 1초에 2씩 올라요 | 정리 함수가 없어서 StrictMode가 켠 타이머 두 개가 같이 돌아요 | `return () => { clearInterval(id); };` |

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

[← 이전: 87 · React 8: map으로 컴포넌트 여러 개 그리기](../87-react-lists) · [커리큘럼](../README.md) · [다음: 89 · React 10: 부모 함수를 자식에서 부르기 →](../89-react-function-props)

<!-- /curriculum:nav -->
