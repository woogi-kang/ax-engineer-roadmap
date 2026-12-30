# 흐름도 모아 보기 6

### 66. 63-css-grid

```mermaid
%%{init: {"theme":"base","fontFamily":"Pretendard, sans-serif","fontSize":15,"themeVariables":{"fontSize":"15px","primaryColor":"#f4f6f9","primaryTextColor":"#16181d","primaryBorderColor":"#b6bfcc","lineColor":"#5b6472","edgeLabelBackground":"#ffffff","mainBkg":"#f4f6f9","nodeBorder":"#b6bfcc","clusterBkg":"#ffffff","clusterBorder":"#d5dae2","actorBkg":"#f4f6f9","actorBorder":"#b6bfcc","actorTextColor":"#16181d","actorLineColor":"#b6bfcc","signalColor":"#5b6472","signalTextColor":"#16181d","noteBkgColor":"#eaf0fe","noteBorderColor":"#b9cbf8","noteTextColor":"#16181d"},"sequence":{"mirrorActors":false},"flowchart":{"curve":"linear","nodeSpacing":32,"rankSpacing":48,"padding":14,"wrappingWidth":280}}}%%
block-beta
    columns 3
    A["선 1과 2 사이"] B["선 2와 3 사이"] C["선 3과 4 사이"]
    D["칸"] E["영역 (칸 두 개)"]:2
    F["칸"] G["칸"] H["칸"]
    class E hot
    class A,B,C off
    classDef hot fill:#eaf0fe,stroke:#1d4fd7,color:#16181d
    classDef off fill:#ffffff,stroke:#b6bfcc,stroke-dasharray:4 4,color:#5b6472
```

### 67. 64-css-responsive

```mermaid
%%{init: {"theme":"base","fontFamily":"Pretendard, sans-serif","fontSize":15,"themeVariables":{"fontSize":"15px","primaryColor":"#f4f6f9","primaryTextColor":"#16181d","primaryBorderColor":"#b6bfcc","lineColor":"#5b6472","edgeLabelBackground":"#ffffff","mainBkg":"#f4f6f9","nodeBorder":"#b6bfcc","clusterBkg":"#ffffff","clusterBorder":"#d5dae2","actorBkg":"#f4f6f9","actorBorder":"#b6bfcc","actorTextColor":"#16181d","actorLineColor":"#b6bfcc","signalColor":"#5b6472","signalTextColor":"#16181d","noteBkgColor":"#eaf0fe","noteBorderColor":"#b9cbf8","noteTextColor":"#16181d"},"sequence":{"mirrorActors":false},"flowchart":{"curve":"linear","nodeSpacing":32,"rankSpacing":48,"padding":14,"wrappingWidth":280}}}%%
flowchart LR
    A["0px부터<br/>기본 규칙 (휴대폰)<br/>카드 1칸"] -->|"창이 넓어지면"| B["600px부터<br/>@media (width #gt;= 600px)<br/>카드 2칸"]:::hot
    B -->|"더 넓어지면"| C["900px부터<br/>@media (width #gt;= 900px)<br/>카드 3칸 + aside"]:::hot
    classDef hot fill:#eaf0fe,stroke:#1d4fd7,color:#16181d
    classDef off fill:#ffffff,stroke:#b6bfcc,stroke-dasharray:4 4,color:#5b6472
```

### 68. 72-js-json

```mermaid
%%{init: {"theme":"base","fontFamily":"Pretendard, sans-serif","fontSize":15,"themeVariables":{"fontSize":"15px","primaryColor":"#f4f6f9","primaryTextColor":"#16181d","primaryBorderColor":"#b6bfcc","lineColor":"#5b6472","edgeLabelBackground":"#ffffff","mainBkg":"#f4f6f9","nodeBorder":"#b6bfcc","clusterBkg":"#ffffff","clusterBorder":"#d5dae2","actorBkg":"#f4f6f9","actorBorder":"#b6bfcc","actorTextColor":"#16181d","actorLineColor":"#b6bfcc","signalColor":"#5b6472","signalTextColor":"#16181d","noteBkgColor":"#eaf0fe","noteBorderColor":"#b9cbf8","noteTextColor":"#16181d"},"sequence":{"mirrorActors":false},"flowchart":{"curve":"linear","nodeSpacing":32,"rankSpacing":48,"padding":14,"wrappingWidth":280}}}%%
flowchart TB
    A["보내는 쪽: 객체<br/>{ name: #quot;라떼#quot;, price: 5000 }<br/>메모리 안, 프로그램이 끝나면 사라져요"] -->|"JSON.stringify (직렬화)"| B["JSON 글자<br/>'{#quot;name#quot;:#quot;라떼#quot;,<br/>#quot;price#quot;:5000}'<br/>파일에 쓰고, 서버로 보내요"]:::hot
    B -->|"JSON.parse (역직렬화)"| C["받는 쪽: 다시 객체<br/>{ name: #quot;라떼#quot;, price: 5000 }<br/>latte.price로 꺼내요"]
    classDef hot fill:#eaf0fe,stroke:#1d4fd7,color:#16181d
    classDef off fill:#ffffff,stroke:#b6bfcc,stroke-dasharray:4 4,color:#5b6472
```

