# 흐름도 견본: Mermaid로 옮긴 모습

고르기 위한 견본이에요. 이 브랜치는 합치지 않아요.

## Firebase 3강 로그인

지금 교안에 적힌 흐름도

```
브라우저 (웹 SDK firebase/auth)          Next 서버 (Admin SDK)              Firebase Auth
  ① signInWithEmailAndPassword ─────────────────────────────────────────▶
  ◀──────────────────────────────────────────────────────────────── ② ID 토큰
  ③ POST /api/session { idToken } ──▶ ④ createSessionCookie ─────────────▶
  ◀── ⑤ Set-Cookie: __session (httpOnly, 5일)
  ⑥ 다음 요청부터 쿠키가 따라가요 ──▶ verifySessionCookie(…, true) → uid

브라우저 ──웹 SDK(로그인 정보 실어 보냄)──▶ 보안 규칙 ──▶ Firestore orders  (내 주문 읽기)
브라우저 ──폼──▶ Server Action ──getUser()──▶ Admin SDK ──▶ Firestore orders  (주문 넣기, 규칙을 거치지 않아요)
```

Mermaid로 옮긴 흐름도

```mermaid
%%{init: {"theme":"base","fontFamily":"Pretendard, sans-serif","themeVariables":{"fontSize":"15px","primaryColor":"#f7f8fb","primaryTextColor":"#0f172a","primaryBorderColor":"#cbd0d8","lineColor":"#475569","edgeLabelBackground":"#ffffff","clusterBkg":"#ffffff","clusterBorder":"#cbd0d8","actorBkg":"#f7f8fb","actorBorder":"#cbd0d8","actorTextColor":"#0f172a","actorLineColor":"#cbd0d8","signalColor":"#475569","signalTextColor":"#0f172a","noteBkgColor":"#eaf0ff","noteBorderColor":"#1d4fd7","noteTextColor":"#0f172a"},"sequence":{"mirrorActors":false},"flowchart":{"curve":"linear","nodeSpacing":36,"rankSpacing":52,"padding":14}}}%%
sequenceDiagram
    participant B as 브라우저<br/>웹 SDK
    participant N as Next 서버<br/>Admin SDK
    participant F as Firebase Auth
    B->>F: 1. 이메일과 비밀번호로 로그인
    F-->>B: 2. ID 토큰
    B->>N: 3. POST /api/session (ID 토큰)
    N->>F: 4. createSessionCookie
    N-->>B: 5. __session 쿠키 (httpOnly, 5일)
    Note over B,N: 6. 다음 요청부터 쿠키가 따라가요
```

## Next.js 19강 카페 주문 앱

지금 교안에 적힌 흐름도

```
브라우저                                        Next 서버
/menu?q=카      ─ URL(15강) ─────────────────▶  menu/page.tsx: getMenus()로 읽고 q로 거르기
[−] 2잔 [+]     ─ Zustand cart(16강), 브라우저에만
/cart [주문하기] ─ placeOrder(FormData) ─────▶  cart/actions.ts: JSON.parse, zod, addOrder
                ◀─ { message, orderId } ────    data/orders.json에 한 줄 더하기
  sendOrder: orderId가 있으면 clear()
/orders         ─ useQuery 5초마다 GET ─────▶  /api/orders: getOrders()  (17강)
/admin/orders   ─ useMutation PATCH ────────▶  /api/orders/1: updateOrderStatus()  (18강)
```

Mermaid로 옮긴 흐름도

```mermaid
%%{init: {"theme":"base","fontFamily":"Pretendard, sans-serif","themeVariables":{"fontSize":"15px","primaryColor":"#f7f8fb","primaryTextColor":"#0f172a","primaryBorderColor":"#cbd0d8","lineColor":"#475569","edgeLabelBackground":"#ffffff","clusterBkg":"#ffffff","clusterBorder":"#cbd0d8","actorBkg":"#f7f8fb","actorBorder":"#cbd0d8","actorTextColor":"#0f172a","actorLineColor":"#cbd0d8","signalColor":"#475569","signalTextColor":"#0f172a","noteBkgColor":"#eaf0ff","noteBorderColor":"#1d4fd7","noteTextColor":"#0f172a"},"sequence":{"mirrorActors":false},"flowchart":{"curve":"linear","nodeSpacing":36,"rankSpacing":52,"padding":14}}}%%
flowchart LR
    subgraph B["브라우저"]
        M["/menu?q=카<br/>주소에 검색어"]
        Z["2잔 담기<br/>Zustand cart"]
        C["/cart<br/>주문하기"]
        O["/orders<br/>5초마다 새로 받기"]
        A["/admin/orders<br/>상태 바꾸기"]
    end
    subgraph S["Next 서버"]
        P["menu/page.tsx<br/>읽고 거르기"]
        T["cart/actions.ts<br/>검사하고 저장하기"]
        G["/api/orders"]
        U["/api/orders/1"]
    end
    D[("data/orders.json")]
    M --> P
    Z --> C
    C -->|placeOrder| T
    O -->|GET| G
    A -->|PATCH| U
    T --> D
    G --> D
    U --> D
    classDef hot fill:#eaf0ff,stroke:#1d4fd7,color:#0f172a;
    class C,T hot
```

