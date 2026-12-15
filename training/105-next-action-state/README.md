# 105 · Next.js 12: useActionState로 결과와 오류 보여 주기

> 104에서 만든 `/admin`의 메뉴 추가 폼은 일은 하지만 말이 없어요. 눌러도 잘 들어갔는지 화면이 알려 주지 않고, 이름을 비우거나 가격에 `-500`을 넣어도 그대로 `data/menus.json`에 저장돼요. 브라우저의 `required`는 화면에서 누를 때만 막고, Server Action은 누구나 POST를 보낼 수 있는 주소라서 curl로 보내면 그대로 지나가요. 이 챕터에서는 React의 `useActionState`로 액션이 돌려준 값(state)을 화면에 그리고, Zod로 서버에서 이름과 가격을 검사해 칸마다 오류를 보여 줘요. 제출 중에는 `useFormStatus`로 버튼을 막고, 오류가 나도 적은 값이 사라지지 않게 돌려줘요. 104의 `~/next-cafe`(`app/admin/actions.ts`의 `createMenu`, `data/menus.ts`의 `addMenu`, `updateTag("menus")`)를 이어서 고쳐요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/105-next-action-state/next-action-state-slides.html) · [PDF 받기](https://axroadmap.com/decks/105-next-action-state/next-action-state-slides.pdf) | [104 · Next.js 11: 폼과 Server Action](../104-next-server-actions) | [106 · Next.js 13: useOptimistic와 useTransition](../106-next-optimistic) |

<!-- /curriculum:top -->

## 학습 목표

- 브라우저의 `required`만으로는 Server Action에 들어오는 값을 막을 수 없다는 것을 curl로 확인할 수 있어요.
- `useActionState`가 돌려주는 `[state, formAction, pending]` 세 값이 각각 무엇인지 설명할 수 있어요.
- `useActionState`에 넘기는 액션의 모양이 `(prevState, formData)`로 바뀌는 까닭을 알고 고칠 수 있어요.
- 액션이 `return`한 객체를 결과 메시지와 칸별 오류로 화면에 그릴 수 있어요.
- Zod의 `z.object`, `z.string().trim().min`, `z.coerce.number().int().positive`로 스키마를 만들고 `safeParse`로 서버에서 검사할 수 있어요.
- `z.flattenError(result.error).fieldErrors`로 칸마다 오류 문구를 꺼낼 수 있어요.
- `useFormStatus`로 제출 중 버튼을 막고, 그 버튼이 왜 form 안의 자식 컴포넌트여야 하는지 설명할 수 있어요.
- React 19가 액션 뒤에 폼을 비운다는 것을 알고, 오류 때 `state.values`를 `defaultValue`에 넣어 적은 값을 지킬 수 있어요.

## 시작하기 전에

- 104의 `~/next-cafe`를 이어서 고쳐요. `/admin`(`app/admin/page.tsx`)에는 `<form action={createMenu}>`가 있고, `app/admin/actions.ts`(`"use server"`)의 `createMenu(formData)`가 `addMenu(name, price)`로 `data/menus.json`에 메뉴를 더한 뒤 `updateTag("menus")`를 불러요.
- `npm run dev`를 켜 두고 `http://localhost:3000/admin`을 봐요. 공지(`Notice`) 때문에 92의 `~/cafe-server` 파이썬 서버(`uv run python -m http.server 8000`)도 켜 두면 좋아요.
- 58의 `<form>`과 `required`, 83의 TypeScript 타입, 98의 `'use client'`, 104의 Server Action과 JS 없이 보내지는 폼을 배운 것으로 써요.
- 실습 중에 `data/menus.json`에 이상한 메뉴가 들어가면 그 줄을 지워서 처음 네 개로 되돌려요.
- 다루지 않아요: `useOptimistic`으로 먼저 보여 주기(106), react-hook-form 같은 브라우저 쪽 검사 라이브러리, 로그인과 권한 확인.

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 들어가기 | 1~2 | 표지, 순서 |
| 1 · 왜 필요한가 | 3~5 | 눌러도 아무 말이 없는 104 폼, curl로 보낸 빈 이름과 `-500`과 `abc`가 그대로 저장되는 장면, 폼과 `useActionState`와 Server Action과 Zod 큰 그림 |
| 2 · 가장 작은 예제 | 6~8 | 액션을 `(prevState, formData)`로 바꾸고 `{ message }` 돌려주기, `'use client'`의 `MenuForm`과 `useActionState`, 결과 메시지가 보이는 응답 |
| 3 · 하나씩 보기 | 9~12 | `[state, formAction, pending]` 세 값, `initialState`와 `MenuFormState` 타입, `prevState`는 지난번에 돌려준 값, 숨은 칸에 실린 state |
| 4 · Zod로 서버에서 검사 | 13~18 | `npm install zod`, `z.object` 스키마, `z.string().trim().min`, `z.coerce.number().int().positive`, `safeParse`의 `success`·`data`·`error`, `z.flattenError(...).fieldErrors`로 칸별 오류 |
| 5 · 제출 중 버튼 막기 | 19~21 | 두 번 보내면 두 번 저장되는 장면, `useFormStatus`의 `SubmitButton`, 버튼이 form 안의 자식이어야 하는 까닭 |
| 6 · 비교하기 | 22~23 | 104 폼과 105 폼 나란히, 브라우저 검사와 서버 검사, `pending` 두 가지 |
| 7 · 오류와 함정 | 24~28 | 액션 모양을 안 바꾼 `TS2769`와 `formData.get is not a function`, `'use client'`를 빠뜨린 build 오류, `coerce` 없는 `z.number()`와 Zod 3 예제, 오류 뒤 비워지는 입력칸, 같은 컴포넌트의 `useFormStatus` |
| 8 · 실제 상황 | 29~31 | 빈 이름·음수·문자·소수 검사, 1파트의 curl이 이제 막히는 것, 앞뒤 빈칸을 잘라 저장하기 |
| 정리 | 32~34 | 막혔을 때 보는 표, 이럴 때 이렇게 해요, 한 장 요약 |

## 핵심 개념

```
브라우저 (MenuForm, 'use client')         Next 서버 (actions.ts, "use server")
<form action={formAction}>      ──POST──▶  createMenu(prevState, formData)
  메뉴 이름 · 가격 · [메뉴 추가]              MenuSchema.safeParse(values)
                                             ├ 실패: { message, errors, values }
state  ◀──────────────return──────────────  └ 성공: addMenu · updateTag · { message }
칸 아래 빨간 오류 · 결과 메시지
```

- `required`와 `type="number"`는 브라우저가 화면에서만 지키는 약속이에요. Server Action은 POST 한 번이면 누구나 부를 수 있으니, 값 검사는 서버의 액션 안에서 해요.
- `useActionState(액션, 처음 state)`는 `[state, formAction, pending]`을 돌려줘요. `<form action={formAction}>`으로 보내면 액션이 `return`한 값이 다음 `state`가 되고, 화면이 다시 그려져요.
- 그래서 액션은 `(prevState, formData)` 두 개를 받아요. 첫째 칸에는 지난번 state가, 둘째 칸에는 폼 내용이 들어와요.
- Zod 스키마 하나에 "이름은 앞뒤 빈칸을 뺀 뒤 한 글자 이상", "가격은 숫자로 바꿔서 정수이고 0보다 큼"을 적고 `safeParse`로 검사해요. 실패하면 `z.flattenError(result.error).fieldErrors`가 `{ name: [...], price: [...] }`처럼 칸마다 문구를 모아 줘요.
- 제출 중 버튼은 `useFormStatus`로 막아요. 이 훅은 자기를 감싼 `<form>`의 상태를 읽으니 버튼은 form 안에 그려지는 자식 컴포넌트여야 해요.
- React 19는 액션이 끝나면 폼 칸을 `defaultValue`로 되돌려요. 오류일 때 적은 값을 `values`로 돌려주고 `defaultValue={state.values?.name}`에 넣으면 적은 값이 남아요.

```ts
// app/admin/actions.ts (끝 모양에서 검사 부분)
const MenuSchema = z.object({
  name: z.string().trim().min(1, "메뉴 이름을 적어 주세요"),
  price: z.coerce
    .number({ error: "가격은 숫자로 적어 주세요" })
    .int("가격은 원 단위 정수로 적어 주세요")
    .positive("가격은 0원보다 커야 해요"),
});
```

| 가격 칸에 적은 값 | `Number()`로 바꾼 값 | Zod 결과 |
| --- | --- | --- |
| `4500` | 4500 | 통과 |
| `-500` | -500 | 가격은 0원보다 커야 해요 |
| `4500.5` | 4500.5 | 가격은 원 단위 정수로 적어 주세요 |
| `사천오백`, `abc`, `4,500` | NaN | 가격은 숫자로 적어 주세요 |
| 빈칸 | 0 | 가격은 0원보다 커야 해요 |

| | 104 | 105 |
| --- | --- | --- |
| 폼이 있는 컴포넌트 | `app/admin/page.tsx`(서버) | `components/MenuForm.tsx`(`'use client'`) |
| 액션 모양 | `createMenu(formData)` | `createMenu(prevState, formData)` |
| 액션이 돌려주는 값 | 없음 | `{ message, errors?, values? }` |
| 값 검사 | 브라우저 `required`뿐 | 서버에서 Zod `safeParse` |
| 결과 알림 | 목록이 바뀌는 것뿐 | 결과 메시지와 칸 아래 오류 |
| 제출 중 버튼 | 그대로 | `useFormStatus`로 막기 |

## 실습

### 1. 104 폼이 막지 못하는 값 보기

`npm run dev`를 켠 채 다른 터미널에서 `/admin` 페이지의 숨은 칸 이름(액션 ID)을 꺼내요. 숫자는 컴퓨터마다 달라요.

```bash
cd ~/next-cafe
curl -s http://localhost:3000/admin | grep -o '\$ACTION_ID_[0-9a-f]*'
```

```
$ACTION_ID_40f7bb4558702b95b96132d8df25a0434a5c174455
```

브라우저를 거치지 않고 빈 이름과 음수 가격, 문자 가격을 보내요. 104에서 본 JS 없이 보내는 폼과 같은 요청이에요.

```bash
curl -s -o /dev/null -w "%{http_code}\n" -H "Origin: http://localhost:3000" http://localhost:3000/admin \
  --form-string '$ACTION_ID_40f7bb4558702b95b96132d8df25a0434a5c174455=' \
  --form-string "name=" --form-string "price=-500"
curl -s -o /dev/null -w "%{http_code}\n" -H "Origin: http://localhost:3000" http://localhost:3000/admin \
  --form-string '$ACTION_ID_40f7bb4558702b95b96132d8df25a0434a5c174455=' \
  --form-string "name=수상한메뉴" --form-string "price=abc"
tail -n 15 data/menus.json
```

```
200
200
  {
    "id": 5,
    "name": "",
    "price": -500,
    "soldOut": false,
    "image": "/images/new.jpg"
  },
  {
    "id": 6,
    "name": "수상한메뉴",
    "price": null,
    "soldOut": false,
    "image": "/images/new.jpg"
  }
]
```

`Number("abc")`는 `NaN`이고, JSON에는 `null`로 적혀요. `/admin` 목록에는 이름 없는 `-500 원`과 가격 없는 `수상한메뉴 원`이 보여요. 확인했으면 두 메뉴를 `data/menus.json`에서 지워요.

### 2. 결과 메시지 돌려주기

`app/admin/actions.ts`의 액션 모양을 바꾸고 결과를 `return`해요.

```ts
export type MenuFormState = {
  message: string;
};

export async function createMenu(
  prevState: MenuFormState,
  formData: FormData,
): Promise<MenuFormState> {
  const name = String(formData.get("name"));
  const price = Number(formData.get("price"));
  const menu = await addMenu(name, price);
  updateTag("menus");
  return { message: `${menu.name} 메뉴를 추가했어요` };
}
```

폼을 `components/MenuForm.tsx`로 옮기고 `'use client'`를 붙여요. `app/admin/page.tsx`는 `<MenuForm />` 한 줄만 그려요.

```tsx
"use client";

import { useActionState } from "react";
import { createMenu, type MenuFormState } from "@/app/admin/actions";

const initialState: MenuFormState = { message: "" };

export default function MenuForm() {
  const [state, formAction, pending] = useActionState(createMenu, initialState);

  return (
    <form action={formAction} className="mt-6 space-y-3">
      {/* 104의 이름 칸, 가격 칸 그대로 */}
      <button disabled={pending}>메뉴 추가</button>
      {state.message && <p aria-live="polite">{state.message}</p>}
    </form>
  );
}
```

바닐라라떼 5200원을 넣고 눌러요. 버튼 아래에 `바닐라라떼 메뉴를 추가했어요`가 떠요. JS 없이 보낸 요청의 응답 HTML에도 `<p aria-live="polite" class="text-amber-900">바닐라라떼 메뉴를 추가했어요</p>`가 들어 있어요.

액션 첫 줄에 `console.log("지난번 state:", prevState);`를 넣고 두 번 추가하면 `npm run dev` 터미널에 이렇게 찍혀요.

```
지난번 state: { message: '' }
 POST /admin 200 in 144ms (next.js: 7ms, application-code: 137ms)
  └─ ƒ createMenu({"message":""}, {}) in 11ms app/admin/actions.ts
지난번 state: { message: '바닐라라떼 메뉴를 추가했어요' }
 POST /admin 200 in 129ms (next.js: 11ms, application-code: 118ms)
  └─ ƒ createMenu({"message":"바닐라라떼 메뉴를 추가했어요"}, {}) in 10ms app/admin/actions.ts
```

### 3. Zod로 서버에서 검사하기

```bash
npm install zod
```

```
up to date, audited 397 packages in 1s
…
found 0 vulnerabilities
```

`next-cafe`의 eslint 도구가 Zod를 이미 받아 두어서 `up to date`로 끝나고, `package.json`의 `dependencies`에 `"zod": "^4.6.7"` 한 줄이 생겨요. 앞에 `npm warn ERESOLVE` 줄이 길게 나와도 마지막 줄이 `found 0 vulnerabilities`면 괜찮아요. 숫자는 컴퓨터마다 달라요.

`actions.ts`에 `MenuSchema`(핵심 개념의 코드)를 두고, 액션에서 `safeParse`해요. 실패하면 칸별 오류와 적은 값을 돌려주고, 성공하면 `result.data`로 저장해요.

```ts
export async function createMenu(
  prevState: MenuFormState,
  formData: FormData,
): Promise<MenuFormState> {
  const values = {
    name: String(formData.get("name") ?? ""),
    price: String(formData.get("price") ?? ""),
  };
  const result = MenuSchema.safeParse(values);

  if (!result.success) {
    return {
      message: "입력한 내용을 확인해 주세요",
      errors: z.flattenError(result.error).fieldErrors,
      values,
    };
  }

  const menu = await addMenu(result.data.name, result.data.price);
  updateTag("menus");
  return { message: `${menu.name} 메뉴를 추가했어요` };
}
```

`MenuFormState`에는 `errors?: { name?: string[]; price?: string[] }`와 `values?: { name: string; price: string }`를 더해요. `MenuForm`은 칸마다 `defaultValue={state.values?.name}`를 넣고, 칸 아래에 `state.errors?.name[0]`을 빨간 글씨로 그려요. 서버 검사를 눈으로 보려고 이번에는 `required`와 `type="number"`를 뺐어요.

스키마만 따로 돌려 보면 `safeParse`와 `flattenError`가 무엇을 주는지 보여요.

```
{ success: true, data: { name: '바닐라라떼', price: 5200 } }
false
{
  formErrors: [],
  fieldErrors: { name: [ '메뉴 이름을 적어 주세요' ], price: [ '가격은 0원보다 커야 해요' ] }
}
{ name: [ '메뉴 이름을 적어 주세요' ], price: [ '가격은 0원보다 커야 해요' ] }
```

첫 줄은 이름 `"  바닐라라떼  "`, 가격 `"5200"`을 넣은 결과예요. 빈칸이 잘리고 가격이 숫자 5200이 됐어요. 아래는 이름 `" "`, 가격 `"-500"`의 결과예요. `false`는 `result.success`, 가운데는 `z.flattenError(result.error)` 전체, 마지막 줄은 액션이 돌려주는 `.fieldErrors`예요.

### 4. 제출 중 버튼 막기

`components/SubmitButton.tsx`를 만들고 `MenuForm`의 form 안에 `<SubmitButton />`을 둬요.

```tsx
"use client";

import { useFormStatus } from "react-dom";

export default function SubmitButton() {
  const { pending } = useFormStatus();

  return (
    <button disabled={pending} className="… disabled:bg-gray-400">
      {pending ? "추가하는 중..." : "메뉴 추가"}
    </button>
  );
}
```

액션 맨 앞에 `await new Promise((resolve) => setTimeout(resolve, 2000));`를 잠깐 넣으면 2초 동안 버튼이 회색 `추가하는 중...`으로 바뀌어요. 같은 내용을 거의 동시에 두 번 보내면 막지 않은 서버는 둘 다 저장해요.

```
    "id": 5,
    "name": "바닐라라떼",
    "id": 6,
    "name": "바닐라라떼",
 POST /admin 200 in 2.3s (next.js: 6ms, application-code: 2.3s)
  └─ ƒ createMenu({}) in 2014ms app/admin/actions.ts
 POST /admin 200 in 2.1s (next.js: 2.0ms, application-code: 2.1s)
  └─ ƒ createMenu({}) in 2005ms app/admin/actions.ts
```

확인했으면 2초 기다리기 줄을 지워요.

`useFormStatus`를 `MenuForm` 안에서 바로 불러 `<button disabled={pending}>`을 만들면 `tsc`도 build도 오류 없이 지나가요. 그런데 `pending`은 늘 `false`예요. 이 훅은 자기를 그리는 컴포넌트보다 위에 있는 `<form>`만 보는데, `MenuForm`에게 `<form>`은 자기가 그리는 아래쪽이기 때문이에요. 그래서 버튼을 `SubmitButton`으로 나눠 form 안에 둬요. 같은 컴포넌트에서 쓰고 싶으면 `useActionState`의 셋째 값 `pending`을 써요.

### 5. 네 가지 값 넣어 보기

`/admin`에서 아래 값을 하나씩 넣어 봐요. 결과 메시지는 모두 `입력한 내용을 확인해 주세요`이고, 칸 아래 문구가 달라요. 적은 값은 칸에 그대로 남아요.

| 이름 | 가격 | 칸 아래 오류 |
| --- | --- | --- |
| (빈칸) | `4500` | 이름 칸: 메뉴 이름을 적어 주세요 |
| `바닐라라떼` | `-500` | 가격 칸: 가격은 0원보다 커야 해요 |
| `바닐라라떼` | `사천오백` | 가격 칸: 가격은 숫자로 적어 주세요 |
| `바닐라라떼` | `4500.5` | 가격 칸: 가격은 원 단위 정수로 적어 주세요 |

JS 없이 보낸 요청의 응답 HTML에서 `사천오백` 줄을 보면 칸의 `value`와 오류 문구가 같이 들어 있어요.

```
<input placeholder="메뉴 이름" class="rounded-lg border border-amber-300 bg-white px-4 py-2" name="name" value="바닐라라떼"/>
<input placeholder="가격" class="w-32 rounded-lg border border-amber-300 bg-white px-4 py-2" name="price" value="사천오백"/>
<p class="mt-1 text-sm text-red-700">가격은 숫자로 적어 주세요</p>
<p aria-live="polite" class="text-amber-900">입력한 내용을 확인해 주세요</p>
```

1파트의 curl을 다시 보내도 이제는 저장되지 않아요. 액션 숨은 칸은 `useActionState` 모양(`$ACTION_REF_1`, `$ACTION_1:0`, `$ACTION_1:1`, `$ACTION_KEY`)으로 바뀌었어요. 페이지 HTML에서 네 칸의 값을 그대로 옮겨 빈 이름과 `-500`을 보내요. 값은 컴퓨터마다 달라요.

```bash
curl -s -H "Origin: http://localhost:3000" http://localhost:3000/admin \
  --form-string '$ACTION_REF_1=' \
  --form-string '$ACTION_1:0={"id":"60b8cedf1f631afcf52dc0cef72998e367f5bc7ecc","bound":"$@1"}' \
  --form-string '$ACTION_1:1=[{"message":""}]' \
  --form-string '$ACTION_KEY=k59e65b933c13f2cde5f1479485d973d5' \
  --form-string "name=" --form-string "price=-500" | grep -o "text-sm text-red-700\">[^<]*"
grep -c "\"id\"" data/menus.json
```

응답에는 오류 두 줄이 오고 `data/menus.json`의 메뉴는 네 개 그대로예요. 마지막으로 이름에 앞뒤 빈칸을 넣은 `  바닐라라떼  `와 `5200`을 보내면 `바닐라라떼 메뉴를 추가했어요`가 뜨고, 파일에는 `"name": "바닐라라떼"`, `"price": 5200`(숫자)으로 저장돼요. 액션이 `values`가 아니라 검사를 마친 `result.data`를 저장하기 때문이에요.

```
text-sm text-red-700">메뉴 이름을 적어 주세요
text-sm text-red-700">가격은 0원보다 커야 해요
4
```

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `npm install zod` | 서버 검사에 쓸 Zod를 `dependencies`에 넣어요 |
| `const [state, formAction, pending] = useActionState(createMenu, initialState);` | 액션이 돌려준 값, form에 줄 액션, 실행 중 여부를 받아요 |
| `createMenu(prevState: MenuFormState, formData: FormData)` | `useActionState`에 넘기는 액션 모양이에요 |
| `z.string().trim().min(1, "...")` | 앞뒤 빈칸을 빼고 한 글자 이상인지 봐요 |
| `z.coerce.number({ error: "..." }).int("...").positive("...")` | 글자를 숫자로 바꾸고 정수인지, 0보다 큰지 봐요 |
| `MenuSchema.safeParse(values)` | 오류를 던지지 않고 `{ success, data }`나 `{ success, error }`를 돌려줘요 |
| `z.flattenError(result.error).fieldErrors` | 칸 이름별 오류 문구 배열을 꺼내요 |
| `const { pending } = useFormStatus();` | 자기를 감싼 form이 보내는 중인지 알아요(`react-dom`) |
| `defaultValue={state.values?.name}` | 오류 뒤에 적은 값을 칸에 다시 넣어요 |
| `curl -s http://localhost:3000/admin \| grep -o '\$ACTION_ID_[0-9a-f]*'` | 페이지의 액션 숨은 칸 이름을 찾아요 |

## 문제 해결

| 메시지 | 원인 | 해결 |
| --- | --- | --- |
| 빈 이름이나 `-500`, `"price": null`이 `menus.json`에 저장됨 | 검사가 브라우저 `required`뿐이에요 | 액션 안에서 Zod `safeParse`로 검사해요 |
| `error TS2769: No overload matches this call.` `Type 'MenuFormState' is missing the following properties from type 'FormData'` | `useActionState`에 `createMenu(formData)` 모양을 넘겼어요 | `createMenu(prevState, formData)`로 바꿔요 |
| `TypeError: formData.get is not a function` | 첫째 칸에 지난번 state가 들어왔어요 | 위와 같아요 |
| ``You're importing a module that depends on `useActionState` into a React Server Component module.`` | `MenuForm.tsx`에 `'use client'`가 없어요 | 파일 첫 줄에 `"use client";`를 적어요 |
| `Invalid input: expected number, received string` | 폼 값은 늘 글자인데 `z.number()`로 검사했어요 | `z.coerce.number()`로 바꿔요 |
| `'invalid_type_error' does not exist in type '$ZodStringParams'` | Zod 3 예제를 Zod 4에 붙였어요 | `{ error: "..." }`와 `z.flattenError()`로 적어요 |
| `Module '"react"' has no exported member 'useFormStatus'.` | `useFormStatus`를 `react`에서 가져왔어요 | `react-dom`에서 가져와요 |
| 오류가 나면 적은 값이 사라짐 | React 19가 액션 뒤에 폼 칸을 `defaultValue`로 되돌려요 | 오류 때 `values`를 돌려주고 `defaultValue`에 넣어요 |
| 보내는 중에도 버튼이 안 막힘 | `useFormStatus`를 form을 그리는 컴포넌트에서 불렀어요 | 버튼을 `SubmitButton`으로 나눠 form 안에 둬요 |
| 가격을 비웠는데 `가격은 0원보다 커야 해요` | `z.coerce.number()`가 빈칸을 `Number("")`, 곧 0으로 바꿔요 | 저장은 막혀요. 따로 알리려면 `z.string().trim().min(1, "가격을 적어 주세요").pipe(...)`처럼 빈칸 검사를 앞에 둬요 |

## 강사용

<details>
<summary>파일 구조와 다시 만드는 법</summary>

```
slides/              한 장에 한 파일 (1920×1080, 발표자 노트는 <aside>)
tools/
  start/             105 끝 모양 next-cafe (app, components, data)
    app/admin/actions.ts         MenuSchema, MenuFormState, createMenu(prevState, formData)
    components/MenuForm.tsx      'use client', useActionState, 칸별 오류, defaultValue
    components/SubmitButton.tsx  useFormStatus로 버튼 막기
  root/              next.config.ts, .env.example, .gitignore (102)
  cafe-server/api/   notice.json
  make_images.py     102의 메뉴 그림을 그려요
  post.py            /admin 폼을 JS 없이 보내요(숨은 칸을 복사해 curl로)
  zod-demo.cjs       105 스키마에 예시 값을 넣어 safeParse, flattenError 출력을 봐요
  pages.py           장면별 파일(104 폼, 가장 작은 예제, 끝 모양, 함정 여러 개)을 tools/pages/에 써요
  demo.js            dev, curl, build, tsc, zod-demo, Chromium 화면을 실제로 돌려 tools/out/에 남겨요
  gen.py             장 생성 (base.py, slides.py, slides2.py)
next-action-state-slides.html
next-action-state-slides.pdf
```

출력은 `tools/demo.js`로 실제 Next.js 16.5.1, React 19.3.1, Zod 4.6.7, TypeScript 5.9.3, Tailwind 4.3.3, Python 3 `http.server`, Playwright Chromium을 Node.js v26.14.0에서 실행해 옮겼고 경로는 `~/next-cafe`로 바꿔 적었어요. 작업용 프로젝트는 포트 3105로 띄웠고, README의 명령은 수강생 기본값인 3000으로 적었어요. 액션 ID와 `$ACTION_KEY` 값은 그 실행에서 받은 값이에요. 브라우저 화면(메시지 자리, 칸 아래 오류, 회색 버튼, 비워진 칸)은 Chromium으로 찍은 실제 화면이고, 한글은 리눅스 기본 글꼴로 그려졌어요. 회색 버튼은 2초 기다리기를 넣은 액션이 도는 동안 찍었어요. 오류 뒤 폼이 비워지는 동작은 React 19.3.1 `react-dom-client.development.js`의 `startHostTransition`이 액션을 부르기 전에 `requestFormReset`을 부르는 코드로도 확인했어요. `useFormStatus`를 form을 그리는 컴포넌트에서 부르는 함정은 `tsc`가 오류 없이 지나가고 버튼이 2초 동안 그대로인 것까지 확인했어요. `npm install zod`는 npm 10.9.9에서 받은 출력이고, eslint 관련 `npm warn ERESOLVE` 줄은 빼고 적었어요. 두 번 보내기 장면은 액션 앞에 2초 기다리기를 넣고 같은 요청을 거의 동시에 보낸 결과예요. 두 요청이 파일을 동시에 쓰면 한쪽이 `SyntaxError: Unexpected end of JSON input`으로 500이 될 때도 있어요. Google Fonts는 작업 환경에서 받을 수 없어서 `NEXT_FONT_GOOGLE_MOCKED_RESPONSES`로 가짜 글꼴 주소를 주고, `demo.js`가 그 주소에 몇 바이트짜리 가짜 파일을 돌려주는 작은 서버(포트 31105)를 띄워 build했어요. 로그에 나오는 글꼴 경고 줄은 이 때문이라 장면에서는 뺐어요.

```bash
# 104 끝 모양(training/104-next-server-actions/tools/start)을 ~/next-cafe에 두고
cd ~/next-cafe
npm run dev
python3 -I ../ax-engineer-roadmap/training/105-next-action-state/tools/post.py "" -500
# 105 끝 모양(tools/start)으로 바꾼 뒤
python3 -I ../ax-engineer-roadmap/training/105-next-action-state/tools/post.py 바닐라라떼 사천오백
node ../ax-engineer-roadmap/training/105-next-action-state/tools/zod-demo.cjs table
npm run build
```

장 다시 만들기 (이 폴더에서):

```bash
python3 tools/pages.py
PROJ=~/next-cafe PORT=3105 node tools/demo.js
python3 tools/gen.py slides
node ../tools/check.js slides shots
node ../tools/build_player.js slides next-action-state-slides.html
node ../tools/export.js slides next-action-state-slides.pdf
```

</details>

---

<!-- curriculum:nav -->

[← 이전: 104 · Next.js 11: 폼과 Server Action](../104-next-server-actions) · [커리큘럼](../README.md) · [다음: 106 · Next.js 13: useOptimistic와 useTransition →](../106-next-optimistic)

<!-- /curriculum:nav -->
