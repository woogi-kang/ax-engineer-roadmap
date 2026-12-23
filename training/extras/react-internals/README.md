# 번외 · React는 내부에서 무엇을 하는가

> 정규 챕터에 들어가지 않는 번외 자료예요. React 7강부터 14강까지 React를 쓰는 법은 배웠지만, `set` 다음 줄이 옛값인 까닭, `key`에 index를 쓰면 입력칸 글자가 옮겨 가는 까닭, 훅을 `if` 안에 넣으면 안 되는 까닭은 따로 설명하지 못했어요. 이 번외는 React가 버튼 한 번에 하는 일(계기, 렌더, 커밋, effect)을 공식 문서처럼 그림, 시간표, 표로 정리해요. 카페 앱을 따라 치지 않고, 원리마다 작은 컴포넌트 하나로 실제 결과를 보여 줘요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 관련 챕터 | 번외 목록 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/extras/react-internals/react-internals-slides.html) · [PDF 받기](https://axroadmap.com/decks/extras/react-internals/react-internals-slides.pdf) | [React 7강 · props로 데이터 전달하기](../../86-react-props), [React 8강 · 리스트 렌더링 (map)](../../87-react-lists), [React 9강 · useState와 useEffect](../../88-react-state-effect), [React 10강 · 함수를 props로 전달하기](../../89-react-function-props), [React 11강 · 목록 필터링 (filter)](../../90-react-filter), [React 14강 · 로딩과 오류 상태 처리](../../93-react-loading-error) | [번외 목록](../README.md) |

<!-- /curriculum:top -->

React 14강까지 따라 했다면 언제 봐도 돼요. 덱을 보는 동안에는 코드를 칠 일이 없고, 실습에서 작은 파일 하나를 만들어요.

## 이런 분께 맞아요

- `setCount(count + 1)`을 세 번 적었는데 1만 올라서 이상했어요.
- `key={index}`로 쓰면 왜 안 되는지 설명하지 못해요.
- 훅 규칙(맨 위에서, 늘 같은 순서로)을 외우기만 했어요.
- 개발 중에 effect가 두 번 도는 게 이상해요.
- effect를 언제 쓰고 언제 안 쓰는지 헷갈려요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | :---: | --- |
| 1. 왜 알아야 하나 | 3–4 | 선언형 코드에는 DOM을 고치는 줄이 없다는 것, 수업에서 만난 수수께끼 다섯 |
| 2. 큰 그림 | 5–6 | 계기, 렌더, 커밋, effect 네 단계와 브라우저의 그리기, UI = f(state) |
| 3. 렌더: 화면 설명서 만들기 | 7–10 | JSX가 만드는 React 엘리먼트 객체, 가상 DOM, 렌더는 계산만, 커밋은 바뀐 DOM만(MutationObserver 기록) |
| 4. 재조정과 key | 11–15 | 같은 자리끼리 견주기, 종류가 바뀌면 지우고 새로, key가 순서 번호일 때와 id일 때, key로 쓸 값 |
| 5. state는 스냅샷 | 16–20 | state는 함수 밖의 칸, 한 렌더 안에서 고정된 값, 2초 뒤에 찍어도 그 렌더의 값, batching과 함수로 넘기기, 정리 표 |
| 6. 훅은 순서로 기억해요 | 21–23 | 훅은 부른 순서로 칸을 찾는다는 것, `if` 안의 훅이 칸을 밀어내는 실제 결과, 훅 규칙 두 줄과 oxlint |
| 7. effect: 바깥과 맞추기 | 24–27 | effect는 React 바깥과 맞추는 일, 커밋 다음에 돌고 정리가 먼저, StrictMode의 정리와 다시 실행, effect가 필요 없는 경우 |
| 8. 오류와 함정 | 28–30 | 렌더 중 `set`의 `Too many re-renders`, `push`로 고친 배열, 대괄호 없는 effect의 `Maximum update depth exceeded` |
| 9. 실제 상황 | 31–32 | React 14강의 메뉴 불러오기를 시간표로 읽기, 검색창 한 글자를 순서대로 따라가기 |
| 정리 | 33 | 막혔을 때 떠올릴 그림 |

## 핵심 개념

### 네 단계와 그리기

버튼 하나를 누르면 이 순서로 일이 일어나요.

1. 계기: `set` 함수가 불려요.
2. 렌더: React가 컴포넌트 함수를 다시 불러 화면 설명서(엘리먼트 나무)를 받아요. 바뀐 state를 가진 컴포넌트와 그 아래 자식들을 다시 불러요. 다시 불러도 결과가 같으면 DOM은 그대로예요.
3. 커밋: 지난 나무와 새 나무를 견줘서 달라진 곳만 실제 DOM에 고쳐 써요.
4. effect: `useEffect`에 맡긴 일을 해요. 새 effect 전에 지난 effect의 정리 함수가 먼저 돌아요.

브라우저가 바뀐 화면을 칠하는 그리기도 커밋 다음에 와요. effect와 그리기 가운데 어느 쪽이 먼저인지는 정해져 있지 않아요.

| 화면이 바뀐 계기 | 먼저 오는 쪽 |
| --- | --- |
| 클릭, 글자 치기 | effect가 그리기보다 먼저 돌 수 있어요 |
| 페이지를 처음 열 때 | 대개 그리기가 먼저예요 |

그래서 effect에 오래 걸리는 계산을 넣으면 화면도 그만큼 늦게 바뀔 수 있어요. React 9강에서 말한 "그린 다음"은 화면의 HTML을 고친 다음, 곧 커밋 다음이라는 뜻이에요. 순서는 [React 문서의 useEffect](https://react.dev/reference/react/useEffect)에 나와 있어요(확인일 2026-12-22).

렌더는 계산이고 커밋이 실제 공사예요. 버튼 글자 하나가 바뀌면 렌더는 엘리먼트를 모두 새로 만들지만, DOM에서 바뀌는 곳은 그 글자 하나예요.

### 재조정과 key

React는 지난 나무와 새 나무를 같은 자리끼리 견줘요.

| 장면 | React가 하는 일 |
| --- | --- |
| 같은 자리에 같은 종류(`div`와 `div`) | 남기고 속성과 글자만 고쳐요 |
| 같은 자리에 다른 종류(`div`와 `section`) | 아래 나무와 state까지 지우고 새로 만들어요 |
| 목록에 key가 있음 | 자리 대신 key가 같은 것끼리 짝을 지어요 |

`key={index}`로 맨 앞에 메뉴를 끼우면 React는 순서 번호로 짝을 지어서, 아메리카노 옆에 적은 메모가 녹차 옆으로 옮겨 가요. `key={m.id}`면 메모가 아메리카노를 따라가요.

### state는 스냅샷

렌더 한 번은 그 순간의 state로 찍은 사진 한 장이에요.

| 궁금했던 것 | 까닭 |
| --- | --- |
| `set` 다음 줄이 옛값 | 지금 렌더의 사진을 보고 있어요 |
| 세 번 불렀는데 1 | 세 번 모두 같은 사진의 값을 봐요. `setCount((c) => c + 1)`로 넘겨요 |
| 렌더가 한 번만 찍혀요 | 이벤트가 끝날 때까지 부탁을 모아요(batching) |
| 나중에 찍어도 옛값 | 함수가 만들어진 렌더의 사진을 들고 있어요 |

### 훅은 순서로 기억해요

React는 컴포넌트마다 훅 칸을 줄지어 두고, 부른 순서대로 1번, 2번 칸을 내줘요. 칸에는 이름이 없어요. 그래서 훅은 컴포넌트 맨 위에서 늘 같은 순서로 불러야 해요.

### effect는 바깥과 맞추기

effect는 렌더 결과를 React 바깥(탭 제목, 타이머, 서버, localStorage)에 맞추는 일이에요. state로 다른 값을 계산하거나 누른 순간에 할 일은 effect가 아니라 렌더 중이나 이벤트 함수에서 해요.

## 실습

React 14강의 `~/my-cafe`에서 확인해 봐요. `npm run dev`를 켜 둔 채로 해요.

작은 예제만 고쳐 보고 싶으면 학습 사이트의 "바로 쳐 보기" 칸을 써도 돼요. 그 칸은 배포용 React로 돌아서, 개발 서버에서만 나오는 경고와 effect가 두 번 도는 모습은 보이지 않아요.

### 1. key를 바꿔 메모가 어디로 가는지 보기

`src/components/KeyTest.tsx` 파일을 만들고 아래 코드를 적어요. 메뉴 이름 옆에 메모 칸이 있고, 버튼을 누르면 맨 앞에 녹차가 끼어들어요.

```tsx
import { useState } from "react";

type Menu = { id: number; name: string };

export default function KeyTest() {
  const [menus, setMenus] = useState<Menu[]>([
    { id: 1, name: "아메리카노" },
    { id: 2, name: "라떼" },
  ]);

  function addFirst() {
    setMenus([{ id: 3, name: "녹차" }, ...menus]);
  }

  return (
    <div>
      <button className="border px-2" onClick={addFirst}>
        맨 앞에 녹차
      </button>
      {menus.map((m, index) => (
        <p key={index}>
          {m.name} <input className="border px-2" placeholder="메모" />
        </p>
      ))}
    </div>
  );
}
```

`App.tsx` 위쪽에 `import KeyTest from "./components/KeyTest";`를 더하고, `<Header ... />` 바로 위에 `<KeyTest />`를 넣어요.

1. 아메리카노 옆 메모 칸에 `얼음 적게`를 적고 "맨 앞에 녹차"를 한 번 눌러요. 메모가 녹차 옆으로 옮겨 가요.
2. `key={index}`를 `key={m.id}`로 바꿔요. 이제 `index`는 안 쓰니 `(m, index)`도 `(m)`으로 고쳐요.
3. 페이지를 새로 고치고 똑같이 해요. 이번에는 메모가 아메리카노를 따라가요.
4. 다 봤으면 `App.tsx`에 넣은 두 줄을 지우고 `KeyTest.tsx`도 지워요.

### 2. set과 effect를 Console로 보기

`src/components/SetTest.tsx` 파일을 만들고 아래 코드를 적어요. 한 번 누르면 `set`을 세 번 불러요.

```tsx
import { useState } from "react";

export default function SetTest() {
  const [count, setCount] = useState(0);

  function addThree() {
    setCount(count + 1);
    setCount(count + 1);
    setCount(count + 1);
    console.log("set 다음 줄:", count);
  }

  return (
    <button className="border px-2" onClick={addThree}>
      {count}잔
    </button>
  );
}
```

실습 1처럼 `App.tsx`에 `import SetTest from "./components/SetTest";`와 `<SetTest />`를 넣어요.

1. `0잔` 버튼을 한 번 눌러요. 세 번 불렀는데 `1잔`이고, Console에는 옛값인 `set 다음 줄: 0`이 찍혀요.
2. `setCount` 세 줄을 모두 `setCount((c) => c + 1);`로 바꾸고, 페이지를 새로 고친 뒤 한 번 눌러요. 이번에는 `3잔`이에요. Console에는 그대로 `set 다음 줄: 0`이 찍혀요.
3. 다 봤으면 `App.tsx`에 넣은 두 줄을 지우고 `SetTest.tsx`도 지워요.
4. `MenuList.tsx`에서 탭 제목을 바꾸는 effect를 찾아요. 첫 줄에 `console.log("effect");`를, 마지막 줄에 `return () => console.log("정리");`를 붙이고 페이지를 새로 열어요. 개발 중에는 이 순서로 세 줄이 찍혀요.

   ```
   effect
   정리
   effect
   ```

5. 다 보고 나면 붙인 줄을 지워요.

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `npm run dev` | 개발 서버를 켜요(StrictMode가 effect를 한 번 정리하고 다시 돌려 봐요) |
| `npm run build` | 배포용 파일을 `dist`에 만들어요(여기서는 effect가 한 번만 돌아요) |

## 문제 해결

| 증상 | 확인할 것 | 덱 |
| --- | --- | --- |
| 화면이 안 바뀌어요 | `set`을 불렀나요? 새 배열, 새 객체를 넘겼나요? | 5, 8파트 |
| 값이 한 박자 늦어요 | 그 렌더의 사진이에요. 함수로 넘기거나 다음 렌더에서 읽어요 | 5파트 |
| 입력칸 글자가 사라지거나 옮겨 가요 | 같은 자리에 다른 종류가 왔나요? key가 index인가요? | 4파트 |
| 훅 순서 오류가 나요 | 훅을 `if`, `for`, `return` 뒤에 두지 않았나요? | 6파트 |
| effect가 두 번 돌아요 | 개발 중 StrictMode예요. 정리 함수를 확인해요 | 7파트 |
| 렌더가 끝없이 돌아요 | 렌더 중 `set`, 대괄호 없는 effect의 `set`을 찾아요 | 8파트 |

## 강사용

- 원리마다 작은 컴포넌트(`tools/demo/src/demos`)를 만들어 Vite 8.4.2 개발 서버, React 19.3.1, Playwright Chromium으로 실제로 눌러 Console 줄, 오류, 화면을 받았어요(`tools/demo/cap.cjs`). StrictMode를 다루는 장 말고는 StrictMode를 끄고 찍었어요. Node.js는 v22.23.5로 돌렸고 수업은 26이에요.
- 12쪽 화면은 macOS의 Chromium 160, Vite 8.4.5로 다시 찍어서 13·14쪽과 글꼴이 조금 달라요.
- DOM이 바뀐 곳은 페이지에 MutationObserver를 붙여 실제로 받은 기록이에요.
- 25쪽 노트의 effect와 그리기 순서는 `tools/demo`에 없는 작은 카운터를 React 19.3.1, Vite 8.4.5 개발 서버에 띄우고 Chromium 160의 추적 기록으로 쟀어요. StrictMode를 끄고 클릭 20번, 처음 열기 20번을 했어요. 브라우저와 컴퓨터에 따라 횟수는 달라져요.
- React 엘리먼트 객체(7쪽)는 `tools/demo/price.jsx`를 `tools/demo/jsx.mjs`로 바꿔 Node.js로 실행한 결과예요. 개발용 빌드에서는 `_owner`, `_store` 칸이 더 보여요.
- 훅 규칙 장의 린터 결과는 oxlint를 실제로 실행한 출력이고, 긴 줄은 나눠 보여 줘요.
- 긴 오류 메시지는 첫 문장과 표만 옮기고 끝을 `…`로 줄였어요.
- 덱 다시 만들기: 이 폴더에서 `python3 tools/gen.py slides`, `node ../../tools/build_player.js slides react-internals-slides.html`, `node ../../tools/export.js slides react-internals-slides.pdf` 순서예요.
- 깊은 내용(Fiber 구조, batching의 세부 규칙, `memo` `useMemo` `useCallback` 쓰는 법, 서버 컴포넌트, 동시성 렌더링)은 다루지 않아요. 자바스크립트 실행 순서와 이벤트 루프는 번외 「JavaScript 런타임과 비동기의 원리」에서 다뤄요.

<!-- curriculum:nav -->

[커리큘럼](../../README.md) · [번외 목록](../README.md)

<!-- /curriculum:nav -->
