# 흐름도 모아 보기 2

### 14. 122-pr-review

```mermaid
%%{init: {"theme":"base","fontFamily":"Pretendard, sans-serif","fontSize":15,"themeVariables":{"fontSize":"15px","primaryColor":"#f4f6f9","primaryTextColor":"#16181d","primaryBorderColor":"#b6bfcc","lineColor":"#5b6472","edgeLabelBackground":"#ffffff","mainBkg":"#f4f6f9","nodeBorder":"#b6bfcc","clusterBkg":"#ffffff","clusterBorder":"#d5dae2","actorBkg":"#f4f6f9","actorBorder":"#b6bfcc","actorTextColor":"#16181d","actorLineColor":"#b6bfcc","signalColor":"#5b6472","signalTextColor":"#16181d","noteBkgColor":"#eaf0fe","noteBorderColor":"#b9cbf8","noteTextColor":"#16181d"},"sequence":{"mirrorActors":false},"flowchart":{"curve":"linear","nodeSpacing":32,"rankSpacing":48,"padding":14,"wrappingWidth":280}}}%%
flowchart LR
    O["PR 열기<br/>(kim)"] --> R["리뷰어 지정"] --> V["리뷰 남기기<br/>(lee)"]:::hot
    V -->|"Request changes"| F["같은 이름표에<br/>고쳐서 push (kim)"]
    F -->|"다시 요청"| V
    V -->|"승인 (Approve)"| M["합치기 (kim)<br/>gh pr merge"]
    classDef hot fill:#eaf0fe,stroke:#1d4fd7,color:#16181d
    classDef off fill:#ffffff,stroke:#b6bfcc,stroke-dasharray:4 4,color:#5b6472
```

### 15. 130-http-rest

```mermaid
%%{init: {"theme":"base","fontFamily":"Pretendard, sans-serif","fontSize":15,"themeVariables":{"fontSize":"15px","primaryColor":"#f4f6f9","primaryTextColor":"#16181d","primaryBorderColor":"#b6bfcc","lineColor":"#5b6472","edgeLabelBackground":"#ffffff","mainBkg":"#f4f6f9","nodeBorder":"#b6bfcc","clusterBkg":"#ffffff","clusterBorder":"#d5dae2","actorBkg":"#f4f6f9","actorBorder":"#b6bfcc","actorTextColor":"#16181d","actorLineColor":"#b6bfcc","signalColor":"#5b6472","signalTextColor":"#16181d","noteBkgColor":"#eaf0fe","noteBorderColor":"#b9cbf8","noteTextColor":"#16181d"},"sequence":{"mirrorActors":false},"flowchart":{"curve":"linear","nodeSpacing":32,"rankSpacing":48,"padding":14,"wrappingWidth":280}}}%%
sequenceDiagram
    participant C as 손님<br/>curl, 브라우저, fetch
    participant S as 서버<br/>nginx, http.server, Next, FastAPI
    C->>S: 요청: POST /orders + 헤더 + 본문
    S-->>C: 응답: 201 Created + 헤더 + 본문
```

### 16. 131-fastapi-first

```mermaid
%%{init: {"theme":"base","fontFamily":"Pretendard, sans-serif","fontSize":15,"themeVariables":{"fontSize":"15px","primaryColor":"#f4f6f9","primaryTextColor":"#16181d","primaryBorderColor":"#b6bfcc","lineColor":"#5b6472","edgeLabelBackground":"#ffffff","mainBkg":"#f4f6f9","nodeBorder":"#b6bfcc","clusterBkg":"#ffffff","clusterBorder":"#d5dae2","actorBkg":"#f4f6f9","actorBorder":"#b6bfcc","actorTextColor":"#16181d","actorLineColor":"#b6bfcc","signalColor":"#5b6472","signalTextColor":"#16181d","noteBkgColor":"#eaf0fe","noteBorderColor":"#b9cbf8","noteTextColor":"#16181d"},"sequence":{"mirrorActors":false},"flowchart":{"curve":"linear","nodeSpacing":32,"rankSpacing":48,"padding":14,"wrappingWidth":280}}}%%
sequenceDiagram
    participant C as 손님<br/>curl, 브라우저<br/>(9강부터 React와 Next.js)
    participant U as uvicorn<br/>8000번에서 받기
    participant A as FastAPI app<br/>경로와 메서드로 함수 고르기
    participant F as read_menus()
    C->>U: GET /menus
    U->>A: 요청 넘기기
    A->>F: 함수 부르기
    F-->>A: return menus (리스트)
    A-->>C: 200 + JSON 배열
```

