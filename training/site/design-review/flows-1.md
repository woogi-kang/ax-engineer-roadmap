# 흐름도 모아 보기 1

### 1. 08-git-merge-ways

```mermaid
%%{init: {"theme":"base","fontFamily":"Pretendard, sans-serif","fontSize":15,"themeVariables":{"fontSize":"15px","primaryColor":"#f4f6f9","primaryTextColor":"#16181d","primaryBorderColor":"#b6bfcc","lineColor":"#5b6472","edgeLabelBackground":"#ffffff","mainBkg":"#f4f6f9","nodeBorder":"#b6bfcc","clusterBkg":"#ffffff","clusterBorder":"#d5dae2","actorBkg":"#f4f6f9","actorBorder":"#b6bfcc","actorTextColor":"#16181d","actorLineColor":"#b6bfcc","signalColor":"#5b6472","signalTextColor":"#16181d","noteBkgColor":"#eaf0fe","noteBorderColor":"#b9cbf8","noteTextColor":"#16181d"},"sequence":{"mirrorActors":false},"flowchart":{"curve":"linear","nodeSpacing":32,"rankSpacing":48,"padding":14,"wrappingWidth":280}}}%%
flowchart LR
    A(["A"]) --- B(["B"])
    B --- D(["D"]) --- E(["E"]) -.- F["feature/<br/>login-button"]
    B --- C(["C"]) -.- M["main"]
    classDef hot fill:#eaf0fe,stroke:#1d4fd7,color:#16181d
    classDef off fill:#ffffff,stroke:#b6bfcc,stroke-dasharray:4 4,color:#5b6472
```

### 2. 104-next-server-actions

```mermaid
%%{init: {"theme":"base","fontFamily":"Pretendard, sans-serif","fontSize":15,"themeVariables":{"fontSize":"15px","primaryColor":"#f4f6f9","primaryTextColor":"#16181d","primaryBorderColor":"#b6bfcc","lineColor":"#5b6472","edgeLabelBackground":"#ffffff","mainBkg":"#f4f6f9","nodeBorder":"#b6bfcc","clusterBkg":"#ffffff","clusterBorder":"#d5dae2","actorBkg":"#f4f6f9","actorBorder":"#b6bfcc","actorTextColor":"#16181d","actorLineColor":"#b6bfcc","signalColor":"#5b6472","signalTextColor":"#16181d","noteBkgColor":"#eaf0fe","noteBorderColor":"#b9cbf8","noteTextColor":"#16181d"},"sequence":{"mirrorActors":false},"flowchart":{"curve":"linear","nodeSpacing":32,"rankSpacing":48,"padding":14,"wrappingWidth":280}}}%%
flowchart LR
    B["브라우저 /admin<br/>form action={createMenu}<br/>name, price"] -->|"POST"| S["Next 서버<br/>createMenu(formData)<br/>#quot;use server#quot;"]:::hot
    S -->|"쓰기"| D[("data/menus.json<br/>5번 메뉴까지")]
    S -->|"addMenu, updateTag<br/>뒤에 새 화면"| B
    S -->|"공지는 그대로"| P["파이썬 서버 :8000<br/>/api/notice.json"]
    classDef hot fill:#eaf0fe,stroke:#1d4fd7,color:#16181d
    classDef off fill:#ffffff,stroke:#b6bfcc,stroke-dasharray:4 4,color:#5b6472
```

### 3. 105-next-action-state

```mermaid
%%{init: {"theme":"base","fontFamily":"Pretendard, sans-serif","fontSize":15,"themeVariables":{"fontSize":"15px","primaryColor":"#f4f6f9","primaryTextColor":"#16181d","primaryBorderColor":"#b6bfcc","lineColor":"#5b6472","edgeLabelBackground":"#ffffff","mainBkg":"#f4f6f9","nodeBorder":"#b6bfcc","clusterBkg":"#ffffff","clusterBorder":"#d5dae2","actorBkg":"#f4f6f9","actorBorder":"#b6bfcc","actorTextColor":"#16181d","actorLineColor":"#b6bfcc","signalColor":"#5b6472","signalTextColor":"#16181d","noteBkgColor":"#eaf0fe","noteBorderColor":"#b9cbf8","noteTextColor":"#16181d"},"sequence":{"mirrorActors":false},"flowchart":{"curve":"linear","nodeSpacing":32,"rankSpacing":48,"padding":14,"wrappingWidth":280}}}%%
sequenceDiagram
    participant B as 브라우저<br/>MenuForm ('use client')
    participant S as Next 서버<br/>actions.ts ("use server")
    B->>S: 메뉴 추가를 누르면 formAction이 POST
    Note over S: createMenu(prevState, formData)<br/>MenuSchema.safeParse(values)
    alt 실패
        S-->>B: { message, errors, values }
    else 성공
        Note over S: addMenu, updateTag
        S-->>B: { message }
    end
    Note over B: return한 값이 다음 state
```

