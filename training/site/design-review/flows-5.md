# 흐름도 모아 보기 5

### 53. 35-docker-cli

```mermaid
%%{init: {"theme":"base","fontFamily":"Pretendard, sans-serif","fontSize":15,"themeVariables":{"fontSize":"15px","primaryColor":"#f4f6f9","primaryTextColor":"#16181d","primaryBorderColor":"#b6bfcc","lineColor":"#5b6472","edgeLabelBackground":"#ffffff","mainBkg":"#f4f6f9","nodeBorder":"#b6bfcc","clusterBkg":"#ffffff","clusterBorder":"#d5dae2","actorBkg":"#f4f6f9","actorBorder":"#b6bfcc","actorTextColor":"#16181d","actorLineColor":"#b6bfcc","signalColor":"#5b6472","signalTextColor":"#16181d","noteBkgColor":"#eaf0fe","noteBorderColor":"#b9cbf8","noteTextColor":"#16181d"},"sequence":{"mirrorActors":false},"flowchart":{"curve":"linear","nodeSpacing":32,"rankSpacing":48,"padding":14,"wrappingWidth":280}}}%%
flowchart LR
    H["Docker Hub"] -->|"docker pull"| I["이미지 postgres:18<br/>붕어빵 틀"]
    I -->|"docker run"| C["컨테이너 my-pg<br/>붕어빵"]:::hot
    F["내 폴더 ~/shop-demo<br/>shop_demo.sql"] -->|"docker cp<br/>exec -i #lt;"| C
    Y["compose.yaml"] -->|"docker compose up -d"| C
    T["내 터미널"] -->|"docker exec -it"| C
    C -->|"/var/lib/<br/>postgresql"| V[("볼륨 pgdata<br/>붕어빵 밖 보관함")]
    classDef hot fill:#eaf0fe,stroke:#1d4fd7,color:#16181d
    classDef off fill:#ffffff,stroke:#b6bfcc,stroke-dasharray:4 4,color:#5b6472
```

### 54. 38-sql-case

```mermaid
%%{init: {"theme":"base","fontFamily":"Pretendard, sans-serif","fontSize":15,"themeVariables":{"fontSize":"15px","primaryColor":"#f4f6f9","primaryTextColor":"#16181d","primaryBorderColor":"#b6bfcc","lineColor":"#5b6472","edgeLabelBackground":"#ffffff","mainBkg":"#f4f6f9","nodeBorder":"#b6bfcc","clusterBkg":"#ffffff","clusterBorder":"#d5dae2","actorBkg":"#f4f6f9","actorBorder":"#b6bfcc","actorTextColor":"#16181d","actorLineColor":"#b6bfcc","signalColor":"#5b6472","signalTextColor":"#16181d","noteBkgColor":"#eaf0fe","noteBorderColor":"#b9cbf8","noteTextColor":"#16181d"},"sequence":{"mirrorActors":false},"flowchart":{"curve":"linear","nodeSpacing":32,"rankSpacing":48,"padding":14,"wrappingWidth":280}}}%%
flowchart LR
    subgraph G["먼저 묶임"]
        A["sport_id = 1"] --- B["AND"]:::hot --- C["level = '초급'"]
    end
    G --- O["OR"]
    O --- D["start_time #lt; '09:00'<br/>9시 전인 강좌 전부"]
    classDef hot fill:#eaf0fe,stroke:#1d4fd7,color:#16181d
    classDef off fill:#ffffff,stroke:#b6bfcc,stroke-dasharray:4 4,color:#5b6472
```

### 55. 43-sql-transaction

```mermaid
%%{init: {"theme":"base","fontFamily":"Pretendard, sans-serif","fontSize":15,"themeVariables":{"fontSize":"15px","primaryColor":"#f4f6f9","primaryTextColor":"#16181d","primaryBorderColor":"#b6bfcc","lineColor":"#5b6472","edgeLabelBackground":"#ffffff","mainBkg":"#f4f6f9","nodeBorder":"#b6bfcc","clusterBkg":"#ffffff","clusterBorder":"#d5dae2","actorBkg":"#f4f6f9","actorBorder":"#b6bfcc","actorTextColor":"#16181d","actorLineColor":"#b6bfcc","signalColor":"#5b6472","signalTextColor":"#16181d","noteBkgColor":"#eaf0fe","noteBorderColor":"#b9cbf8","noteTextColor":"#16181d"},"sequence":{"mirrorActors":false},"flowchart":{"curve":"linear","nodeSpacing":32,"rankSpacing":48,"padding":14,"wrappingWidth":280}}}%%
flowchart LR
    B["BEGIN;<br/>저장 지점"] --> W["UPDATE …<br/>DELETE …<br/>INSERT …<br/>아직 내 창에만 있어요"]:::hot
    W -->|"COMMIT;"| C["확정<br/>다른 창에도 보여요"]
    W -->|"ROLLBACK;"| R["BEGIN 때로<br/>한꺼번에 돌아가요"]
    classDef hot fill:#eaf0fe,stroke:#1d4fd7,color:#16181d
    classDef off fill:#ffffff,stroke:#b6bfcc,stroke-dasharray:4 4,color:#5b6472
```

