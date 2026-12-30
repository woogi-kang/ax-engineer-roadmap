# 220 화면, 규칙, 저장 나누기 범위

220 `next-layers`(화면, 규칙, 저장 나누기, 풀스택 코드 구조 2강)는 장바구니의 Server Action에만 적은 "한 번에 10잔까지"를 `POST /api/orders`가 지키지 않아 99잔이 201로 저장되는 장면에서 시작해요. 검사, 품절, 합계를 `rules/order.ts` 한 파일로 모으고, 입구(`app/`)와 저장(`data/`)이 그 파일을 부르게 바꿔요. 이어서 메뉴의 저장을 JSON 파일에서 1강의 FastAPI로 옮기고 화면 파일이 그대로인지 확인해요. 112강 끝 코드를 새 폴더 `~/practice/next-layers`에 복사해서 써요.

## 끝나면 할 수 있는 일

- 같은 규칙이 두 벌일 때 어디로 새는지 `curl`로 보여 줘요.
- 코드를 입구, 규칙, 저장으로 나누고 규칙이 바깥을 부르지 않게 지켜요.
- `node --test`로 규칙만 시험하고, ESLint의 `no-restricted-imports`로 방향을 지켜요(적은 이름만 막아요).
- `openapi-typescript`로 FastAPI의 타입을 만들고 `data/menus.ts`의 속만 바꿔요.
- 읽기만 옮긴 저장이 왜 위험한지 말하고, 못 옮긴 쓰기는 막아요.
- 두 앱이 같은 규칙을 적을 때 어느 쪽이 주인인지 정하고, 나누지 않을 코드를 골라요.

## 앞에서 배운 것

- Server Action과 zod(104~105), Route Handler(107), 장바구니와 주문(109, 112), `use cache`와 캐시 비우기(100), 함수 이름을 두고 속만 바꾼 Supabase와 Firebase 과목(113~120), FastAPI의 `/openapi.json`(131), 1강의 세 칸과 방향 시험(219).
- 여기서 처음 나오는 것: `rules/` 폴더, zod의 `refine`, `node --test`와 `node:assert`, `"type": "module"`, `allowImportingTsExtensions`, `no-restricted-imports`, `openapi-typescript`, 바깥 모양을 바꾸는 함수(`toMenu`).

## 다루는 것

- 장바구니는 막고 API는 받는 99잔, 두 파일의 `OrderSchema`, 새지 않은 품절 검사와 그 까닭.
- Next.js의 입구 세 가지, 규칙이 메뉴 목록을 인자로 받는 까닭, 두 입구가 다르게 답하는 것.
- 메뉴마다가 아니라 모두 더한 잔 수를 보는 `refine`, 규칙 시험 네 개와 일부러 고장 내기, 설정 두 줄이 없을 때 나오는 경고와 오류.
- 메뉴를 부르는 여섯 곳, `image`가 빠진 것을 찾는 `tsc`, 가격을 바꿔 주문 합계로 확인하기.
- 읽기만 옮겼을 때 헛도는 품절 버튼, 오류를 던져 막아 두기, "준비 중"과 "접수".
- 얻은 것과 낸 것, 그대로 둔 곳, Next.js 문서의 Data Access Layer와 Feature-Sliced Design(표로만).

## 다루지 않는 것

- 주문 전체를 FastAPI로 옮기기. 로그인이 필요하고 메뉴를 한 번에 하나씩 받아서 모양이 많이 달라요.
- Feature-Sliced Design 실습, 모노레포의 공용 패키지, 화면 시험(React와 Next.js 과목의 테스트 강의), 실행할 때의 응답 검사(노트에 이름만 적어요).

## 다음 강의로 넘기는 모양

끝 코드는 `220-next-layers/tools/end`예요(그림은 `start/public`과 같아서 뺐어요). `rules/order.ts`, `rules/order.test.ts`, `lib/cafe-api.d.ts`가 늘었고 `npm test`, `npx eslint rules`로 규칙과 방향을 확인해요. 3강은 1강의 FastAPI 코드로 이어지고, 4강의 Next.js 부분이 이 코드를 써요.

## 근거

- 화면과 숫자는 `220-next-layers/tools/demo.py`가 2026-12-30에 Linux에서 Node.js 26.15.1, Next.js 16.5.1, zod 4.6.7, TypeScript 5.9.3, ESLint 10.17.0, openapi-typescript 7.13.0으로 실행한 결과예요. 전체 출력은 `tools/out/res.json`에 있어요.
- 장바구니와 품절 버튼은 브라우저로 누르지 않고, 화면이 보내는 것과 같은 Server Action 요청(`tools/action.sh`)으로 확인했어요. Mac과 Windows에서는 실행하지 않았어요.
- Data Access Layer를 권하는 글과 폴더 구조를 정해 주지 않는다는 글은 설치된 `next` 패키지의 `dist/docs`(`guides/data-security.md`, `getting-started/project-structure.md`)에서 읽었어요.