### 4. 106-next-optimistic

```mermaid
%%{init: {"theme":"base","fontFamily":"Pretendard, sans-serif","fontSize":15,"themeVariables":{"fontSize":"15px","primaryColor":"#f4f6f9","primaryTextColor":"#16181d","primaryBorderColor":"#b6bfcc","lineColor":"#5b6472","edgeLabelBackground":"#ffffff","mainBkg":"#f4f6f9","nodeBorder":"#b6bfcc","clusterBkg":"#ffffff","clusterBorder":"#d5dae2","actorBkg":"#f4f6f9","actorBorder":"#b6bfcc","actorTextColor":"#16181d","actorLineColor":"#b6bfcc","signalColor":"#5b6472","signalTextColor":"#16181d","noteBkgColor":"#eaf0fe","noteBorderColor":"#b9cbf8","noteTextColor":"#16181d"},"sequence":{"mirrorActors":false},"flowchart":{"curve":"linear","nodeSpacing":32,"rankSpacing":48,"padding":14,"wrappingWidth":280}}}%%
flowchart LR
    A["누른 순간 (0초)<br/>버튼: 판매 중<br/>useOptimistic"]:::hot --> B["기다리는 동안<br/>버튼: 판매 중<br/>저장하는 중 (isPending)"]
    B -->|"2초 뒤 성공"| C["새 목록이 와서<br/>판매 중 그대로"]
    B -->|"2초 뒤 실패"| D["원래 값 품절로 되돌아가요<br/>서버에 저장하지 못해서<br/>되돌렸어요"]
    classDef hot fill:#eaf0fe,stroke:#1d4fd7,color:#16181d
    classDef off fill:#ffffff,stroke:#b6bfcc,stroke-dasharray:4 4,color:#5b6472
```

### 5. 112-next-cafe-order

```mermaid
%%{init: {"theme":"base","fontFamily":"Pretendard, sans-serif","fontSize":15,"themeVariables":{"fontSize":"15px","primaryColor":"#f4f6f9","primaryTextColor":"#16181d","primaryBorderColor":"#b6bfcc","lineColor":"#5b6472","edgeLabelBackground":"#ffffff","mainBkg":"#f4f6f9","nodeBorder":"#b6bfcc","clusterBkg":"#ffffff","clusterBorder":"#d5dae2","actorBkg":"#f4f6f9","actorBorder":"#b6bfcc","actorTextColor":"#16181d","actorLineColor":"#b6bfcc","signalColor":"#5b6472","signalTextColor":"#16181d","noteBkgColor":"#eaf0fe","noteBorderColor":"#b9cbf8","noteTextColor":"#16181d"},"sequence":{"mirrorActors":false},"flowchart":{"curve":"linear","nodeSpacing":32,"rankSpacing":48,"padding":14,"wrappingWidth":280}}}%%
flowchart LR
    subgraph B["브라우저"]
        M["/menu?q=카<br/>주소에 검색어 (15강)"]
        Z["2잔 담기<br/>Zustand cart (16강)"]
        C["/cart 주문하기<br/>sendOrder"]
        O["/orders<br/>useQuery 5초마다"]
        A["/admin/orders<br/>useMutation"]
    end
    subgraph S["Next 서버"]
        P["menu/page.tsx<br/>getMenus()로 읽고<br/>q로 거르기"]
        T["cart/actions.ts<br/>JSON.parse, zod, addOrder"]
        G["/api/orders<br/>getOrders() (17강)"]
        U["/api/orders/1<br/>updateOrderStatus() (18강)"]
    end
    D[("data/<br/>orders.json")]
    M --> P
    Z --> C
    C -->|"placeOrder(FormData)"| T
    T -->|"message, orderId를<br/>받으면 clear()"| C
    O -->|"GET"| G
    A -->|"PATCH"| U
    T -->|"한 줄 더하기"| D
    G --> D
    U --> D
    class C,T hot
    classDef hot fill:#eaf0fe,stroke:#1d4fd7,color:#16181d
    classDef off fill:#ffffff,stroke:#b6bfcc,stroke-dasharray:4 4,color:#5b6472
```

### 6. 113-supabase-intro