### 69. 80-nvm-npm

```mermaid
%%{init: {"theme":"base","fontFamily":"Pretendard, sans-serif","fontSize":15,"themeVariables":{"fontSize":"15px","primaryColor":"#f4f6f9","primaryTextColor":"#16181d","primaryBorderColor":"#b6bfcc","lineColor":"#5b6472","edgeLabelBackground":"#ffffff","mainBkg":"#f4f6f9","nodeBorder":"#b6bfcc","clusterBkg":"#ffffff","clusterBorder":"#d5dae2","actorBkg":"#f4f6f9","actorBorder":"#b6bfcc","actorTextColor":"#16181d","actorLineColor":"#b6bfcc","signalColor":"#5b6472","signalTextColor":"#16181d","noteBkgColor":"#eaf0fe","noteBorderColor":"#b9cbf8","noteTextColor":"#16181d"},"sequence":{"mirrorActors":false},"flowchart":{"curve":"linear","nodeSpacing":32,"rankSpacing":48,"padding":14,"wrappingWidth":280}}}%%
flowchart TB
    subgraph N["nvm (컴퓨터에 하나) · ~/.nvm/versions/node/"]
        direction LR
        U["nvm use 26"] --> A["v26.14.0<br/>npm 11.21.3"]:::hot
        U ~~~ B["v22.23.5<br/>npm 10.9.9"]
        U ~~~ C["v18.20.8<br/>npm 10.8.2"]
    end
    subgraph M["npm (프로젝트마다) · npm-practice/"]
        direction LR
        R["npm 저장소<br/>registry.npmjs.org"] -->|"npm install dayjs"| D["package.json<br/>필요한 패키지 목록"]
        R --> E["package-lock.json<br/>받은 정확한 버전"]
        R --> F["node_modules/<br/>받은 코드<br/>(GitHub에 안 올려요)"]
    end
    N ~~~ M
    classDef hot fill:#eaf0fe,stroke:#1d4fd7,color:#16181d
    classDef off fill:#ffffff,stroke:#b6bfcc,stroke-dasharray:4 4,color:#5b6472
```

### 70. 87-react-lists

```mermaid
%%{init: {"theme":"base","fontFamily":"Pretendard, sans-serif","fontSize":15,"themeVariables":{"fontSize":"15px","primaryColor":"#f4f6f9","primaryTextColor":"#16181d","primaryBorderColor":"#b6bfcc","lineColor":"#5b6472","edgeLabelBackground":"#ffffff","mainBkg":"#f4f6f9","nodeBorder":"#b6bfcc","clusterBkg":"#ffffff","clusterBorder":"#d5dae2","actorBkg":"#f4f6f9","actorBorder":"#b6bfcc","actorTextColor":"#16181d","actorLineColor":"#b6bfcc","signalColor":"#5b6472","signalTextColor":"#16181d","noteBkgColor":"#eaf0fe","noteBorderColor":"#b9cbf8","noteTextColor":"#16181d"},"sequence":{"mirrorActors":false},"flowchart":{"curve":"linear","nodeSpacing":32,"rankSpacing":48,"padding":14,"wrappingWidth":280}}}%%
flowchart TB
    A["src/data/menu.ts<br/>menus 배열 (데이터)"] -->|"menus.map((m) =#gt;<br/>#lt;MenuCard key={m.id} ... /#gt;)"| B["src/components/<br/>MenuList.tsx"]:::hot
    B -->|"카드 배열을 React가<br/>차례로 그려요"| C["화면<br/>아메리카노 / 라떼 품절 / 모카 / 녹차"]
    classDef hot fill:#eaf0fe,stroke:#1d4fd7,color:#16181d
    classDef off fill:#ffffff,stroke:#b6bfcc,stroke-dasharray:4 4,color:#5b6472
```

### 71. 88-react-state-effect

```mermaid
%%{init: {"theme":"base","fontFamily":"Pretendard, sans-serif","fontSize":15,"themeVariables":{"fontSize":"15px","primaryColor":"#f4f6f9","primaryTextColor":"#16181d","primaryBorderColor":"#b6bfcc","lineColor":"#5b6472","edgeLabelBackground":"#ffffff","mainBkg":"#f4f6f9","nodeBorder":"#b6bfcc","clusterBkg":"#ffffff","clusterBorder":"#d5dae2","actorBkg":"#f4f6f9","actorBorder":"#b6bfcc","actorTextColor":"#16181d","actorLineColor":"#b6bfcc","signalColor":"#5b6472","signalTextColor":"#16181d","noteBkgColor":"#eaf0fe","noteBorderColor":"#b9cbf8","noteTextColor":"#16181d"},"sequence":{"mirrorActors":false},"flowchart":{"curve":"linear","nodeSpacing":32,"rankSpacing":48,"padding":14,"wrappingWidth":280}}}%%
flowchart LR
    A["버튼 + 누름"] --> B["setQty(1)"] --> C["React가 MenuCard()를<br/>다시 불러요<br/>qty는 React가<br/>기억해 둔 1"]:::hot --> D["화면 1잔"]
    classDef hot fill:#eaf0fe,stroke:#1d4fd7,color:#16181d
    classDef off fill:#ffffff,stroke:#b6bfcc,stroke-dasharray:4 4,color:#5b6472
```

