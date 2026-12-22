# 120 Firebase 4 (실시간 주문 현황) 범위

120 Firebase 4 (실시간 주문 현황)는 코드 태그 f119에서 f120으로 가요. `/my-orders`와 `/admin/orders`를 `onSnapshot`으로 바꾸고 `useEffect` 정리 함수(`stopOrders()`, `stopAuth()`)를 두는 것, 정리하지 않으면 듣기가 쌓인다는 실험, `scripts/make-admin.mjs`의 `setCustomUserClaims(uid, { admin: true })`와 다시 로그인해야 붙는 클레임, 규칙 `request.auth.token.admin == true`, `proxy.ts`와 `requireAdmin`의 403, 쓰는 곳이 없어진 `GET /api/orders` 지우기, 메뉴 사진을 `public/images`의 `MENU_IMAGES`에서 고르기(`z.enum`)를 다뤄요. Cloud Storage, Functions, 푸시 알림, 오프라인 저장, Realtime Database는 120에서 다루지 않아요. 읽기 횟수 비교(새로 고침과 `onSnapshot`)는 계산 값이라고 밝혀요.