### 56. 44-python-postgres

```mermaid
%%{init: {"theme":"base","fontFamily":"Pretendard, sans-serif","fontSize":15,"themeVariables":{"fontSize":"15px","primaryColor":"#f4f6f9","primaryTextColor":"#16181d","primaryBorderColor":"#b6bfcc","lineColor":"#5b6472","edgeLabelBackground":"#ffffff","mainBkg":"#f4f6f9","nodeBorder":"#b6bfcc","clusterBkg":"#ffffff","clusterBorder":"#d5dae2","actorBkg":"#f4f6f9","actorBorder":"#b6bfcc","actorTextColor":"#16181d","actorLineColor":"#b6bfcc","signalColor":"#5b6472","signalTextColor":"#16181d","noteBkgColor":"#eaf0fe","noteBorderColor":"#b9cbf8","noteTextColor":"#16181d"},"sequence":{"mirrorActors":false},"flowchart":{"curve":"linear","nodeSpacing":32,"rankSpacing":48,"padding":14,"wrappingWidth":280}}}%%
sequenceDiagram
    participant M as main.py
    participant P as psycopg
    participant D as PostgreSQL<br/>my-pg
    M->>P: SQL 글자
    P->>D: localhost:5432
    D-->>P: 결과 표
    P-->>M: 튜플의 리스트
```

### 57. 48-linear-regression

```mermaid
%%{init: {"theme":"base","fontFamily":"Pretendard, sans-serif","fontSize":15,"themeVariables":{"fontSize":"15px","primaryColor":"#f4f6f9","primaryTextColor":"#16181d","primaryBorderColor":"#b6bfcc","lineColor":"#5b6472","edgeLabelBackground":"#ffffff","mainBkg":"#f4f6f9","nodeBorder":"#b6bfcc","clusterBkg":"#ffffff","clusterBorder":"#d5dae2","actorBkg":"#f4f6f9","actorBorder":"#b6bfcc","actorTextColor":"#16181d","actorLineColor":"#b6bfcc","signalColor":"#5b6472","signalTextColor":"#16181d","noteBkgColor":"#eaf0fe","noteBorderColor":"#b9cbf8","noteTextColor":"#16181d"},"sequence":{"mirrorActors":false},"flowchart":{"curve":"linear","nodeSpacing":32,"rankSpacing":48,"padding":14,"wrappingWidth":280}}}%%
flowchart TB
    O["office.csv"] --> X["X = office[[#quot;area#quot;]]<br/>(200, 1) 표"]
    O --> Y["y = office[#quot;price#quot;]<br/>(200,) 한 줄"]
    M["model = LinearRegression()<br/>빈 모델 (붕어빵 틀로<br/>찍은 붕어빵)"]
    X --> F["model.fit(X, y)<br/>오차 제곱 합이 가장 작은<br/>직선을 한 번에 계산"]:::hot
    Y --> F
    M --> F
    F --> C["coef_ 465.67, intercept_ 4727.98<br/>데이터 분석 3강의 정답은 450, 5000"]
    C -->|"model.predict(표)"| P["예측"]
    P -->|"채점(정답, 예측)"| S["MAE 2,510<br/>RMSE 4,207<br/>R² 0.80"]
    classDef hot fill:#eaf0fe,stroke:#1d4fd7,color:#16181d
    classDef off fill:#ffffff,stroke:#b6bfcc,stroke-dasharray:4 4,color:#5b6472
```

### 58. 49-gradient-descent