```mermaid
%%{init: {"theme":"base","fontFamily":"Pretendard, sans-serif","fontSize":15,"themeVariables":{"fontSize":"15px","primaryColor":"#f4f6f9","primaryTextColor":"#16181d","primaryBorderColor":"#b6bfcc","lineColor":"#5b6472","edgeLabelBackground":"#ffffff","mainBkg":"#f4f6f9","nodeBorder":"#b6bfcc","clusterBkg":"#ffffff","clusterBorder":"#d5dae2","actorBkg":"#f4f6f9","actorBorder":"#b6bfcc","actorTextColor":"#16181d","actorLineColor":"#b6bfcc","signalColor":"#5b6472","signalTextColor":"#16181d","noteBkgColor":"#eaf0fe","noteBorderColor":"#b9cbf8","noteTextColor":"#16181d"},"sequence":{"mirrorActors":false},"flowchart":{"curve":"linear","nodeSpacing":32,"rankSpacing":48,"padding":14,"wrappingWidth":280}}}%%
flowchart LR
    B["브라우저"] --> N["Next 서버<br/>next-cafe"]
    subgraph S["Supabase 프로젝트"]
        P[("Postgres<br/>pg, DATABASE_URL · 2강")]
        A["Auth<br/>supabase-js · 3강"]
        T["Storage<br/>supabase-js · 4강"]
        D["Data API<br/>표마다 주소"]:::off
    end
    N --> P
    N --> A
    N --> T
    N -.->|"닫아 두고 안 써요"| D
    classDef hot fill:#eaf0fe,stroke:#1d4fd7,color:#16181d
    classDef off fill:#ffffff,stroke:#b6bfcc,stroke-dasharray:4 4,color:#5b6472
```

### 7. 114-supabase-database

```mermaid
%%{init: {"theme":"base","fontFamily":"Pretendard, sans-serif","fontSize":15,"themeVariables":{"fontSize":"15px","primaryColor":"#f4f6f9","primaryTextColor":"#16181d","primaryBorderColor":"#b6bfcc","lineColor":"#5b6472","edgeLabelBackground":"#ffffff","mainBkg":"#f4f6f9","nodeBorder":"#b6bfcc","clusterBkg":"#ffffff","clusterBorder":"#d5dae2","actorBkg":"#f4f6f9","actorBorder":"#b6bfcc","actorTextColor":"#16181d","actorLineColor":"#b6bfcc","signalColor":"#5b6472","signalTextColor":"#16181d","noteBkgColor":"#eaf0fe","noteBorderColor":"#b9cbf8","noteTextColor":"#16181d"},"sequence":{"mirrorActors":false},"flowchart":{"curve":"linear","nodeSpacing":32,"rankSpacing":48,"padding":14,"wrappingWidth":280}}}%%
flowchart LR
    B["브라우저"] -->|"GET /menu"| N
    subgraph N["Next 서버"]
        direction TB
        P["app/menu/page.tsx<br/>getMenus() 그대로"] --> M["data/menus.ts<br/>함수 속만 SQL로"]:::hot --> L["lib/db.ts<br/>Pool 하나, server-only"]
    end
    N -->|"DATABASE_URL"| D[("Supabase Postgres<br/>menus 표, RLS 켜짐,<br/>정책 없음")]
    B -.->|"publishable 키"| A["Data API<br/>이 과정은 쓰지 않아요"]:::off
    A -.->|"표를 못 읽어요"| D
    classDef hot fill:#eaf0fe,stroke:#1d4fd7,color:#16181d
    classDef off fill:#ffffff,stroke:#b6bfcc,stroke-dasharray:4 4,color:#5b6472
```

### 8. 115-supabase-auth

```mermaid
%%{init: {"theme":"base","fontFamily":"Pretendard, sans-serif","fontSize":15,"themeVariables":{"fontSize":"15px","primaryColor":"#f4f6f9","primaryTextColor":"#16181d","primaryBorderColor":"#b6bfcc","lineColor":"#5b6472","edgeLabelBackground":"#ffffff","mainBkg":"#f4f6f9","nodeBorder":"#b6bfcc","clusterBkg":"#ffffff","clusterBorder":"#d5dae2","actorBkg":"#f4f6f9","actorBorder":"#b6bfcc","actorTextColor":"#16181d","actorLineColor":"#b6bfcc","signalColor":"#5b6472","signalTextColor":"#16181d","noteBkgColor":"#eaf0fe","noteBorderColor":"#b9cbf8","noteTextColor":"#16181d"},"sequence":{"mirrorActors":false},"flowchart":{"curve":"linear","nodeSpacing":32,"rankSpacing":48,"padding":14,"wrappingWidth":280}}}%%
sequenceDiagram
    participant B as 브라우저
    participant N as Next 서버
    participant A as Supabase Auth
    participant D as orders 표
    B->>N: 이메일과 비밀번호 (Server Action)
    N->>A: 로그인
    A-->>N: 토큰
    N-->>B: 쿠키 (토큰)
    Note over B,N: 다음 요청마다 쿠키가 따라가요
    B->>N: 쿠키와 함께 page 요청
    N->>A: proxy.ts: getClaims, 토큰 새로 고침
    N->>D: page, Server Action: data/orders.ts와 pg로 읽고 쓰기
```

