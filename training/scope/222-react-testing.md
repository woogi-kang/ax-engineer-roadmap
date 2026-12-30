# 222 화면 단위 테스트 범위

222 `react-testing`(화면 단위 테스트, React 15강)은 조건 지우기 버튼에서 분류 한 줄이 빠졌는데 화면을 여는 것만으로는 모르는 장면에서 시작해요. 14강 끝의 `~/my-cafe`(93의 끝 모양)에 Vitest와 Testing Library로 테스트 일곱 개를 붙이고, 고장 여섯 개를 내서 넷은 잡고 둘은 놓치는 것을 세어 봐요.

## 이어 쓰는 것

- 90의 검색어, 분류, 가격, 품절 조건과 `reset`, 89의 `onRemove` 같은 props 함수, 91의 `localStorage` 장바구니, 93의 `loading` `error` `tryCount`와 `res.ok`.
- 78의 `await`와 `Promise`, 70의 배열에서 꺼내기. 176 pytest와 같은 생각이라고만 말하고, 안 들은 수강생도 따라오게 처음부터 적어요.

## 다루는 것

- `vitest/config`의 `test` 칸(`environment: "jsdom"`, `setupFiles`), `setup.ts`의 `cleanup` `localStorage.clear` `vi.unstubAllGlobals`, 빠졌을 때의 `document is not defined`와 `Invalid Chai property`.
- `render` `screen`, `getByRole` `getByText` `getByPlaceholderText`, `getBy`와 `queryBy`와 `await findBy`, `getAllBy`, `userEvent.click`과 `type`, `toBeInTheDocument` `toHaveLength` `toHaveBeenCalledWith`.
- `vi.fn`, `vi.stubGlobal("fetch", ask)`, `mockImplementation`, `mockResolvedValueOnce`로 500 만들기.
- 가짜로 통과하는 경우: `await`가 빠진 `findBy`, 틀린 요청 주소, `hidden` 클래스로 숨은 버튼.
- 무엇부터 적을지, `npm test`를 켜 두고 쓰기, 고장을 고칠 때 실패하는 테스트부터 쓰기.

## 다루지 않는 것

- 스냅숏, 커버리지 숫자, Jest, MSW, 훅만 따로 테스트하기, Vitest의 브라우저 모드. 진짜 브라우저는 223(Next.js 21강)에서 Playwright로 해요.

## 다음 강의로 넘기는 모양

`my-cafe`에 `src/setup.ts`, `src/App.test.tsx`(5개), `src/components/Cart.test.tsx`(2개)가 늘고 앱 코드는 그대로예요. 놓친 고장 둘(주소, CSS)을 223에서 잡아요.

## 근거

- 출력은 `tools/demo.py`가 2026-12-30에 리눅스에서 Node.js 26.14.0, Vitest 5.1.2, @testing-library/react 16.3.3, user-event 14.6.15, jest-dom 8.0.0, jsdom 31.3.0, React 19.3.1로 돌린 결과예요. Windows와 Mac에서는 돌리지 않았어요.
- 화면은 `tools/shots.js`가 Vite 개발 서버와 Chromium으로 찍었어요.