```mermaid
%%{init: {"theme":"base","fontFamily":"Pretendard, sans-serif","fontSize":15,"themeVariables":{"fontSize":"15px","primaryColor":"#f4f6f9","primaryTextColor":"#16181d","primaryBorderColor":"#b6bfcc","lineColor":"#5b6472","edgeLabelBackground":"#ffffff","mainBkg":"#f4f6f9","nodeBorder":"#b6bfcc","clusterBkg":"#ffffff","clusterBorder":"#d5dae2","actorBkg":"#f4f6f9","actorBorder":"#b6bfcc","actorTextColor":"#16181d","actorLineColor":"#b6bfcc","signalColor":"#5b6472","signalTextColor":"#16181d","noteBkgColor":"#eaf0fe","noteBorderColor":"#b9cbf8","noteTextColor":"#16181d"},"sequence":{"mirrorActors":false},"flowchart":{"curve":"linear","nodeSpacing":32,"rankSpacing":48,"padding":14,"wrappingWidth":280}}}%%
flowchart LR
    W["지금 w, b"] --> A["예측"] --> B["손실 (MSE)"] --> C["경사 보기"] --> D["고치기"]:::hot
    D -->|"한 바퀴 = 1 epoch, 수업은 1000번"| W
    classDef hot fill:#eaf0fe,stroke:#1d4fd7,color:#16181d
    classDef off fill:#ffffff,stroke:#b6bfcc,stroke-dasharray:4 4,color:#5b6472
```

### 59. 50-multiple-regression

```mermaid
%%{init: {"theme":"base","fontFamily":"Pretendard, sans-serif","fontSize":15,"themeVariables":{"fontSize":"15px","primaryColor":"#f4f6f9","primaryTextColor":"#16181d","primaryBorderColor":"#b6bfcc","lineColor":"#5b6472","edgeLabelBackground":"#ffffff","mainBkg":"#f4f6f9","nodeBorder":"#b6bfcc","clusterBkg":"#ffffff","clusterBorder":"#d5dae2","actorBkg":"#f4f6f9","actorBorder":"#b6bfcc","actorTextColor":"#16181d","actorLineColor":"#b6bfcc","signalColor":"#5b6472","signalTextColor":"#16181d","noteBkgColor":"#eaf0fe","noteBorderColor":"#b9cbf8","noteTextColor":"#16181d"},"sequence":{"mirrorActors":false},"flowchart":{"curve":"linear","nodeSpacing":32,"rankSpacing":48,"padding":14,"wrappingWidth":280}}}%%
flowchart LR
    D["df<br/>학생 10명"] -->|"그래프로 보기"| S["sns.scatterplot 3개<br/>plt.subplots(1, 3)의<br/>axes[0], axes[1], axes[2]"]
    D -->|"df.corr()"| H["sns.heatmap(corr)<br/>annot=True, fmt=#quot;.2f#quot;<br/>vmin=-1, vmax=1"]
    D -->|"학습하기"| X["X (10, 3)<br/>study_hours, sleep_hours,<br/>practice_count<br/>y = score (10,)"]
    X -->|"model.fit(X, y)"| C["coef_<br/>[5.80, 2.68, 0.63]<br/>intercept_ 17.66"]:::hot
    classDef hot fill:#eaf0fe,stroke:#1d4fd7,color:#16181d
    classDef off fill:#ffffff,stroke:#b6bfcc,stroke-dasharray:4 4,color:#5b6472
```

### 60. 51-train-test-split

```mermaid
%%{init: {"theme":"base","fontFamily":"Pretendard, sans-serif","fontSize":15,"themeVariables":{"fontSize":"15px","primaryColor":"#f4f6f9","primaryTextColor":"#16181d","primaryBorderColor":"#b6bfcc","lineColor":"#5b6472","edgeLabelBackground":"#ffffff","mainBkg":"#f4f6f9","nodeBorder":"#b6bfcc","clusterBkg":"#ffffff","clusterBorder":"#d5dae2","actorBkg":"#f4f6f9","actorBorder":"#b6bfcc","actorTextColor":"#16181d","actorLineColor":"#b6bfcc","signalColor":"#5b6472","signalTextColor":"#16181d","noteBkgColor":"#eaf0fe","noteBorderColor":"#b9cbf8","noteTextColor":"#16181d"},"sequence":{"mirrorActors":false},"flowchart":{"curve":"linear","nodeSpacing":32,"rankSpacing":48,"padding":14,"wrappingWidth":280}}}%%
flowchart LR
    X["X, y (학생 10명)<br/>train_test_split<br/>test_size=0.3<br/>random_state=42"] -->|"학습용 7명"| F["scaler.fit_transform<br/>자를 만들고 맞추기"]:::hot --> L["sgd.fit<br/>학습"]
    X -->|"채점용 3명"| G["scaler.transform<br/>같은 자로 맞추기"]:::hot --> P["sgd.predict<br/>예측"] --> R["r2_score<br/>채점"]
    F -.->|"평균과 표준편차"| G
    L -.->|"학습한 모델"| P
    classDef hot fill:#eaf0fe,stroke:#1d4fd7,color:#16181d
    classDef off fill:#ffffff,stroke:#b6bfcc,stroke-dasharray:4 4,color:#5b6472
```