### 9. 117-firebase-intro

```mermaid
%%{init: {"theme":"base","fontFamily":"Pretendard, sans-serif","fontSize":15,"themeVariables":{"fontSize":"15px","primaryColor":"#f4f6f9","primaryTextColor":"#16181d","primaryBorderColor":"#b6bfcc","lineColor":"#5b6472","edgeLabelBackground":"#ffffff","mainBkg":"#f4f6f9","nodeBorder":"#b6bfcc","clusterBkg":"#ffffff","clusterBorder":"#d5dae2","actorBkg":"#f4f6f9","actorBorder":"#b6bfcc","actorTextColor":"#16181d","actorLineColor":"#b6bfcc","signalColor":"#5b6472","signalTextColor":"#16181d","noteBkgColor":"#eaf0fe","noteBorderColor":"#b9cbf8","noteTextColor":"#16181d"},"sequence":{"mirrorActors":false},"flowchart":{"curve":"linear","nodeSpacing":32,"rankSpacing":48,"padding":14,"wrappingWidth":280}}}%%
flowchart LR
    B["브라우저<br/>next-cafe 화면<br/>웹 SDK firebase"]
    N["Next 서버<br/>Admin SDK<br/>firebase-admin"]
    subgraph P["Firebase 프로젝트"]
        A["Authentication<br/>가입과 로그인 · 3강"]
        R["보안 규칙<br/>firestore.rules"]:::hot --> F[("Firestore<br/>컬렉션과 문서<br/>1강~4강")]
        O["이름만 봐요<br/>Storage, Hosting,<br/>App Hosting, Functions"]:::off
    end
    B --> A
    B -->|"addDoc, getDocs …"| R
    B ~~~ O
    N -->|"규칙을 건너뛰어요 · 2강"| F
    classDef hot fill:#eaf0fe,stroke:#1d4fd7,color:#16181d
    classDef off fill:#ffffff,stroke:#b6bfcc,stroke-dasharray:4 4,color:#5b6472
```

### 10. 118-firebase-firestore

```mermaid
%%{init: {"theme":"base","fontFamily":"Pretendard, sans-serif","fontSize":15,"themeVariables":{"fontSize":"15px","primaryColor":"#f4f6f9","primaryTextColor":"#16181d","primaryBorderColor":"#b6bfcc","lineColor":"#5b6472","edgeLabelBackground":"#ffffff","mainBkg":"#f4f6f9","nodeBorder":"#b6bfcc","clusterBkg":"#ffffff","clusterBorder":"#d5dae2","actorBkg":"#f4f6f9","actorBorder":"#b6bfcc","actorTextColor":"#16181d","actorLineColor":"#b6bfcc","signalColor":"#5b6472","signalTextColor":"#16181d","noteBkgColor":"#eaf0fe","noteBorderColor":"#b9cbf8","noteTextColor":"#16181d"},"sequence":{"mirrorActors":false},"flowchart":{"curve":"linear","nodeSpacing":32,"rankSpacing":48,"padding":14,"wrappingWidth":280}}}%%
flowchart LR
    B["브라우저"] -->|"웹 SDK (firebase)"| R["보안 규칙<br/>menus: 읽기만 허락,<br/>쓰기는 false"]:::hot --> F[("Firestore")]
    B -->|"/admin 폼"| S["Next 서버 (Server Action)<br/>data/menus.ts"] --> A["lib/firebase/admin.ts<br/>Admin SDK,<br/>서비스 계정 키"]
    A -->|"규칙을 거치지 않아요"| F
    classDef hot fill:#eaf0fe,stroke:#1d4fd7,color:#16181d
    classDef off fill:#ffffff,stroke:#b6bfcc,stroke-dasharray:4 4,color:#5b6472
```

### 11. 119-firebase-auth

