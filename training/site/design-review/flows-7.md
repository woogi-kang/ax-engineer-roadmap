# 다시 보기

### 31. 148-pgvector

```mermaid
%%{init: {"theme":"base","fontFamily":"Pretendard, sans-serif","fontSize":15,"themeVariables":{"fontSize":"15px","primaryColor":"#f4f6f9","primaryTextColor":"#16181d","primaryBorderColor":"#b6bfcc","lineColor":"#5b6472","edgeLabelBackground":"#ffffff","mainBkg":"#f4f6f9","nodeBorder":"#b6bfcc","clusterBkg":"#ffffff","clusterBorder":"#d5dae2","actorBkg":"#f4f6f9","actorBorder":"#b6bfcc","actorTextColor":"#16181d","actorLineColor":"#b6bfcc","signalColor":"#5b6472","signalTextColor":"#16181d","noteBkgColor":"#eaf0fe","noteBorderColor":"#b9cbf8","noteTextColor":"#16181d"},"sequence":{"mirrorActors":false},"flowchart":{"curve":"linear","nodeSpacing":32,"rankSpacing":48,"padding":14,"wrappingWidth":280}}}%%
flowchart TB
    subgraph P["미리 해 두기"]
        direction LR
        A["조각 18개"] -->|"embed"| B["벡터 18개"] -->|"INSERT"| T[("chunks 표")]
    end
    subgraph Q["질문이 올 때마다"]
        direction LR
        U["질문"] -->|"embed"| W["질문 벡터"] --> O["ORDER BY embedding<br/>#lt;=#gt; 질문 벡터<br/>LIMIT 3"]:::hot
    end
    P -->|"chunks 표에서"| Q
    classDef hot fill:#eaf0fe,stroke:#1d4fd7,color:#16181d
    classDef off fill:#ffffff,stroke:#b6bfcc,stroke-dasharray:4 4,color:#5b6472
```


### 36. 154-mcp-why

```mermaid
%%{init: {"theme":"base","fontFamily":"Pretendard, sans-serif","fontSize":15,"themeVariables":{"fontSize":"15px","primaryColor":"#f4f6f9","primaryTextColor":"#16181d","primaryBorderColor":"#b6bfcc","lineColor":"#5b6472","edgeLabelBackground":"#ffffff","mainBkg":"#f4f6f9","nodeBorder":"#b6bfcc","clusterBkg":"#ffffff","clusterBorder":"#d5dae2","actorBkg":"#f4f6f9","actorBorder":"#b6bfcc","actorTextColor":"#16181d","actorLineColor":"#b6bfcc","signalColor":"#5b6472","signalTextColor":"#16181d","noteBkgColor":"#eaf0fe","noteBorderColor":"#b9cbf8","noteTextColor":"#16181d"},"sequence":{"mirrorActors":false},"flowchart":{"curve":"linear","nodeSpacing":32,"rankSpacing":48,"padding":14,"wrappingWidth":280}}}%%
flowchart TB
    subgraph H["호스트 (Claude Code, 챗봇 앱, 내 파이썬 프로그램)"]
        M["모델"] <--> C1["MCP 클라이언트"]:::hot
        M <--> C2["MCP 클라이언트"]
        M <--> C3["MCP 클라이언트"]
    end
    C1 <-->|"JSON-RPC"| S1["카페 MCP 서버<br/>도구, 리소스, 프롬프트"]
    C2 <-->|"JSON-RPC"| S2["GitHub MCP 서버"]
    C3 <-->|"JSON-RPC"| S3["DB MCP 서버"]
    classDef hot fill:#eaf0fe,stroke:#1d4fd7,color:#16181d
    classDef off fill:#ffffff,stroke:#b6bfcc,stroke-dasharray:4 4,color:#5b6472
```


### 40. 173-guardrails

```mermaid
%%{init: {"theme":"base","fontFamily":"Pretendard, sans-serif","fontSize":15,"themeVariables":{"fontSize":"15px","primaryColor":"#f4f6f9","primaryTextColor":"#16181d","primaryBorderColor":"#b6bfcc","lineColor":"#5b6472","edgeLabelBackground":"#ffffff","mainBkg":"#f4f6f9","nodeBorder":"#b6bfcc","clusterBkg":"#ffffff","clusterBorder":"#d5dae2","actorBkg":"#f4f6f9","actorBorder":"#b6bfcc","actorTextColor":"#16181d","actorLineColor":"#b6bfcc","signalColor":"#5b6472","signalTextColor":"#16181d","noteBkgColor":"#eaf0fe","noteBorderColor":"#b9cbf8","noteTextColor":"#16181d"},"sequence":{"mirrorActors":false},"flowchart":{"curve":"linear","nodeSpacing":32,"rankSpacing":48,"padding":14,"wrappingWidth":280}}}%%
flowchart TB
    subgraph I["모델에 들어가기 전"]
        direction LR
        U["손님 글"] --> A["가리기"]:::hot --> B["패턴 거르기"]:::hot --> M["모델"]
    end
    subgraph T["모델이 도구를 부를 때"]
        direction LR
        C["도구 호출"] --> P["서버 권한 확인"]:::hot --> R["도구 결과"] --> G["가리기"]:::hot
        C -->|"되돌리기 어려운 일"| H["사람 확인"]:::hot
    end
    subgraph O["답이 나가기 전"]
        direction LR
        D["모델 답"] --> E["내보내기 전 검사"]:::hot --> F["손님"]
    end
    I --> T --> O
    classDef hot fill:#eaf0fe,stroke:#1d4fd7,color:#16181d
    classDef off fill:#ffffff,stroke:#b6bfcc,stroke-dasharray:4 4,color:#5b6472
```


### 58. 49-gradient-descent

```mermaid
%%{init: {"theme":"base","fontFamily":"Pretendard, sans-serif","fontSize":15,"themeVariables":{"fontSize":"15px","primaryColor":"#f4f6f9","primaryTextColor":"#16181d","primaryBorderColor":"#b6bfcc","lineColor":"#5b6472","edgeLabelBackground":"#ffffff","mainBkg":"#f4f6f9","nodeBorder":"#b6bfcc","clusterBkg":"#ffffff","clusterBorder":"#d5dae2","actorBkg":"#f4f6f9","actorBorder":"#b6bfcc","actorTextColor":"#16181d","actorLineColor":"#b6bfcc","signalColor":"#5b6472","signalTextColor":"#16181d","noteBkgColor":"#eaf0fe","noteBorderColor":"#b9cbf8","noteTextColor":"#16181d"},"sequence":{"mirrorActors":false},"flowchart":{"curve":"linear","nodeSpacing":32,"rankSpacing":48,"padding":14,"wrappingWidth":280}}}%%
flowchart LR
    W["지금 w, b"] --> A["예측"] --> B["손실 (MSE)"] --> C["경사 보기"] --> D["고치기"]:::hot
    D -->|"한 바퀴 = 1 epoch<br/>수업은 1000번"| W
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
        R["npm 저장소<br/>registry.npmjs.org"] --> I["npm install dayjs"]:::hot
        I --> D["package.json<br/>필요한 패키지 목록"]
        I --> E["package-lock.json<br/>받은 정확한 버전"]
        I --> F["node_modules/<br/>받은 코드<br/>(GitHub에 안 올려요)"]
    end
    N ~~~ M
    classDef hot fill:#eaf0fe,stroke:#1d4fd7,color:#16181d
    classDef off fill:#ffffff,stroke:#b6bfcc,stroke-dasharray:4 4,color:#5b6472
```