### 17. 132-fastapi-params

```mermaid
%%{init: {"theme":"base","fontFamily":"Pretendard, sans-serif","fontSize":15,"themeVariables":{"fontSize":"15px","primaryColor":"#f4f6f9","primaryTextColor":"#16181d","primaryBorderColor":"#b6bfcc","lineColor":"#5b6472","edgeLabelBackground":"#ffffff","mainBkg":"#f4f6f9","nodeBorder":"#b6bfcc","clusterBkg":"#ffffff","clusterBorder":"#d5dae2","actorBkg":"#f4f6f9","actorBorder":"#b6bfcc","actorTextColor":"#16181d","actorLineColor":"#b6bfcc","signalColor":"#5b6472","signalTextColor":"#16181d","noteBkgColor":"#eaf0fe","noteBorderColor":"#b9cbf8","noteTextColor":"#16181d"},"sequence":{"mirrorActors":false},"flowchart":{"curve":"linear","nodeSpacing":32,"rankSpacing":48,"padding":14,"wrappingWidth":280}}}%%
flowchart LR
    A["localhost:8000<br/>/menus/3"] -->|"경로 칸의 3"| B["def read_menu(<br/>menu_id: int)"] --> C["menu_id = 3"]:::hot
    D["localhost:8000<br/>/menus?maxPrice=5000"] -->|"쿼리 칸의 5000"| E["def read_menus(<br/>maxPrice: ...)"] --> F["maxPrice = 5000"]:::hot
    classDef hot fill:#eaf0fe,stroke:#1d4fd7,color:#16181d
    classDef off fill:#ffffff,stroke:#b6bfcc,stroke-dasharray:4 4,color:#5b6472
```

### 18. 133-fastapi-body

```mermaid
%%{init: {"theme":"base","fontFamily":"Pretendard, sans-serif","fontSize":15,"themeVariables":{"fontSize":"15px","primaryColor":"#f4f6f9","primaryTextColor":"#16181d","primaryBorderColor":"#b6bfcc","lineColor":"#5b6472","edgeLabelBackground":"#ffffff","mainBkg":"#f4f6f9","nodeBorder":"#b6bfcc","clusterBkg":"#ffffff","clusterBorder":"#d5dae2","actorBkg":"#f4f6f9","actorBorder":"#b6bfcc","actorTextColor":"#16181d","actorLineColor":"#b6bfcc","signalColor":"#5b6472","signalTextColor":"#16181d","noteBkgColor":"#eaf0fe","noteBorderColor":"#b9cbf8","noteTextColor":"#16181d"},"sequence":{"mirrorActors":false},"flowchart":{"curve":"linear","nodeSpacing":32,"rankSpacing":48,"padding":14,"wrappingWidth":280}}}%%
flowchart LR
    Q["요청 본문<br/>JSON"] --> O["OrderIn이 칸, 타입,<br/>범위를 검사해요<br/>#quot;2#quot;는 2로 바꿔요"]:::hot
    O -->|"통과"| C["create_order(order)<br/>new = {id: 1, ...}"] --> A["orders<br/>.append(new)"] --> R["응답 JSON"]
    O -->|"막히면 함수 없이 바로"| E["422"]
    classDef hot fill:#eaf0fe,stroke:#1d4fd7,color:#16181d
    classDef off fill:#ffffff,stroke:#b6bfcc,stroke-dasharray:4 4,color:#5b6472
```

### 19. 135-fastapi-crud

