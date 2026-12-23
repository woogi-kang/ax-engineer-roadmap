# React 4강 · TypeScript 기초

> 자바스크립트 1~12강에서 쓴 JS는 틀린 값을 넣어도 오류 없이 `5000500`이나 `NaN`을 찍고 지나가요. TypeScript는 변수와 매개변수에 어떤 값이 들어가는지 적어 두는 JS예요. 적어 두면 실행하기 전에 VS Code가 틀린 곳에 빨간 줄을 그어 줘요. 2강에서 만든 React 프로젝트의 `App.tsx`도 TypeScript 파일이에요. 이번에는 React 없이 `~/ts-basics` 폴더의 `main.ts` 하나로 기본 문법을 익혀요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/83-ts-basics/ts-basics-slides.html) · [PDF 받기](https://axroadmap.com/decks/83-ts-basics/ts-basics-slides.pdf) | [React 3강 · 프로젝트 구조 이해하기](../82-react-structure) | [React 5강 · Tailwind CSS로 스타일링](../84-tailwind-css) |

<!-- /curriculum:top -->

## 학습 목표

- 같은 실수를 JS는 실행한 뒤에, TypeScript는 실행하기 전에 알려 준다는 것을 말할 수 있어요.
- `npm install -D typescript`로 폴더에 TypeScript를 넣고, `npx tsc --noEmit main.ts`로 검사하고 `node main.ts`로 실행할 수 있어요.
- 변수, 배열, 객체에 `: string` `: number` `: boolean` `number[]` `{ name: string }`으로 타입을 적을 수 있어요.
- `type`으로 객체 모양에 이름을 붙이고, `?`로 없어도 되는 키를, `"S" | "M" | "L"`로 고를 값을 정할 수 있어요.
- 함수 매개변수와 돌려줄 값에 타입을 적을 수 있어요.
- `is not assignable to`, `does not exist on type`, `is missing` 같은 빨간 줄 메시지를 읽고 고칠 수 있어요.

## 시작하기 전에

- 1강의 `npm init -y`와 Node.js(nvm)를 써요. `node main.ts`로 TypeScript 파일을 바로 실행하려면 Node.js 22.18 이상이 필요해요(수업은 Node.js 26). `node -v`로 확인해요.
- 자바스크립트 1~12강의 JS 문법(`let` `const`, 함수, 화살표 함수, 배열 메서드, 객체, `?.` `??`, `JSON.parse`)을 그대로 써요. TypeScript는 그 위에 타입만 더해요.
- 2강에서 만든 `my-cafe` 프로젝트는 26쪽에서 한 번 열어 봐요.
- 클래스는 아직 배우지 않아서 이 챕터에 넣지 않았어요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 들어가기 | 1~2 | 표지, 순서 |
| 1 · 왜 TypeScript인가 | 3~6 | 오류 없이 틀린 값이 나오는 JS, `if` 안의 오타가 밤에 터지는 장면, 같은 코드를 `main.ts`에 적으면 생기는 빨간 줄, 큰 그림 |
| 2 · 검사하고 실행하기 | 7~10 | `~/ts-basics`에 설치, `npx tsc --noEmit main.ts`로 검사, `node main.ts`는 검사 없이 실행, 타입을 지운 `main.js` |
| 3 · 값, 배열, 객체에 타입 | 11~14 | `: string` `: number` `: boolean`, 값을 넣으면 알아내는 타입, `number[]`, 객체 모양 |
| 4 · type과 interface | 15~18 | `type Menu`, 없어도 되는 키 `?`와 `main.tsx`의 `!`, 고를 값 `"S" \| "M" \| "L"`, `interface`와 비교 |
| 5 · 함수에 타입 | 19~22 | 매개변수와 돌려줄 값, 빠진 인자와 기본값, `filter` `map` `reduce`의 매개변수, JS와 비교표 |
| 6 · 오류와 실제 상황 | 23~29 | 메시지 읽기, `any`, 밖에서 들어온 값, React의 `npm run dev`와 `npm run build`, 장바구니, 사이즈 주문, 메뉴 카드 |
| 정리 | 30~32 | 막힐 때, 언제 무엇을 적는지, 한 장 요약 |

## 핵심 개념

```
main.ts (JS 문법 + 타입)
   ├─ 검사: VS Code 빨간 줄, npx tsc --noEmit main.ts   틀린 곳을 알려 주고 실행은 안 해요
   └─ 실행: 타입을 지운 JS를 node와 브라우저가 실행     검사는 안 해요
```

- 타입은 "이 칸에는 이런 값이 들어가요"라는 약속이에요. `string`은 글자, `number`는 숫자, `boolean`은 `true`와 `false`예요.
- 값을 바로 넣는 변수(`let price = 5000;`)는 TypeScript가 타입을 알아내요. 값이 나중에 들어오는 함수 매개변수에는 꼭 적어요.
- 검사와 실행은 따로예요. `node main.ts`와 React의 `npm run dev`는 빨간 줄이 있어도 실행해요. 빨간 줄은 직접 고치고, React 프로젝트는 `npm run build`가 한 번 더 검사해요.
- 타입은 실행할 때 지워져요. 그래서 `JSON.parse`처럼 밖에서 들어온 값은 TypeScript도 실행 전에는 몰라요.
- 3강 `main.tsx`의 `getElementById('root')!` 끝에 붙은 `!`는 "없을 리 없어요"라고 검사기에 알려 주는 표시예요. 지우면 못 찾았을 때의 `null`을 챙기라는 빨간 줄이 생겨요. 검사만 넘어갈 뿐 실행할 때 챙겨 주지는 않아서, 우리 코드에서는 `??`를 먼저 써요.

## 실습

아래 명령과 출력은 Node.js v26.14.0과 TypeScript 7.0.2로 실제로 실행한 결과예요.

사이트의 "바로 쳐 보기" 칸은 `node main.ts`처럼 타입을 지우고 실행만 해요. 타입을 어겨도 알려 주지 않으니 검사는 VS Code와 `npx tsc`로 해요. 칸 세 개에는 틀린 코드와 실제 검사 출력을 같이 넣어 두었어요. 출력을 읽고 고칠 자리를 찾아 봐요.

### 1. 연습 폴더 만들기

```bash
mkdir ~/ts-basics
cd ~/ts-basics
npm init -y
npm install -D typescript
npx tsc -v
```

```
Version 7.0.2
```

VS Code에서 File > Open Folder로 `ts-basics`를 열고 `main.ts` 파일을 만들어요. `-D`는 개발할 때만 쓰는 도구라는 표시라서 `package.json`의 `devDependencies`에 적혀요.

### 2. 검사하고 실행하기

`main.ts`에 아래를 적고 저장해요. VS Code가 `"500"` 아래에 빨간 줄을 그어요.

```typescript
function addShot(price: number, shot: number) {
  return price + shot;
}

console.log(addShot(4500, 500));
console.log(addShot(4500, "500"));
```

```bash
npx tsc --noEmit main.ts
```

```
main.ts:6:27 - error TS2345: Argument of type 'string' is not assignable to parameter of type 'number'.

6 console.log(addShot(4500, "500"));
                            ~~~~~


Found 1 error in main.ts:6
```

`main.ts:6:27`은 파일, 6번째 줄, 27번째 칸이에요. `TS2345`는 오류 번호, `~~~`는 틀린 자리예요. 그래도 `node main.ts`는 검사 없이 실행해요.

```bash
node main.ts
```

```
5000
4500500
```

`"500"`을 `500`으로 고치고 다시 검사하면 아무것도 나오지 않아요. 조용하면 통과예요.

### 3. 객체 모양에 이름 붙이기

```typescript
type Menu = {
  name: string;
  price: number;
  soldOut: boolean;
};

const latte: Menu = { name: "라떼", price: 5000, soldOut: true };
const menus: Menu[] = [
  latte,
  { name: "모카", price: 5500, soldOut: false },
  { name: "녹차", price: 4800, soldout: false },
];
console.log(menus.length);
```

`soldout` 아래에 빨간 줄이 생기고, 메시지가 `Did you mean to write 'soldOut'?`으로 고칠 이름을 알려 줘요.

### 4. 없어도 되는 키와 ??

```typescript
type Order = {
  menu: string;
  qty: number;
  memo?: string;
};

const a: Order = { menu: "라떼", qty: 1 };
const b: Order = { menu: "모카", qty: 2, memo: "샷 추가" };

console.log(a.memo ?? "요청 없음");
console.log(b.memo ?? "요청 없음");
```

```
요청 없음
샷 추가
```

`a.memo.length`처럼 바로 꺼내면 `'a.memo' is possibly 'undefined'.` 빨간 줄이 생기고, 그냥 실행하면 그 줄에서 `TypeError`로 멈춰요.

### 5. 고를 값 정하기

```typescript
type Size = "S" | "M" | "L";

function sizePrice(size: Size) {
  if (size === "L") {
    return 500;
  }
  return 0;
}

console.log(sizePrice("L"));
console.log(sizePrice("XL"));
```

`"XL"`에 빨간 줄이 생겨요. 그냥 실행하면 오류 없이 `500`과 `0`이 찍혀요.

### 6. 함수 매개변수와 돌려줄 값

```typescript
type CartItem = { name: string; price: number; qty: number };

const cart: CartItem[] = [
  { name: "아메리카노", price: 4500, qty: 2 },
  { name: "라떼", price: 5000, qty: 1 },
];

function cartTotal(items: CartItem[]): number {
  return items.reduce((sum, item) => sum + item.price * item.qty, 0);
}

cart.push({ name: "모카", price: 5500, qty: 1 });
console.log(`합계 ${cartTotal(cart)}원`);
```

```
합계 19500원
```

`qty: "1"`처럼 글자를 넣으면 `push` 줄에 빨간 줄이 생겨요.

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `npm install -D typescript` | 이 폴더에 TypeScript(검사 프로그램 tsc)를 설치 |
| `npx tsc -v` | 설치한 TypeScript 버전 보기 |
| `npx tsc --noEmit main.ts` | 파일을 검사만 하기 (JS 파일은 안 만들어요) |
| `npx tsc main.ts` | 타입을 지운 `main.js` 만들기 (비교한 뒤 `main.js`는 지워요) |
| `node main.ts` | 타입을 지우고 실행 (검사는 안 해요, Node.js 22.18 이상) |
| `npx tsc -b` | React 프로젝트의 타입을 검사만 하기 |
| `npm run build` | React 프로젝트에서 검사한 뒤 빌드 (오류가 있으면 멈춰요) |
| `let price: number = 5000;` | 변수에 타입 적기 |
| `const prices: number[] = [];` | 숫자만 담는 배열 |
| `type Menu = { name: string; price: number };` | 객체 모양에 이름 붙이기 |
| `memo?: string` | 없어도 되는 키 |
| `type Size = "S" \| "M" \| "L";` | 고를 수 있는 값 정하기 |
| `function total(price: number, qty: number): number { }` | 매개변수와 돌려줄 값의 타입 |

## 문제 해결

| 메시지 | 원인 | 해결 |
| --- | --- | --- |
| `node main.ts`가 오류를 내요 | Node.js가 22.18보다 낮아요 | `node -v`를 보고 1강의 nvm으로 수업 버전(26)으로 바꿔요 |
| `This is not the tsc command you are looking for` | TypeScript를 설치하지 않은 폴더예요. `npx`가 이름만 같은 다른 패키지를 받아 실행했어요 | `cd ~/ts-basics` 뒤 `npm install -D typescript` |
| 빨간 줄이 있는데 실행은 돼요 | `node`와 `npm run dev`는 검사를 안 해요 | 빨간 줄부터 고치고 다시 검사해요. `~/ts-basics`에서는 `npx tsc --noEmit main.ts`, `my-cafe` 같은 React 프로젝트에서는 `npx tsc -b`예요 |
| `my-cafe`에서 `npx tsc --noEmit`은 조용한데 `npm run build`는 오류를 내요 | React 프로젝트 맨 위의 `tsconfig.json`에는 검사할 파일이 적혀 있지 않아요. 그래서 이 명령은 아무 파일도 검사하지 않고 끝나요 | `npx tsc -b`나 `npm run build`로 검사해요 |
| `Parameter 'price' implicitly has an 'any' type.` | 매개변수에 타입을 안 적었어요 | `price: number`처럼 적어요 |
| `Type 'string' is not assignable to type 'number'.` | 숫자 자리에 글자를 넣었어요 | 넣는 값이나 적은 타입 중 틀린 쪽을 고쳐요 |
| `Property 'prcie' does not exist on type ...` | 없는 키 이름(오타)이에요 | `Did you mean` 뒤의 이름으로 고쳐요 |
| `Property 'price' is missing in type ...` | 꼭 있어야 하는 키가 빠졌어요 | 키를 채우거나 없어도 되면 `?`를 붙여요 |
| `'a.memo' is possibly 'undefined'.` | `?`가 붙은 키를 바로 꺼냈어요 | `??`나 `?.`로 없을 때를 챙겨요 |
| 멀쩡하던 `main.ts`에 `Duplicate function implementation.`이나 `Cannot redeclare block-scoped variable 'price'.`가 생겼어요 | `npx tsc main.ts`로 만든 `main.js`가 VS Code에 열려 있어요. 같은 이름이 두 파일에 있다고 봐요 | `main.ts`는 그대로 두고 `main.js`를 지워요 |
| `Cannot redeclare block-scoped variable 'open'.` | `import` `export`가 없는 파일에서 브라우저에 이미 있는 이름을 썼어요 | `openMenus`처럼 다른 이름을 써요 |
| 검사는 통과했는데 `2 + 1`이 `21`이에요 | `JSON.parse`로 밖에서 들어온 값은 TypeScript가 몰라요 | `Number()`로 바꾸거나 직접 확인해요 |

## 강사용

<details>
<summary>파일 구조와 다시 만드는 방법</summary>

```
slides/
  deck.json        슬라이드 순서와 파트 구분
  *.html           한 장에 한 파일 (1920×1080, 발표자 노트는 <aside>)
tools/
  snippets/        장마다 넣은 main.ts, main.js 원본 (저장 전 모양)
  demo.js          ~/ts-basics를 새로 만들어 npm init, npm install -D typescript를 하고,
                   snippets를 Prettier로 저장해 npx tsc --noEmit과 node로 실행해요.
                   React 장은 npm create vite@latest my-cafe로 만든 프로젝트에서 npm run dev와 build를 실행해요
  out/             Prettier가 정리한 코드와 ts.json(tsc 출력, 오류 위치, node 출력)
  gen.py           이 챕터의 장 생성
ts-basics-slides.html   배포용 HTML
ts-basics-slides.pdf    슬라이드 PDF
```

- 터미널 줄은 TypeScript 7.0.2의 `npx tsc --noEmit main.ts`(색 포함)와 Node.js v26.14.0의 `node main.ts`를 실제로 실행한 출력이에요. 터미널 창과 VS Code 편집기는 그 결과로 그린 그림이에요.
- VS Code의 빨간 물결선, 말풍선, PROBLEMS 칸은 `tsc`가 알려 준 줄, 칸, 메시지 그대로 그렸어요. 이름에 마우스를 올린 타입 말풍선(`let price: number` 등)과 고를 값 목록은 VS Code 모양으로 그린 그림이에요.
- 1파트의 JS 장은 같은 폴더에서 `node main.js`로 실행하고, 폴더 이름만 `js-basics`로 바꿔 적었어요. 오류 아래 Node 안쪽 `at` 줄은 한 줄로 줄였어요.
- 2강 Vite 템플릿의 `App.tsx`는 Prettier를 거치지 않은 템플릿 모양 그대로예요.
- 클래스, 제네릭(`Array<number>`), `as`, `unknown`, `enum`, `tsconfig.json` 설정, props와 state의 타입은 이 챕터에서 다루지 않아요.

검사, HTML, PDF를 만드는 공용 도구(`check.js`, `build_player.js`, `export.js`)는 맨 위 [tools/](../tools)에 한 벌만 있어요. 명령은 이 폴더에서 쳐요.

```bash
node tools/demo.js
python3 tools/gen.py slides
node ../tools/check.js slides shots
node ../tools/build_player.js slides ts-basics-slides.html
node ../tools/export.js slides ts-basics-slides.pdf
```

</details>

---

<!-- curriculum:nav -->

[← 이전: React 3강 · 프로젝트 구조 이해하기](../82-react-structure) · [커리큘럼](../README.md) · [다음: React 5강 · Tailwind CSS로 스타일링 →](../84-tailwind-css)

<!-- /curriculum:nav -->