### 61. 52-face-knn

```mermaid
%%{init: {"theme":"base","fontFamily":"Pretendard, sans-serif","fontSize":15,"themeVariables":{"fontSize":"15px","primaryColor":"#f4f6f9","primaryTextColor":"#16181d","primaryBorderColor":"#b6bfcc","lineColor":"#5b6472","edgeLabelBackground":"#ffffff","mainBkg":"#f4f6f9","nodeBorder":"#b6bfcc","clusterBkg":"#ffffff","clusterBorder":"#d5dae2","actorBkg":"#f4f6f9","actorBorder":"#b6bfcc","actorTextColor":"#16181d","actorLineColor":"#b6bfcc","signalColor":"#5b6472","signalTextColor":"#16181d","noteBkgColor":"#eaf0fe","noteBorderColor":"#b9cbf8","noteTextColor":"#16181d"},"sequence":{"mirrorActors":false},"flowchart":{"curve":"linear","nodeSpacing":32,"rankSpacing":48,"padding":14,"wrappingWidth":280}}}%%
flowchart TB
    subgraph A["사진 400장 (40명 × 10장)"]
        direction LR
        D["faces.data (400, 4096)<br/>사진 한 장을 4096칸<br/>한 줄로 편 것"] --> X["X"]
        T["faces.target (400,)<br/>사진마다 몇 번<br/>사람인지 (0~39)"] --> Y["y"]
    end
    subgraph B["새 사진 맞히기"]
        direction LR
        N["새 사진"] --> E["400장 모두와<br/>거리 재기"] --> K["가까운 K장<br/>고르기"] --> V["사람 번호로<br/>다수결"]:::hot --> P["예측"]
    end
    A --> B
    classDef hot fill:#eaf0fe,stroke:#1d4fd7,color:#16181d
    classDef off fill:#ffffff,stroke:#b6bfcc,stroke-dasharray:4 4,color:#5b6472
```

### 62. 53-logistic-regression

```mermaid
%%{init: {"theme":"base","fontFamily":"Pretendard, sans-serif","fontSize":15,"themeVariables":{"fontSize":"15px","primaryColor":"#f4f6f9","primaryTextColor":"#16181d","primaryBorderColor":"#b6bfcc","lineColor":"#5b6472","edgeLabelBackground":"#ffffff","mainBkg":"#f4f6f9","nodeBorder":"#b6bfcc","clusterBkg":"#ffffff","clusterBorder":"#d5dae2","actorBkg":"#f4f6f9","actorBorder":"#b6bfcc","actorTextColor":"#16181d","actorLineColor":"#b6bfcc","signalColor":"#5b6472","signalTextColor":"#16181d","noteBkgColor":"#eaf0fe","noteBorderColor":"#b9cbf8","noteTextColor":"#16181d"},"sequence":{"mirrorActors":false},"flowchart":{"curve":"linear","nodeSpacing":32,"rankSpacing":48,"padding":14,"wrappingWidth":280}}}%%
flowchart LR
    X["X<br/>(세 열)"] -->|"표준화"| Z["합계 z<br/>0.873×공부 - 0.37×수면<br/>+ 0.877×문제 + 0.447"]
    Z -->|"S자 곡선"| P["합격 확률 (0~1)<br/>predict_proba"]:::hot
    P -->|"0.5보다 크면"| T["True<br/>predict"]
    classDef hot fill:#eaf0fe,stroke:#1d4fd7,color:#16181d
    classDef off fill:#ffffff,stroke:#b6bfcc,stroke-dasharray:4 4,color:#5b6472
```

### 63. 54-html-basics