```mermaid
%%{init: {"theme":"base","fontFamily":"Pretendard, sans-serif","fontSize":15,"themeVariables":{"fontSize":"15px","primaryColor":"#f4f6f9","primaryTextColor":"#16181d","primaryBorderColor":"#b6bfcc","lineColor":"#5b6472","edgeLabelBackground":"#ffffff","mainBkg":"#f4f6f9","nodeBorder":"#b6bfcc","clusterBkg":"#ffffff","clusterBorder":"#d5dae2","actorBkg":"#f4f6f9","actorBorder":"#b6bfcc","actorTextColor":"#16181d","actorLineColor":"#b6bfcc","signalColor":"#5b6472","signalTextColor":"#16181d","noteBkgColor":"#eaf0fe","noteBorderColor":"#b9cbf8","noteTextColor":"#16181d"},"sequence":{"mirrorActors":false},"flowchart":{"curve":"linear","nodeSpacing":32,"rankSpacing":48,"padding":14,"wrappingWidth":280}}}%%
flowchart LR
    subgraph C["관리 화면 (손님)"]
        A1["더하기"]
        A2["바꾸기"]
        A3["내리기"]
    end
    subgraph S["서버 (main.py)"]
        B1["create_menu<br/>menus.append(new)"]
        B2["replace_menu<br/>menu.update(...)"]
        B3["delete_menu<br/>menus.remove(menu)"]
    end
    A1 -->|"POST /menus"| B1 --> R1["201"]
    A2 -->|"PUT /menus/2"| B2 --> R2["200"]
    A3 -->|"DELETE /menus/4"| B3 --> R3["204"]
    classDef hot fill:#eaf0fe,stroke:#1d4fd7,color:#16181d
    classDef off fill:#ffffff,stroke:#b6bfcc,stroke-dasharray:4 4,color:#5b6472
```

### 20. 136-fastapi-postgres

```mermaid
%%{init: {"theme":"base","fontFamily":"Pretendard, sans-serif","fontSize":15,"themeVariables":{"fontSize":"15px","primaryColor":"#f4f6f9","primaryTextColor":"#16181d","primaryBorderColor":"#b6bfcc","lineColor":"#5b6472","edgeLabelBackground":"#ffffff","mainBkg":"#f4f6f9","nodeBorder":"#b6bfcc","clusterBkg":"#ffffff","clusterBorder":"#d5dae2","actorBkg":"#f4f6f9","actorBorder":"#b6bfcc","actorTextColor":"#16181d","actorLineColor":"#b6bfcc","signalColor":"#5b6472","signalTextColor":"#16181d","noteBkgColor":"#eaf0fe","noteBorderColor":"#b9cbf8","noteTextColor":"#16181d"},"sequence":{"mirrorActors":false},"flowchart":{"curve":"linear","nodeSpacing":32,"rankSpacing":48,"padding":14,"wrappingWidth":280}}}%%
sequenceDiagram
    participant C as curl
    participant F as FastAPI<br/>main.py
    participant P as psycopg
    participant D as PostgreSQL<br/>my-pg, shop_demo
    C->>F: HTTP
    F->>P: conn.execute
    P->>D: SQL
    D-->>P: 표의 줄
    P-->>F: 딕셔너리
    F-->>C: JSON
```

### 21. 137-fastapi-frontend

```mermaid
%%{init: {"theme":"base","fontFamily":"Pretendard, sans-serif","fontSize":15,"themeVariables":{"fontSize":"15px","primaryColor":"#f4f6f9","primaryTextColor":"#16181d","primaryBorderColor":"#b6bfcc","lineColor":"#5b6472","edgeLabelBackground":"#ffffff","mainBkg":"#f4f6f9","nodeBorder":"#b6bfcc","clusterBkg":"#ffffff","clusterBorder":"#d5dae2","actorBkg":"#f4f6f9","actorBorder":"#b6bfcc","actorTextColor":"#16181d","actorLineColor":"#b6bfcc","signalColor":"#5b6472","signalTextColor":"#16181d","noteBkgColor":"#eaf0fe","noteBorderColor":"#b9cbf8","noteTextColor":"#16181d"},"sequence":{"mirrorActors":false},"flowchart":{"curve":"linear","nodeSpacing":32,"rankSpacing":48,"padding":14,"wrappingWidth":280}}}%%
sequenceDiagram
    participant B as 브라우저<br/>화면은 localhost:5173
    participant F as FastAPI<br/>localhost:8000
    B->>F: GET /menus, Origin: http://localhost:5173
    F-->>B: 200 + 메뉴 + (허락 표시?)
```

### 22. 137-fastapi-frontend