```mermaid
%%{init: {"theme":"base","fontFamily":"Pretendard, sans-serif","fontSize":15,"themeVariables":{"fontSize":"15px","primaryColor":"#f4f6f9","primaryTextColor":"#16181d","primaryBorderColor":"#b6bfcc","lineColor":"#5b6472","edgeLabelBackground":"#ffffff","mainBkg":"#f4f6f9","nodeBorder":"#b6bfcc","clusterBkg":"#ffffff","clusterBorder":"#d5dae2","actorBkg":"#f4f6f9","actorBorder":"#b6bfcc","actorTextColor":"#16181d","actorLineColor":"#b6bfcc","signalColor":"#5b6472","signalTextColor":"#16181d","noteBkgColor":"#eaf0fe","noteBorderColor":"#b9cbf8","noteTextColor":"#16181d"},"sequence":{"mirrorActors":false},"flowchart":{"curve":"linear","nodeSpacing":32,"rankSpacing":48,"padding":14,"wrappingWidth":280}}}%%
sequenceDiagram
    participant B as 브라우저<br/>웹 SDK firebase/auth
    participant N as Next 서버<br/>Admin SDK
    participant F as Firebase Auth
    B->>F: ① signInWithEmailAndPassword
    F-->>B: ② ID 토큰
    B->>N: ③ POST /api/session { idToken }
    N->>F: ④ createSessionCookie
    N-->>B: ⑤ Set-Cookie: __session (httpOnly, 5일)
    Note over B,N: ⑥ 다음 요청부터 쿠키가 따라가요<br/>verifySessionCookie(…, true)로 uid 확인
```

### 12. 119-firebase-auth

```mermaid
%%{init: {"theme":"base","fontFamily":"Pretendard, sans-serif","fontSize":15,"themeVariables":{"fontSize":"15px","primaryColor":"#f4f6f9","primaryTextColor":"#16181d","primaryBorderColor":"#b6bfcc","lineColor":"#5b6472","edgeLabelBackground":"#ffffff","mainBkg":"#f4f6f9","nodeBorder":"#b6bfcc","clusterBkg":"#ffffff","clusterBorder":"#d5dae2","actorBkg":"#f4f6f9","actorBorder":"#b6bfcc","actorTextColor":"#16181d","actorLineColor":"#b6bfcc","signalColor":"#5b6472","signalTextColor":"#16181d","noteBkgColor":"#eaf0fe","noteBorderColor":"#b9cbf8","noteTextColor":"#16181d"},"sequence":{"mirrorActors":false},"flowchart":{"curve":"linear","nodeSpacing":32,"rankSpacing":48,"padding":14,"wrappingWidth":280}}}%%
flowchart LR
    B["브라우저"] -->|"웹 SDK<br/>로그인 정보 실어 보냄"| R["보안 규칙"]:::hot
    R -->|"내 주문 읽기"| O[("Firestore<br/>orders")]
    B -->|"폼"| S["Server Action<br/>getUser()"] --> A["Admin SDK"]
    A -->|"주문 넣기<br/>규칙을 거치지 않아요"| O
    classDef hot fill:#eaf0fe,stroke:#1d4fd7,color:#16181d
    classDef off fill:#ffffff,stroke:#b6bfcc,stroke-dasharray:4 4,color:#5b6472
```

### 13. 120-firebase-realtime

```mermaid
%%{init: {"theme":"base","fontFamily":"Pretendard, sans-serif","fontSize":15,"themeVariables":{"fontSize":"15px","primaryColor":"#f4f6f9","primaryTextColor":"#16181d","primaryBorderColor":"#b6bfcc","lineColor":"#5b6472","edgeLabelBackground":"#ffffff","mainBkg":"#f4f6f9","nodeBorder":"#b6bfcc","clusterBkg":"#ffffff","clusterBorder":"#d5dae2","actorBkg":"#f4f6f9","actorBorder":"#b6bfcc","actorTextColor":"#16181d","actorLineColor":"#b6bfcc","signalColor":"#5b6472","signalTextColor":"#16181d","noteBkgColor":"#eaf0fe","noteBorderColor":"#b9cbf8","noteTextColor":"#16181d"},"sequence":{"mirrorActors":false},"flowchart":{"curve":"linear","nodeSpacing":32,"rankSpacing":48,"padding":14,"wrappingWidth":280}}}%%
flowchart LR
    A["관리자 화면"] -->|"완료로 바꾸기, PATCH"| N["Next 서버"]
    N -->|"문서 고치기<br/>(Admin SDK)"| O[("Firestore<br/>orders 컬렉션")]:::hot
    O -.->|"onSnapshot<br/>(모든 주문)"| A
    O -.->|"onSnapshot<br/>(내 주문)"| G["손님 화면"]
    classDef hot fill:#eaf0fe,stroke:#1d4fd7,color:#16181d
    classDef off fill:#ffffff,stroke:#b6bfcc,stroke-dasharray:4 4,color:#5b6472
```