```mermaid
%%{init: {"theme":"base","fontFamily":"Pretendard, sans-serif","fontSize":15,"themeVariables":{"fontSize":"15px","primaryColor":"#f4f6f9","primaryTextColor":"#16181d","primaryBorderColor":"#b6bfcc","lineColor":"#5b6472","edgeLabelBackground":"#ffffff","mainBkg":"#f4f6f9","nodeBorder":"#b6bfcc","clusterBkg":"#ffffff","clusterBorder":"#d5dae2","actorBkg":"#f4f6f9","actorBorder":"#b6bfcc","actorTextColor":"#16181d","actorLineColor":"#b6bfcc","signalColor":"#5b6472","signalTextColor":"#16181d","noteBkgColor":"#eaf0fe","noteBorderColor":"#b9cbf8","noteTextColor":"#16181d"},"sequence":{"mirrorActors":false},"flowchart":{"curve":"linear","nodeSpacing":32,"rankSpacing":48,"padding":14,"wrappingWidth":280}}}%%
flowchart LR
    V["VS Code에서<br/>저장"] --> F["~/profile/<br/>index.html"] --> L["Live Preview 서버<br/>127.0.0.1:3000"]:::hot --> B["브라우저가<br/>그려요"]
    K["F5<br/>(launch.json)"] --> C["Chrome 새 창<br/>127.0.0.1:3000/<br/>지금 연 파일"] --> L
    classDef hot fill:#eaf0fe,stroke:#1d4fd7,color:#16181d
    classDef off fill:#ffffff,stroke:#b6bfcc,stroke-dasharray:4 4,color:#5b6472
```

### 64. 58-html-forms

```mermaid
%%{init: {"theme":"base","fontFamily":"Pretendard, sans-serif","fontSize":15,"themeVariables":{"fontSize":"15px","primaryColor":"#f4f6f9","primaryTextColor":"#16181d","primaryBorderColor":"#b6bfcc","lineColor":"#5b6472","edgeLabelBackground":"#ffffff","mainBkg":"#f4f6f9","nodeBorder":"#b6bfcc","clusterBkg":"#ffffff","clusterBorder":"#d5dae2","actorBkg":"#f4f6f9","actorBorder":"#b6bfcc","actorTextColor":"#16181d","actorLineColor":"#b6bfcc","signalColor":"#5b6472","signalTextColor":"#16181d","noteBkgColor":"#eaf0fe","noteBorderColor":"#b9cbf8","noteTextColor":"#16181d"},"sequence":{"mirrorActors":false},"flowchart":{"curve":"linear","nodeSpacing":32,"rankSpacing":48,"padding":14,"wrappingWidth":280}}}%%
flowchart LR
    F["contact.html<br/>form action=#quot;...#quot;<br/>칸, 칸, 칸, button"] -->|"보내기를<br/>누르면"| A["① 검사<br/>required, email, min"]:::hot
    A --> B["② name이 있는<br/>칸만 모으기"] --> C["③ &로 잇고<br/>한글은 %로"] --> D["④ action 주소로 이동<br/>thanks.html<br/>?name=...&email=..."]
    classDef hot fill:#eaf0fe,stroke:#1d4fd7,color:#16181d
    classDef off fill:#ffffff,stroke:#b6bfcc,stroke-dasharray:4 4,color:#5b6472
```

### 65. 62-css-flex

```mermaid
%%{init: {"theme":"base","fontFamily":"Pretendard, sans-serif","fontSize":15,"themeVariables":{"fontSize":"15px","primaryColor":"#f4f6f9","primaryTextColor":"#16181d","primaryBorderColor":"#b6bfcc","lineColor":"#5b6472","edgeLabelBackground":"#ffffff","mainBkg":"#f4f6f9","nodeBorder":"#b6bfcc","clusterBkg":"#ffffff","clusterBorder":"#d5dae2","actorBkg":"#f4f6f9","actorBorder":"#b6bfcc","actorTextColor":"#16181d","actorLineColor":"#b6bfcc","signalColor":"#5b6472","signalTextColor":"#16181d","noteBkgColor":"#eaf0fe","noteBorderColor":"#b9cbf8","noteTextColor":"#16181d"},"sequence":{"mirrorActors":false},"flowchart":{"curve":"linear","nodeSpacing":32,"rankSpacing":48,"padding":14,"wrappingWidth":280}}}%%
flowchart LR
    subgraph P["부모 (display: flex) · 줄 세우는 규칙을 여기에 써요"]
        A["자식"] -->|"주축"| B["자식"] -->|"기본 가로"| C["자식"]
    end
    classDef hot fill:#eaf0fe,stroke:#1d4fd7,color:#16181d
    classDef off fill:#ffffff,stroke:#b6bfcc,stroke-dasharray:4 4,color:#5b6472
```
