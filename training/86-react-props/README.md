# React 7강 · props로 데이터 전달하기

> 6강에서 화면을 컴포넌트로 나눴지만 메뉴 카드는 컴포넌트로 만들지 않았어요. 카드를 `MenuCard` 하나로 만들면 세 장 모두 아메리카노가 돼요. 이번에는 부모가 태그에 이름과 가격을 적어 넘기고, 자식이 props로 받아 메뉴마다 다른 카드를 그려요. 실습은 6강까지 고친 `~/my-cafe` 프로젝트를 이어서 고쳐요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/86-react-props/react-props-slides.html) · [PDF 받기](https://axroadmap.com/decks/86-react-props/react-props-slides.pdf) | [React 6강 · 컴포넌트 만들기](../85-react-components) | [React 8강 · 리스트 렌더링 (map)](../87-react-lists) |

<!-- /curriculum:top -->

## 학습 목표

- 컴포넌트에 값을 넘기지 않으면 무엇이 불편한지 말할 수 있어요.
- 부모 컴포넌트에서 `<MenuCard name="라떼" price={5000} />`처럼 props를 넘길 수 있어요. 글자는 큰따옴표, 숫자는 중괄호예요.
- 자식 컴포넌트에서 매개변수 `props`로 받고 `props.name`처럼 꺼낼 수 있어요.
- `type MenuCardProps`로 받을 값의 모양을 적고, `{ name, price }`로 꺼내 받을 수 있어요.
- `size?: string`과 `size = "M"`으로 안 넘겨도 되는 값과 기본값을 정할 수 있어요.
- 태그 사이에 넣은 내용을 `children`으로 받아 그릴 수 있어요.
- 받은 props는 고치지 않고 새 변수에 계산해요.

## 시작하기 전에

- 6강에서 만든 `~/my-cafe`(`src/components`의 `Header`, `MenuList`, `OrderButton`, `Footer`)가 있어야 해요. 앞 강의 파일이 없거나 다르면 [시작 파일](./start/)을 받아 `my-cafe` 폴더에 덮어써요. `my-cafe`부터 새로 만든다면 [2강 실습 1~2번](../81-vite-react)을 하고 `npm install tailwindcss @tailwindcss/vite`를 친 다음에 덮어써요.
- HTML과 CSS 1강의 HTML 속성, 자바스크립트 4강의 매개변수와 기본값, 자바스크립트 6강의 구조 분해, 4강의 객체 type을 다시 써요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 1 · 왜 props가 필요한가요 | 3~6 | 카드 세 장이 똑같은 코드, 컴포넌트로 만들면 모두 아메리카노, 부모와 자식 큰 그림, 넘기는 곳 한 줄과 받는 곳 한 줄 |
| 2 · 넘기고 받기 | 7~11 | 속성처럼 넘기기, 매개변수 props로 받기, `console.log(props)`, type으로 모양 적기, `{ name, price }`로 꺼내 받기 |
| 3 · 기본값, children, 읽기 전용 | 12~16 | `size?`와 기본값, `children`, 받은 props를 고치면 나는 오류, 새 변수로 계산하기, 앞 챕터와 비교 |
| 4 · 오류와 함정 | 17~22 | 숫자 자리에 글자, 따옴표도 중괄호도 없는 값, 빠뜨린 값, 이름 오타, 중괄호 없이 받기, 빠뜨린 `{children}` |
| 5 · 실제 상황 | 23~25 | 디저트 구역 더하기, 커피만 할인, 버튼 글자를 두 층 넘기기 |
| 정리 | 26~28 | 막힐 때 보는 메시지 표, 언제 무엇을 쓰는지, 한 장 요약 |

## 핵심 개념

- props는 부모 컴포넌트가 자식 컴포넌트에 넘기는 값이에요. properties(속성)를 줄인 말이에요.
- 넘길 때는 HTML 속성처럼 `이름=값`으로 적어요. 글자는 `name="라떼"`, 숫자처럼 JS 값은 `price={5000}`이에요. `price="5000"`은 글자 5000이 넘어가고, `price=5000`은 문법 오류예요.
- 자식은 넘어온 값을 객체 하나로 받아요. `{ name: "라떼", price: 5000 }`이 `props`에 들어가요.
- 받을 값의 모양은 `type MenuCardProps`로 적어요. 타입을 적어 두면 빠뜨리거나 잘못 넘긴 값을 VS Code가 바로 빨간 밑줄로 알려 줘요.
- 값은 부모에서 자식으로 한 방향으로만 흘러요. 자식은 받은 값을 읽기만 하고, 바꾼 값이 필요하면 `const salePrice = price - 500;`처럼 새 변수에 계산해요. `{ price }`로 꺼내 받은 값은 `price = price - 500;`이라고 적어도 오류가 안 나지만, 원래 가격이 사라져서 나중에 헷갈려요.

## 실습

### 1. 개발 서버 켜기

```bash
cd ~/my-cafe
npm run dev
```

브라우저에서 `http://localhost:5173`을 열어 둬요. 저장할 때마다 화면이 바로 바뀌어요.

### 2. MenuCard 만들고 props로 받기

`src/components/MenuCard.tsx`를 새로 만들어요. 6강의 `MenuList.tsx`에 있던 카드 div 하나를 옮기고, 이름과 가격 자리에 받은 값을 넣어요.

```tsx
import OrderButton from "./OrderButton";

type MenuCardProps = {
  name: string;
  price: number;
};

function MenuCard({ name, price }: MenuCardProps) {
  return (
    <div className="mx-auto mt-6 max-w-sm rounded-2xl border border-amber-200 bg-white p-6 shadow-md hover:bg-amber-100">
      <h2 className="text-2xl font-bold text-amber-900">{name}</h2>
      <p className="mt-2 text-lg text-amber-700">{price}원</p>
      <OrderButton />
    </div>
  );
}

export default MenuCard;
```

처음에는 `function MenuCard(props: MenuCardProps)`로 받고 `{props.name}`, `{props.price}`로 꺼내도 돼요. 위 코드는 자바스크립트 6강의 구조 분해로 꺼내 받은 모양이고, 수업에서도 이 모양을 써요.

### 3. MenuList에서 넘기기

`src/components/MenuList.tsx`의 카드 세 개를 `MenuCard` 세 줄로 바꿔요.

```tsx
import MenuCard from "./MenuCard";

function MenuList() {
  return (
    <section>
      <MenuCard name="아메리카노" price={4500} />
      <MenuCard name="라떼" price={5000} />
      <MenuCard name="모카" price={5500} />
    </section>
  );
}

export default MenuList;
```

저장하면 화면은 바꾸기 전과 같아요. 카드 모양을 고칠 때는 이제 `MenuCard.tsx` 한 곳만 고쳐요.

### 4. 기본값 정하기

`MenuCard.tsx`에 사이즈를 더해요. 대부분 M이라 기본값을 정해요.

```tsx
type MenuCardProps = {
  name: string;
  price: number;
  size?: string;
};

function MenuCard({ name, price, size = "M" }: MenuCardProps) {
```

카드 안에는 `<p className="mt-1 text-sm text-amber-600">{size} 사이즈</p>`를 더해요. 라떼만 `<MenuCard name="라떼" price={5000} size="L" />`로 넘기면 라떼는 L, 나머지는 M이 나와요.

### 5. children으로 구역 만들기

`src/components/MenuSection.tsx`를 만들어요.

```tsx
import type { ReactNode } from "react";

type MenuSectionProps = {
  title: string;
  children: ReactNode;
};

function MenuSection({ title, children }: MenuSectionProps) {
  return (
    <section>
      <h2 className="mt-10 text-center text-2xl font-bold text-amber-900">
        {title}
      </h2>
      {children}
    </section>
  );
}

export default MenuSection;
```

`MenuList.tsx`에서 카드 세 줄을 `MenuSection`으로 감싸요.

```tsx
import MenuCard from "./MenuCard";
import MenuSection from "./MenuSection";

function MenuList() {
  return (
    <MenuSection title="커피">
      <MenuCard name="아메리카노" price={4500} />
      <MenuCard name="라떼" price={5000} size="L" />
      <MenuCard name="모카" price={5500} />
    </MenuSection>
  );
}

export default MenuList;
```

### 6. console.log로 props 보기

지금 `MenuCard`는 중괄호로 꺼내 받아서 `props`라는 이름이 없어요. 꺼낸 값을 중괄호로 다시 묶어 찍어요. `MenuCard` 함수의 `return` 위에 이 줄을 넣고 F12의 Console 탭을 열어요.

```tsx
console.log({ name, price, size });
```

```
{name: '아메리카노', price: 4500, size: 'M'}
{name: '아메리카노', price: 4500, size: 'M'}
{name: '라떼', price: 5000, size: 'L'}
{name: '라떼', price: 5000, size: 'L'}
{name: '모카', price: 5500, size: 'M'}
{name: '모카', price: 5500, size: 'M'}
```

사이즈를 안 넘긴 두 카드에는 기본값 M이 들어 있어요. 9쪽처럼 `props`로 받는 모양이라면 `console.log(props);`를 적어요.

카드 한 장에 두 줄씩 찍혀요. 개발 중에만 React가 한 번 더 그려 보며 실수를 찾기 때문이에요. 확인했으면 이 줄은 지워요.

### 7. 더 해 보기: 디저트, 할인, 예약 버튼

23~25쪽의 요청 세 가지를 모두 넣은 코드예요. 디저트에는 사이즈가 없으니 `size`는 뺐어요.

<details>
<summary>전체 코드 보기</summary>

`src/components/OrderButton.tsx`

```tsx
type OrderButtonProps = {
  text: string;
};

function OrderButton({ text }: OrderButtonProps) {
  return (
    <button className="mt-4 rounded-full bg-green-700 px-5 py-2 font-bold text-white">
      {text}
    </button>
  );
}

export default OrderButton;
```

`src/components/MenuCard.tsx`

```tsx
import OrderButton from "./OrderButton";

type MenuCardProps = {
  name: string;
  price: number;
  discount?: number;
  buttonText?: string;
};

function MenuCard({
  name,
  price,
  discount = 0,
  buttonText = "담기",
}: MenuCardProps) {
  const salePrice = price - discount;
  return (
    <div className="mx-auto mt-6 max-w-sm rounded-2xl border border-amber-200 bg-white p-6 shadow-md hover:bg-amber-100">
      <h2 className="text-2xl font-bold text-amber-900">{name}</h2>
      <p className="mt-2 text-lg text-amber-700">{salePrice}원</p>
      <OrderButton text={buttonText} />
    </div>
  );
}

export default MenuCard;
```

`src/components/MenuList.tsx`

```tsx
import MenuCard from "./MenuCard";
import MenuSection from "./MenuSection";

function MenuList() {
  return (
    <>
      <MenuSection title="커피">
        <MenuCard name="아메리카노" price={4500} discount={500} />
        <MenuCard name="라떼" price={5000} discount={500} />
        <MenuCard name="모카" price={5500} discount={500} />
      </MenuSection>
      <MenuSection title="디저트">
        <MenuCard name="치즈케이크" price={6000} buttonText="예약" />
        <MenuCard name="쿠키" price={3000} buttonText="예약" />
      </MenuSection>
    </>
  );
}

export default MenuList;
```

</details>

커피는 4000원, 4500원, 5000원에 담기 버튼이 나오고, 디저트는 6000원, 3000원 그대로 예약 버튼이 나와요.

8강은 5번까지 한 모양에서 시작해요. 해 봤으면 세 파일을 되돌려 두거나 [8강 시작 파일](../87-react-lists/start)을 덮어써요.

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `<MenuCard name="라떼" price={5000} />` | 부모가 자식에게 글자와 숫자를 넘겨요 |
| `function MenuCard(props: MenuCardProps)` | 넘어온 값을 객체 하나로 받아요 |
| `{props.name}` | 받은 값을 화면에 넣어요 |
| `type MenuCardProps = { name: string; price: number };` | 받을 값의 모양을 적어요 |
| `function MenuCard({ name, price }: MenuCardProps)` | 꺼내 받아서 `{name}`처럼 바로 써요 |
| `size?: string` | 안 넘겨도 되는 값이에요 |
| `size = "M"` | 안 넘겼을 때 쓸 기본값이에요 |
| `import type { ReactNode } from "react";` | children의 타입을 가져와요 |
| `children: ReactNode` | 태그 사이에 넣은 내용을 받아요 |
| `const salePrice = price - 500;` | 받은 값은 그대로 두고 새 변수에 계산해요 |

## 문제 해결

| 메시지 | 원인 | 해결 |
| --- | --- | --- |
| `Type 'string' is not assignable to type 'number'.` | 숫자 자리에 `price="4500"`처럼 글자를 넘겼어요. 화면은 멀쩡해 보여도 500을 더하면 4500500원이 돼요 | `price={4500}`처럼 중괄호로 넘겨요 |
| `[PARSE_ERROR] Unexpected token`(Vite 빨간 화면) | `price=4500`처럼 따옴표도 중괄호도 없어요 | 글자는 `"..."`, 그 밖의 값은 `{...}`로 감싸요 |
| `Property 'price' is missing in type ...` | 꼭 넘길 값을 빠뜨렸어요. 화면에는 "원"만 나와요 | 빠진 props를 넘기거나, 안 넘겨도 되는 값이면 type에 `?`를 붙여요 |
| `Property 'nmae' does not exist on type ...` | props 이름 오타예요. 이름 없는 카드가 그려져요 | type에 적은 이름과 똑같이 적어요 |
| `Objects are not valid as a React child (found: object with keys {name, price})` | `MenuCard(name: string, price: number)`처럼 매개변수 두 개로 받았어요 | `({ name, price }: MenuCardProps)`로 꺼내 받아요 |
| `props is not defined`(Console, 화면이 하얘요) | `{ name, price }`로 꺼내 받아 놓고 `props`를 썼어요 | `props.price` 대신 `price`라고 적어요 |
| `Cannot assign to read only property 'price' of object`(화면이 하얘요) | 받은 props를 고쳤어요 | 새 변수(`const salePrice = ...`)에 계산해요 |
| `'children' is declared but its value is never read.` | children을 받고 `{children}`을 안 적었어요. 제목만 남고 카드가 사라져요. `npm run build`는 이 메시지로 멈춰요 | 그릴 자리에 `{children}`을 적어요 |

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
  base.py          편집기, 브라우저, Console, Vite 오류 화면, VS Code 말풍선 그림
  gen.py           장 생성 (slides.py, slides2.py를 차례로 실행)
react-props-slides.html   배포용 HTML
react-props-slides.pdf    슬라이드 PDF
start/                    실습을 시작할 때의 my-cafe 파일 (6강 끝)
```

- 화면 캡처, Console, Vite 빨간 화면, VS Code 빨간 밑줄 메시지는 모두 `demo.js`가 실제로 실행한 값이에요. Node.js v22.23.5, Vite 8.4.1, React 19.3.1, TypeScript 7.0.2, Tailwind CSS 4.3.5, Prettier 3.8.1, Chromium 158을 썼어요. 수업 기준 Node.js는 26이지만 이 덱이 보여 주는 출력은 Node 버전과 상관없어요.
- Vite 빨간 화면의 `/tmp/work/my-cafe` 경로는 만들 때 쓴 임시 폴더예요. VS Code 창과 말풍선 모양은 그림으로 그렸어요.
- 카드 컴포넌트 이름은 8~10강과 같게 `MenuCard`(`src/components/MenuCard.tsx`, `{price}원`)로 맞췄어요.
- 다루지 않은 것: `map`으로 여러 개 그리기(8강), `useState`와 `useEffect`(9강), 함수를 props로 넘기기(10강), `fetch`(이름만), `key`, `interface`, `{...props}`, Context.

```bash
python3 tools/pages.py
node tools/demo.js
python3 tools/gen.py slides
node ../tools/check.js slides shots
node ../tools/build_player.js slides react-props-slides.html
node ../tools/export.js slides react-props-slides.pdf
```

</details>

---

<!-- curriculum:nav -->

[← 이전: React 6강 · 컴포넌트 만들기](../85-react-components) · [커리큘럼](../README.md) · [다음: React 8강 · 리스트 렌더링 (map) →](../87-react-lists)

<!-- /curriculum:nav -->