```mermaid
%%{init: {"theme":"base","fontFamily":"Pretendard, sans-serif","fontSize":15,"themeVariables":{"fontSize":"15px","primaryColor":"#f4f6f9","primaryTextColor":"#16181d","primaryBorderColor":"#b6bfcc","lineColor":"#5b6472","edgeLabelBackground":"#ffffff","mainBkg":"#f4f6f9","nodeBorder":"#b6bfcc","clusterBkg":"#ffffff","clusterBorder":"#d5dae2","actorBkg":"#f4f6f9","actorBorder":"#b6bfcc","actorTextColor":"#16181d","actorLineColor":"#b6bfcc","signalColor":"#5b6472","signalTextColor":"#16181d","noteBkgColor":"#eaf0fe","noteBorderColor":"#b9cbf8","noteTextColor":"#16181d"},"sequence":{"mirrorActors":false},"flowchart":{"curve":"linear","nodeSpacing":32,"rankSpacing":48,"padding":14,"wrappingWidth":280}}}%%
flowchart LR
    B["브라우저"] -->|"/api/menus<br/>같은 출처, 검사 없음"| V["Vite :5173"]:::hot
    V -->|"/menus<br/>서버끼리, 검사 없음"| F["FastAPI :8000"]
    classDef hot fill:#eaf0fe,stroke:#1d4fd7,color:#16181d
    classDef off fill:#ffffff,stroke:#b6bfcc,stroke-dasharray:4 4,color:#5b6472
```

### 23. 138-llm-how-it-works

```mermaid
%%{init: {"theme":"base","fontFamily":"Pretendard, sans-serif","fontSize":15,"themeVariables":{"fontSize":"15px","primaryColor":"#f4f6f9","primaryTextColor":"#16181d","primaryBorderColor":"#b6bfcc","lineColor":"#5b6472","edgeLabelBackground":"#ffffff","mainBkg":"#f4f6f9","nodeBorder":"#b6bfcc","clusterBkg":"#ffffff","clusterBorder":"#d5dae2","actorBkg":"#f4f6f9","actorBorder":"#b6bfcc","actorTextColor":"#16181d","actorLineColor":"#b6bfcc","signalColor":"#5b6472","signalTextColor":"#16181d","noteBkgColor":"#eaf0fe","noteBorderColor":"#b9cbf8","noteTextColor":"#16181d"},"sequence":{"mirrorActors":false},"flowchart":{"curve":"linear","nodeSpacing":32,"rankSpacing":48,"padding":14,"wrappingWidth":280}}}%%
flowchart TB
    Q["#quot;라떼 한 잔 얼마예요?#quot;"] -->|"토큰으로 자르기"| T["라 / 떼 / 한 / 잔 / 얼마 / 예요 / ?"]
    T -->|"모델: 다음에 올 토큰의 확률표"| P["#quot;보통#quot; 31%<br/>#quot;카페#quot; 22%<br/>#quot;라떼#quot; 9% …"]:::hot
    P -->|"고르기 (temperature)"| N["#quot;보통#quot;"]
    N -->|"고른 토큰을 붙이고<br/>다시 처음부터"| T
    N -->|"끝 토큰이 나오면"| A["#quot;보통 4,500원 정도예요.#quot;"]
    classDef hot fill:#eaf0fe,stroke:#1d4fd7,color:#16181d
    classDef off fill:#ffffff,stroke:#b6bfcc,stroke-dasharray:4 4,color:#5b6472
```

### 24. 139-llm-first-call

```mermaid
%%{init: {"theme":"base","fontFamily":"Pretendard, sans-serif","fontSize":15,"themeVariables":{"fontSize":"15px","primaryColor":"#f4f6f9","primaryTextColor":"#16181d","primaryBorderColor":"#b6bfcc","lineColor":"#5b6472","edgeLabelBackground":"#ffffff","mainBkg":"#f4f6f9","nodeBorder":"#b6bfcc","clusterBkg":"#ffffff","clusterBorder":"#d5dae2","actorBkg":"#f4f6f9","actorBorder":"#b6bfcc","actorTextColor":"#16181d","actorLineColor":"#b6bfcc","signalColor":"#5b6472","signalTextColor":"#16181d","noteBkgColor":"#eaf0fe","noteBorderColor":"#b9cbf8","noteTextColor":"#16181d"},"sequence":{"mirrorActors":false},"flowchart":{"curve":"linear","nodeSpacing":32,"rankSpacing":48,"padding":14,"wrappingWidth":280}}}%%
sequenceDiagram
    participant A as ask.py
    participant P as ollama 패키지
    participant S as Ollama 서버 (localhost:11434)<br/>qwen3:4b-instruct-2507-q4_K_M
    A->>P: messages (딕셔너리 리스트)
    P->>S: HTTP
    S-->>P: 답
    P-->>A: ChatResponse (답, 토큰 수, 시간)
```