### 72. 92-react-fetch

```mermaid
%%{init: {"theme":"base","fontFamily":"Pretendard, sans-serif","fontSize":15,"themeVariables":{"fontSize":"15px","primaryColor":"#f4f6f9","primaryTextColor":"#16181d","primaryBorderColor":"#b6bfcc","lineColor":"#5b6472","edgeLabelBackground":"#ffffff","mainBkg":"#f4f6f9","nodeBorder":"#b6bfcc","clusterBkg":"#ffffff","clusterBorder":"#d5dae2","actorBkg":"#f4f6f9","actorBorder":"#b6bfcc","actorTextColor":"#16181d","actorLineColor":"#b6bfcc","signalColor":"#5b6472","signalTextColor":"#16181d","noteBkgColor":"#eaf0fe","noteBorderColor":"#b9cbf8","noteTextColor":"#16181d"},"sequence":{"mirrorActors":false},"flowchart":{"curve":"linear","nodeSpacing":32,"rankSpacing":48,"padding":14,"wrappingWidth":280}}}%%
sequenceDiagram
    participant B as 브라우저 (앱)
    participant V as Vite :5173
    participant P as 파이썬 서버 :8000
    B->>V: fetch("/api/menus.json")
    V->>P: proxy
    Note over P: api/menus.json 읽기
    P-->>V: 메뉴 배열
    V-->>B: 메뉴 배열
```

### 73. 94-why-nextjs

```mermaid
%%{init: {"theme":"base","fontFamily":"Pretendard, sans-serif","fontSize":15,"themeVariables":{"fontSize":"15px","primaryColor":"#f4f6f9","primaryTextColor":"#16181d","primaryBorderColor":"#b6bfcc","lineColor":"#5b6472","edgeLabelBackground":"#ffffff","mainBkg":"#f4f6f9","nodeBorder":"#b6bfcc","clusterBkg":"#ffffff","clusterBorder":"#d5dae2","actorBkg":"#f4f6f9","actorBorder":"#b6bfcc","actorTextColor":"#16181d","actorLineColor":"#b6bfcc","signalColor":"#5b6472","signalTextColor":"#16181d","noteBkgColor":"#eaf0fe","noteBorderColor":"#b9cbf8","noteTextColor":"#16181d"},"sequence":{"mirrorActors":false},"flowchart":{"curve":"linear","nodeSpacing":32,"rankSpacing":48,"padding":14,"wrappingWidth":280}}}%%
flowchart TB
    subgraph CSR["브라우저에서 그리기 (CSR, Vite 앱)"]
        direction LR
        A["서버가 보낸<br/>빈 HTML + JS"] --> B["JS 받기"] --> C["데이터 받기"] --> D["그리기<br/>다 끝나야 보여요"]:::hot
    end
    subgraph SSR["서버에서 그리기 (SSR, Next.js 앱)"]
        direction LR
        E["서버에서<br/>React 실행"] --> F["내용이 찬 HTML<br/>바로 보여요"]:::hot --> G["JS 받기"] --> H["버튼이 살아나요<br/>(하이드레이션)"]
    end
    CSR ~~~ SSR
    classDef hot fill:#eaf0fe,stroke:#1d4fd7,color:#16181d
    classDef off fill:#ffffff,stroke:#b6bfcc,stroke-dasharray:4 4,color:#5b6472
```

### 74. 96-next-routing

```mermaid
%%{init: {"theme":"base","fontFamily":"Pretendard, sans-serif","fontSize":15,"themeVariables":{"fontSize":"15px","primaryColor":"#f4f6f9","primaryTextColor":"#16181d","primaryBorderColor":"#b6bfcc","lineColor":"#5b6472","edgeLabelBackground":"#ffffff","mainBkg":"#f4f6f9","nodeBorder":"#b6bfcc","clusterBkg":"#ffffff","clusterBorder":"#d5dae2","actorBkg":"#f4f6f9","actorBorder":"#b6bfcc","actorTextColor":"#16181d","actorLineColor":"#b6bfcc","signalColor":"#5b6472","signalTextColor":"#16181d","noteBkgColor":"#eaf0fe","noteBorderColor":"#b9cbf8","noteTextColor":"#16181d"},"sequence":{"mirrorActors":false},"flowchart":{"curve":"linear","nodeSpacing":32,"rankSpacing":48,"padding":14,"wrappingWidth":280}}}%%
flowchart LR
    A["app<br/>localhost:3000"] --> B["menu<br/>/menu"] --> C["[id]<br/>/2 (id = #quot;2#quot;)"]:::hot --> D["page.tsx"]
    classDef hot fill:#eaf0fe,stroke:#1d4fd7,color:#16181d
    classDef off fill:#ffffff,stroke:#b6bfcc,stroke-dasharray:4 4,color:#5b6472
```