## 머신러닝 4강 학습·테스트 데이터 나누기

지금 교안에 적힌 흐름도

```
X, y (학생 10명)
 └─ train_test_split(X, y, test_size=0.3, random_state=42)
     ├─ X_train, y_train  학습용 7명  ──▶ scaler.fit_transform(X_train) ──▶ sgd.fit(X_train_scaled, y_train)
     └─ X_test,  y_test   채점용 3명  ──▶ scaler.transform(X_test)      ──▶ sgd.predict(X_test_scaled)
                                                                              └─ r2_score(y_test, 예측)
```

Mermaid로 옮긴 흐름도

```mermaid
%%{init: {"theme":"base","fontFamily":"Pretendard, sans-serif","themeVariables":{"fontSize":"15px","primaryColor":"#f7f8fb","primaryTextColor":"#0f172a","primaryBorderColor":"#cbd0d8","lineColor":"#475569","edgeLabelBackground":"#ffffff","clusterBkg":"#ffffff","clusterBorder":"#cbd0d8","actorBkg":"#f7f8fb","actorBorder":"#cbd0d8","actorTextColor":"#0f172a","actorLineColor":"#cbd0d8","signalColor":"#475569","signalTextColor":"#0f172a","noteBkgColor":"#eaf0ff","noteBorderColor":"#1d4fd7","noteTextColor":"#0f172a"},"sequence":{"mirrorActors":false},"flowchart":{"curve":"linear","nodeSpacing":36,"rankSpacing":52,"padding":14}}}%%
flowchart LR
    X["X, y<br/>학생 10명"] --> TR["학습용 7명"]
    X --> TE["채점용 3명"]
    TR --> F["fit_transform<br/>자를 만들고 맞추기"] --> L["sgd.fit<br/>학습"]
    TE --> G["transform<br/>같은 자로 맞추기"] --> P["sgd.predict<br/>예측"] --> R["r2_score<br/>채점"]
    F -.->|평균과 표준편차| G
    L -.->|학습한 모델| P
    classDef hot fill:#eaf0ff,stroke:#1d4fd7,color:#0f172a;
    class F,G hot
```

## Next.js 1강 왜 Next.js인가

지금 교안에 적힌 흐름도

```
브라우저에서 그리기 (CSR, Vite 앱)
  서버 ── 빈 HTML + JS ──▶ 브라우저: JS 받기 → 데이터 받기 → 그리기 (다 끝나야 보여요)

서버에서 그리기 (SSR, Next.js 앱)
  서버(React 실행) ── 내용이 찬 HTML ──▶ 브라우저: 바로 보여요 → JS 받기 → 버튼이 살아나요
                                                         (하이드레이션)
```

Mermaid로 옮긴 흐름도

```mermaid
%%{init: {"theme":"base","fontFamily":"Pretendard, sans-serif","themeVariables":{"fontSize":"15px","primaryColor":"#f7f8fb","primaryTextColor":"#0f172a","primaryBorderColor":"#cbd0d8","lineColor":"#475569","edgeLabelBackground":"#ffffff","clusterBkg":"#ffffff","clusterBorder":"#cbd0d8","actorBkg":"#f7f8fb","actorBorder":"#cbd0d8","actorTextColor":"#0f172a","actorLineColor":"#cbd0d8","signalColor":"#475569","signalTextColor":"#0f172a","noteBkgColor":"#eaf0ff","noteBorderColor":"#1d4fd7","noteTextColor":"#0f172a"},"sequence":{"mirrorActors":false},"flowchart":{"curve":"linear","nodeSpacing":36,"rankSpacing":52,"padding":14}}}%%
flowchart TB
    subgraph CSR["브라우저에서 그리기 (CSR, Vite 앱)"]
        direction LR
        a1["빈 HTML + JS"] --> a2["JS 받기"] --> a3["데이터 받기"] --> a4["그리기<br/>이제야 보여요"]
    end
    subgraph SSR["서버에서 그리기 (SSR, Next.js 앱)"]
        direction LR
        b1["서버에서 React 실행"] --> b2["내용이 찬 HTML<br/>바로 보여요"] --> b3["JS 받기"] --> b4["버튼이 살아나요<br/>하이드레이션"]
    end
    CSR ~~~ SSR
    classDef hot fill:#eaf0ff,stroke:#1d4fd7,color:#0f172a;
    class a4,b2 hot
```