### 25. 140-llm-conversation

```mermaid
%%{init: {"theme":"base","fontFamily":"Pretendard, sans-serif","fontSize":15,"themeVariables":{"fontSize":"15px","primaryColor":"#f4f6f9","primaryTextColor":"#16181d","primaryBorderColor":"#b6bfcc","lineColor":"#5b6472","edgeLabelBackground":"#ffffff","mainBkg":"#f4f6f9","nodeBorder":"#b6bfcc","clusterBkg":"#ffffff","clusterBorder":"#d5dae2","actorBkg":"#f4f6f9","actorBorder":"#b6bfcc","actorTextColor":"#16181d","actorLineColor":"#b6bfcc","signalColor":"#5b6472","signalTextColor":"#16181d","noteBkgColor":"#eaf0fe","noteBorderColor":"#b9cbf8","noteTextColor":"#16181d"},"sequence":{"mirrorActors":false},"flowchart":{"curve":"linear","nodeSpacing":32,"rankSpacing":48,"padding":14,"wrappingWidth":280}}}%%
flowchart LR
    A["1턴에 보내는 글<br/>system<br/>user 1: 지민이에요. 라떼 두 잔"] --> M1["모델"] --> R1["assistant 1"]
    B["2턴에 보내는 글<br/>system<br/>user 1<br/>assistant 1<br/>user 2: 하나는 에이드로"] --> M2["모델"] --> R2["assistant 2"]
    C["3턴에 보내는 글<br/>system<br/>user 1<br/>assistant 1<br/>user 2<br/>assistant 2<br/>user 3: 제 이름?"]:::hot --> M3["모델"] --> R3["#quot;지민 님이에요#quot;"]
    classDef hot fill:#eaf0fe,stroke:#1d4fd7,color:#16181d
    classDef off fill:#ffffff,stroke:#b6bfcc,stroke-dasharray:4 4,color:#5b6472
```

### 26. 142-structured-output

```mermaid
%%{init: {"theme":"base","fontFamily":"Pretendard, sans-serif","fontSize":15,"themeVariables":{"fontSize":"15px","primaryColor":"#f4f6f9","primaryTextColor":"#16181d","primaryBorderColor":"#b6bfcc","lineColor":"#5b6472","edgeLabelBackground":"#ffffff","mainBkg":"#f4f6f9","nodeBorder":"#b6bfcc","clusterBkg":"#ffffff","clusterBorder":"#d5dae2","actorBkg":"#f4f6f9","actorBorder":"#b6bfcc","actorTextColor":"#16181d","actorLineColor":"#b6bfcc","signalColor":"#5b6472","signalTextColor":"#16181d","noteBkgColor":"#eaf0fe","noteBorderColor":"#b9cbf8","noteTextColor":"#16181d"},"sequence":{"mirrorActors":false},"flowchart":{"curve":"linear","nodeSpacing":32,"rankSpacing":48,"padding":14,"wrappingWidth":280}}}%%
flowchart TB
    Q["#quot;라떼 두 잔이랑 레몬 에이드 하나요#quot;"] -->|"system 규칙과 함께 읽어요"| M["모델<br/>Ollama가 format= 스키마에<br/>안 맞는 토큰을 막아요"]
    M --> J["JSON 글자<br/>{#quot;items#quot;: [{#quot;menu#quot;: #quot;라떼#quot;,<br/>#quot;qty#quot;: 2, #quot;option#quot;: #quot;#quot;}, …]}"]
    J -->|"Order<br/>.model_validate_json()"| O["Order<br/>라떼 2, 레몬 에이드 1"]:::hot --> S["합계 14,000원"]
    J -->|"검사 실패<br/>(ValidationError)"| R["오류를 붙여<br/>한 번 더 묻기"]
    R -->|"그래도 안 되면"| H["None, 사람에게"]
    R --> M
    classDef hot fill:#eaf0fe,stroke:#1d4fd7,color:#16181d
    classDef off fill:#ffffff,stroke:#b6bfcc,stroke-dasharray:4 4,color:#5b6472
```
