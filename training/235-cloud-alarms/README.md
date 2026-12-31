# AWS와 GCP 14강 · 지표와 알람, 장애 대응

> 데이터베이스를 직접 멈추고, 알람이 올 때까지 몇 초가 걸리는지 재요. 주문이 실패한 비율과 응답 시간을 지표로 남기고, 새벽에 주문 1건이 실패했다고 담당자를 깨우지 않는 기준을 정해요. 그다음 장애 대응 순서를 문서로 적고, 그 문서만 보고 복구해 봐요. 실습은 모두 내 컴퓨터의 Docker에서 하고 계정과 카드는 필요 없어요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/235-cloud-alarms/cloud-alarms-slides.html) · [PDF 받기](https://axroadmap.com/decks/235-cloud-alarms/cloud-alarms-slides.pdf) | [AWS와 GCP 13강 · 조금씩 배포하고 되돌리기](../234-cloud-rollout) | [풀스택 코드 구조 1강 · 규칙을 웹에서 떼어 내기](../219-fastapi-layers) |

<!-- /curriculum:top -->

## 학습 목표

- 고객이 겪는 증상과 그 원인을 나누고, 어느 쪽으로 알람을 만들지 정해요.
- 앱에 요청 수와 응답 시간 지표를 남기고, 실패한 비율과 p95를 조회해요.
- 실패한 비율, 지속 시간, 최소 건수로 알람 규칙을 만들고, 거짓 알람을 재현해서 줄여요.
- 지금 확인할 알람과 근무 시간에 볼 알람을 나누고, 알람이 오지 않는 경우를 찾아 막아요.
- 장애 대응 순서(runbook)를 적어 직접 복구하고, 사람을 탓하지 않는 기록을 남겨요.
- CloudWatch와 Cloud Monitoring에서 같은 일을 하는 이름과 명령을 찾아요.

## 시작하기 전에

- [6강](../197-cloud-deploy)의 컨테이너 배포, [FastAPI 19강](../209-fastapi-deploy-ready)의 `/health`와 연결 풀, [FastAPI 26강](../225-fastapi-load-test)의 p95를 알면 따라 할 수 있어요. 배포한 버전을 되돌리는 방법은 13강에서 다뤄요.
- Docker Desktop을 켜 두고 터미널을 두 개 써요. Windows에서는 Git Bash를 쓰고, 새 창을 열 때마다 `export MSYS_NO_PATHCONV=1`을 먼저 실행해요.
- 8000, 9090, 9093번 포트를 써요. 앞 강의의 서버가 켜져 있으면 먼저 꺼요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | :---: | --- |
| 들어가기 | 1~2 | 표지, 오늘의 순서 |
| 1 · 늦게 알게 된 장애 | 3~6 | 33시간 뒤에 안 장애, 주소마다 다른 상태 코드, 증상과 원인, 확인 결과를 받는 쪽 |
| 2 · 지표 남기기 | 7~12 | 지표가 알람이 되는 길, Counter와 Histogram, 미들웨어, 지표 주소, 실패한 비율, p95 |
| 3 · 알람 기준 정하기 | 13~18 | 첫 규칙, 새벽의 거짓 알람, `for`의 한계, 최소 건수, 숫자 고르기, SLO와 오류 예산 |
| 4 · 받는 사람과 알람 경로 | 19~24 | 급한 정도, 알람의 내용, 한꺼번에 온 알람, 끊긴 지표, 정기 신호, 시험 알람 |
| 5 · 장애 연습과 기록 | 25~30 | 대응 순서, runbook, 두 번의 연습, 사람을 탓하지 않는 기록 |
| 6 · 클라우드에서 쓸 때 | 31~35 | 이름의 짝, `put-metric-alarm`, 알림 정책, 비용과 LLM, 실무에서 더하는 것 |
| 정리 | 36~38 | 막힐 때 보는 표, 상황별 정리, 한 장 요약 |

## 핵심 개념

### 실무 상황: 33시간 뒤에 안 장애 (3~4쪽)

토요일 밤 11시 20분, 온라인 쇼핑몰 "우리 문구"의 데이터베이스 연결이 막혔어요. 그때부터 주문이 모두 실패했는데, 담당자는 월요일 아침 9시 10분에 고객센터 문의를 보고 알았어요. 서버는 켜져 있었고 첫 화면 주소 `/`도 200으로 응답해서, 서버가 켜져 있는지만 확인하던 화면에는 문제가 없었어요.

실습 앱에서 상황을 바꿔 가며 받은 상태 코드예요.

| 상황 | 첫 화면 `/` | `/health` | `POST /orders` |
| --- | :---: | :---: | :---: |
| 정상일 때 | 200 | 200 | 201 |
| 데이터베이스가 멈췄을 때 | 200 | 503 | 500 |
| 배포하다 `orders`의 컬럼 이름이 바뀌었을 때 | 200 | 200 | 500 |

`/health`는 데이터베이스에 연결만 해 봐서 셋째 상황을 찾지 못해요. 고객의 주문이 성공하는지는 실제 주문의 결과를 세어야 알 수 있어요.

### 배우는 내용

**지표**는 요청 수, 응답 시간처럼 시간에 따라 바뀌는 값을 숫자로 남긴 것이고, **알람**은 지표가 정한 기준을 넘었을 때 담당자에게 보내는 알림이에요. 이번 강의에서는 쇼핑몰 앱에 지표를 붙이고, Prometheus로 모으고, Alertmanager로 알람을 보내요. 그리고 일부러 장애를 내서 알람부터 복구까지 해 봐요.

### 필요한 이유: 멈춘 뒤 알기까지 걸린 시간 (13, 27쪽)

고객이 1초에 두 건씩 주문하는 상태에서 데이터베이스를 세 번 멈췄어요. 알람이 오면 스크립트가 바로 복구 명령을 실행하게 했어요.

| 연습 | 알람까지 | 다시 주문 성공까지 | 그동안 실패한 주문 |
| --- | ---: | ---: | ---: |
| 1번째 | 42초 | 68초 | 140건 |
| 2번째 | 44초 | 59초 | 117건 |
| 3번째 | 43초 | 57초 | 113건 |

사람이 일어나서 문서를 여는 시간은 빠져 있어서 실제로는 더 오래 걸려요. 알람이 없던 앞의 예시에서는 알기까지 33시간 50분이 걸렸어요.

### 고객이 겪는 증상으로 알람 만들기 (5~6쪽)

알람은 주문 실패와 느린 화면처럼 고객이 겪는 증상으로 만들어요. CPU 사용률이나 연결 수 같은 원인은 알람을 받은 뒤 조사할 때 봐요. 느린 기능을 켠 연습(28쪽)에서 상품 목록의 p95는 1.95초로 늘었는데 앱의 CPU 사용률은 5%였어요. CPU만 보고 있었다면 이 장애를 놓쳤을 거예요. [SRE 책](https://sre.google/sre-book/monitoring-distributed-systems/)도 "무엇이 고장 났는지"와 "왜 고장 났는지"를 구분하라고 하고, 볼 것을 몇 가지만 고른다면 응답 시간, 요청 수, 오류, 자원이 찬 정도를 보라고 해요.

상태 확인 주소는 결과를 받는 쪽에 맞춰 골라요. 로드 밸런서는 확인에 실패한 서버로 요청을 보내지 않고, ECS는 그 서버를 새것으로 바꿔요. 그런데 데이터베이스는 모든 서버가 함께 써요. 로드 밸런서에 `/health`를 적으면 데이터베이스가 멈춘 동안 멀쩡한 서버까지 모두 실패로 판정돼서 계속 새것으로 바뀔 수 있어요. AWS 엔지니어의 [글](https://builder.aws.com/content/3Ev53O39izHCtWLzp4XU6t8PC1O/implementing-health-checks)은 로드 밸런서에는 서버 자신만 확인하는 주소를 주라고 하고, [ECS Express Mode 문서](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/express-service-best-practices.html)는 중요한 의존성을 확인하는 주소를 만들라고 해요. 의견이 갈리는 부분이라 기준을 하나 정했어요. 모든 서버가 함께 쓰는 데이터베이스는 로드 밸런서의 확인에서 빼요. 로드 밸런서에는 [6강](../197-cloud-deploy)처럼 `/`를 적고, `/health`는 바깥의 모니터링 도구가 1분마다 불러서 알람에 써요.

### 지표를 모아서 알람 보내기 (7~12쪽)

```mermaid
flowchart TB
    A["앱<br/>요청을 세고 시간을 재요"] -->|"5초마다"| P["Prometheus<br/>모아서 확인해요"]:::hot
    P -->|"기준 초과"| M["Alertmanager<br/>묶고 골라요"]
    M -->|"웹훅"| I["inbox<br/>담당자 화면"]
```

Prometheus는 5초마다 앱이 남긴 숫자를 읽어 와요. 앱은 숫자를 남기기만 하고 기준을 넘었는지는 Prometheus가 판단해요. 그래서 앱이 멈춰도 알람을 보낼 수 있어요. 웹훅은 정해 둔 주소로 요청을 보내서 알리는 방법이에요. 회사에서는 이 자리에 대화방이나 당직 도구의 주소를 넣어요.

- **Counter**는 늘어나기만 하는 개수예요. 요청이 끝날 때마다 주소와 결과(`2xx`, `4xx`, `5xx`)별로 1을 더해요.
- **Histogram**은 걸린 시간을 구간별로 세요. 여기에서 p95를 어림해요. 구간의 경계는 기준으로 삼을 시간 가까이에 둬요.
- **Gauge**는 오르내리는 지금 값이에요. 사용 중인 데이터베이스 연결 수를 남겨요.
- 주소와 결과 같은 이름표를 **레이블**이라고 해요. 고객 번호나 주문 번호를 레이블로 쓰면 값마다 지표가 하나씩 생기니 넣지 마세요.

### 거짓 알람을 줄이는 기준 정하기 (13~17쪽)

"실패한 비율이 5%를 넘으면 울린다"는 규칙만 두면 새벽에 문제가 생겨요. 주문 4건을 보내면서 1건만 데이터베이스가 다시 켜지는 사이에 보냈더니 비율이 25%가 됐어요. 같은 상황을 세 규칙으로 한 번씩 실험했어요.

| 규칙 | 새벽 주문 4건 가운데 1건 실패 |
| --- | --- |
| 비율 5% | 울렸어요 |
| 비율 5%, `for: 30s` | 울렸어요 |
| 비율 5%, `for: 30s`, 최근 1분에 20건 이상 | 울리지 않았어요 |

`for`는 식이 참인 채로 정한 시간이 지나야 울리게 하는 설정이에요. 최근 1분을 보는 식에서는 실패 1건이 1분 동안 남아 있어서, 30초를 기다려도 걸러지지 않아요. `for`를 더 늘리면 완전히 멈춘 날에도 늦게 알게 돼요. 최소 건수를 붙이면 거짓 알람은 줄지만, 주문이 적은 시간의 진짜 장애를 놓칠 수 있어요. 그 시간에는 우리 서버 밖에 있는 도구가 1분마다 `/health`를 부르거나 시험용 주문을 보내서 확인하게 해요. 5%, 30초, 20건은 이 강의에서 고른 값이에요. 13강에서 새 버전을 되돌린 기준은 1%였어요. 되돌리기는 스크립트가 하지만 이 알람은 사람을 깨우기 때문에 더 높게 잡았어요. 우리 서비스의 숫자는 지난 2주의 지표에 규칙을 대 보고, 울렸을 때마다 사람이 할 일이 있었는지 세어서 정해요.

### 목표와 오류 예산 (18쪽)

"주문의 99.5%가 성공한다"처럼 어느 정도면 충분한지를 숫자로 정한 것을 서비스 목표(SLO)라고 해요. 한 달 주문이 10,000건이면 50건까지는 실패해도 목표 안이고, 이 50건을 오류 예산이라고 해요. 예산이 빠르게 줄면 바로 깨우고, 천천히 줄면 근무 시간에 봐요. 이렇게 줄어드는 속도로 만드는 알람을 [burn rate alert](https://sre.google/workbook/alerting-on-slos/)라고 불러요. 지표가 한 달쯤 쌓이기 전에는 목표를 정할 근거가 부족하고, 주문이 적으면 예산도 몇 건뿐이라 크게 흔들려요. 처음에는 실패한 비율과 p95 두 가지로 시작해도 돼요.

### 받는 사람을 정하고 알람 경로 확인하기 (19~24쪽)

| 급한 정도 | 고르는 기준 | 이 실습의 예 |
| --- | --- | --- |
| 지금 확인(`page`) | 고객이 지금 겪고 있고, 받은 사람이 바로 할 일이 있어요 | 주문의 5%가 실패, 지표가 끊김 |
| 근무 시간에 확인(`ticket`) | 내일 아침에 봐도 피해가 커지지 않아요 | 상품 목록의 p95가 1초를 넘음 |
| 보내지 않기 | 받아도 할 일이 없어요 | CPU 80% |

알람에는 고객에게 생긴 일, 숫자, 열어 볼 문서를 적어요. 장애 하나로 알람이 여러 개 올 때는 급한 알람이 울리는 동안 덜 급한 알람을 막아요. 데이터베이스를 멈췄을 때 3개 오던 알람이 `inhibit_rules`를 적은 뒤에 1개로 줄었어요. 서비스가 여러 개라면 `equal`에 서비스 이름 레이블을 적어서 같은 서비스의 알람끼리만 막아요.

알람이 오지 않는 경우도 미리 막아요. 앱이 멈춰서 지표가 끊기면 비율을 계산할 수 없어서, 울리던 알람이 고치지도 않았는데 "해결"로 바뀌어요. 지표가 없을 때 참이 되는 `absent` 규칙으로 막아요. Prometheus나 Alertmanager가 멈추면 늘 울리는 정기 신호(Heartbeat)가 끊긴 것으로 알아채요. 담당자의 휴대폰까지 닿는지는 시험 알람을 보내서 확인해요.

### 장애에 대응하고 기록하기 (25~30쪽)

장애 때 할 일을 순서대로 적어 둔 문서를 runbook이라고 해요. 팀에 알리고, 고객이 겪는 일을 확인하고, 방금 바꾼 것을 되돌리고, 회복을 확인한 다음에 원인을 찾아요. 원인을 몰라도 되돌리면 고객은 다시 주문할 수 있어요.

끝난 뒤에는 며칠 안에 기록(postmortem)을 남겨요. "kim이 실수로 멈췄다"라고 적으면 고칠 것이 보이지 않아요. "연습용과 운영용 명령이 같아서 확인 없이 멈췄다"라고 적으면 명령과 권한을 바꾸자는 할 일이 나와요. 다시 막을 일마다 담당과 기한을 적어요.

### 실무에서 쓰는 방식 (31~35쪽)

| 연습 코드 | 회사에서 더하는 것 | 없으면 생기는 일 | 직접 해 보기 |
| --- | --- | --- | --- |
| 같은 컴퓨터에 둔 Prometheus | 바깥에서 1분마다 보내는 확인 요청, 관리형 모니터링 | 서버가 꺼질 때 모니터링도 함께 꺼져요 | 5번에서 Alertmanager를 멈춰 봐요 |
| 손으로 고친 `alerts.yml` | 규칙을 Git에 두고 CI에서 `promtool test rules` | 기준을 고치다 거짓 알람이 돌아와요 | 7번에서 최소 건수를 지우고 테스트해요 |
| `inbox.py` 한 곳 | 당직 도구, 당직표, 답이 없을 때 넘길 다음 사람 | 담당자가 쉬는 날 아무도 몰라요 | runbook 맨 위에 두 번째 담당자를 적어요 |
| 최근 1분만 보는 규칙 | 최근 5분을 보는 식과 2~5분의 `for`, 또는 burn rate | 잠깐의 흔들림에 자주 깨요 | 4번의 규칙에서 `[1m]`을 `[5m]`으로 바꿔 봐요 |
| 오류와 응답 시간 | 비용, LLM 답의 품질 | 상태 코드가 200인 문제를 놓쳐요 | 내 서비스의 하루 토큰 비용 기준을 정해요 |

비용은 예산 알림([2강](../193-cloud-billing))으로 봐요. AWS는 청구 자료를 [하루에 한 번 이상 갱신](https://docs.aws.amazon.com/cost-management/latest/userguide/budgets-best-practices.html)하고 예산 알림도 그 자료를 보고 보내서, 갑자기 늘어난 비용은 하루쯤 늦게 알게 돼요. 요청 수나 토큰 수처럼 바로 모이는 지표를 함께 봐요. LLM을 쓰는 서비스라면 하루 토큰 비용, 거절하거나 중간에 잘린 답의 비율, 고객이 누른 "도움 안 됨"도 봐요. 이상한 답도 상태 코드는 200이라 오류율에는 나타나지 않아요. 클라우드에서는 CloudWatch 알람이나 Cloud Monitoring 알림 정책이 규칙을 맡고, SNS 주제나 알림 채널이 받는 사람을 맡아요. ECS와 Cloud Run은 요청 수와 응답 시간을 저절로 남기지만 주소별로 나누지는 않아요. 주문만 따로 보려면 앱이 지표를 직접 보내야 해요.

근거: [Prometheus의 알람 권장 사항](https://prometheus.io/docs/practices/alerting/), [SRE 워크북의 SLO 알람](https://sre.google/workbook/alerting-on-slos/), [SRE 책의 장애 기록](https://sre.google/sre-book/postmortem-culture/), [AWS Well-Architected의 알람별 대응 절차](https://docs.aws.amazon.com/wellarchitected/latest/operational-excellence-pillar/ops_event_response_process_per_alert.html). 이 강의에서는 burn rate 계산, 대시보드 만들기, 로그 검색, 서버 여러 대의 지표 저장은 다루지 않아요.

### 장단점

지표와 알람을 두면 고객이 문의하기 전에 장애를 알고, 되돌린 뒤 정말 나아졌는지 숫자로 확인할 수 있어요. 지표는 개수와 합계만 저장해서 로그보다 양이 적어요. 대신 어느 고객의 어떤 주문이 실패했는지는 알 수 없어서 로그를 함께 봐야 해요. 관리할 서버도 하나 늘고, 기준을 잘못 정하면 거짓 알람 때문에 진짜 알람까지 넘기게 돼요. 관리형 서비스를 쓰면 서버를 관리하지 않아도 되지만, 지표와 알람 수에 따라 요금이 나와요.

### 선택 기준

- 클라우드에 배포한 앱이 하나라면 CloudWatch나 Cloud Monitoring이 이미 모은 지표로 시작해요. 실패한 비율과 p95를 보고, 바깥에서 1분마다 확인 요청을 보내면 돼요.
- 주문이나 결제처럼 꼭 되어야 하는 기능이 있으면 앱에서 그 기능의 지표를 직접 남겨요.
- 서버가 여러 클라우드에 있거나 직접 운영하는 서버라면 Prometheus와 Alertmanager를 써요.
- 혼자 만든 연습용 서비스라면 바깥에서 `/health`를 확인하는 알람 하나와 예산 알림이면 충분해요. 새벽에 깨울 사람이 없는데 `page` 알람을 만들 필요는 없어요.

## 실습

완성한 코드는 [완성 파일](./project/)에 있어요. 먼저 직접 고쳐 보고 막힐 때만 열어 보세요. 아래 출력의 시각과 숫자는 실행할 때마다 조금씩 달라요.

### 1. 실습 앱을 켜고 주소마다 확인하기 (4쪽)

[시작 파일](./start/)을 받아 풀고 켜요. `customers`가 고객 역할로 1초에 상품 목록 두 번, 주문 두 번을 보내요.

```bash
mkdir -p ~/practice/cloud-alarms
unzip -o ~/Downloads/235-cloud-alarms-start.zip -d ~/practice/cloud-alarms
cd ~/practice/cloud-alarms
docker compose up -d --build
bash check.sh
```

Git Bash에 `unzip`이 없으면 둘째 줄 대신 `/c/Windows/System32/tar.exe -xf ~/Downloads/235-cloud-alarms-start.zip -C ~/practice/cloud-alarms`를 실행해요. 이제 데이터베이스를 멈췄을 때와 배포하다가 컬럼 이름이 바뀌었을 때를 차례로 만들고, 결과를 핵심 개념의 첫 표와 비교해요. 마지막 줄로 컬럼 이름을 꼭 되돌려요. `000`이 나오면 앱이 켜지는 중이니 5초 뒤에 다시 확인하고, 데이터베이스를 켠 뒤에는 앱이 다시 연결할 때까지 20초쯤 기다려요.

```bash
docker compose stop db
bash check.sh
docker compose start db
sleep 20
docker compose exec db psql -U postgres -d shop_demo -c "ALTER TABLE orders RENAME COLUMN qty TO quantity"
bash check.sh
docker compose exec db psql -U postgres -d shop_demo -c "ALTER TABLE orders RENAME COLUMN quantity TO qty"
```

### 2. 지표 남기기 (7~12쪽)

완성 파일의 [metrics.py](./project/metrics.py)를 복사하고 `uv add prometheus-client`로 패키지를 추가해요. `metrics.py`에는 지표 세 개와 미들웨어 하나가 들어 있어요. `main.py`의 import에 `from prometheus_client import start_http_server`와 `from metrics import watch`를 추가하고, `open_pool`과 그 아래를 바꿔요.

```python
async def open_pool(app):
    pool.open()
    server, thread = start_http_server(9100)
    yield
    server.shutdown()
    thread.join()
    pool.close()


app = FastAPI(lifespan=open_pool)
watch(app, pool)
```

다시 켜고 지표를 직접 읽어 봐요. 9100번은 `compose.yaml`의 `ports`에 적지 않아서 브라우저로는 열 수 없어요.

```bash
docker compose up -d --build
docker compose exec prometheus wget -qO- http://app:9100/metrics
```

1분쯤 뒤 브라우저에서 `http://localhost:9090`을 열고 아래 식을 하나씩 붙여 넣어요. 첫째는 실패한 주문의 비율, 둘째는 주소별 p95예요. 실패가 없으니 비율은 0이에요.

```
sum(rate(shop_requests_total{path="/orders", result="5xx"}[1m])) / sum(rate(shop_requests_total{path="/orders"}[1m]))
histogram_quantile(0.95, sum by (path, le) (rate(shop_request_seconds_bucket[1m])))
```

### 3. 첫 알람 받기 (13쪽)

`monitoring/alerts.yml`을 아래처럼 바꾸고, 문법을 확인한 뒤 Prometheus를 다시 켜요.

```yaml
groups:
  - name: shop
    rules:
      - alert: OrdersFailing
        expr: |
          sum(rate(shop_requests_total{path="/orders", result="5xx"}[1m]))
            / sum(rate(shop_requests_total{path="/orders"}[1m])) > 0.05
        annotations:
          summary: 주문의 {{ $value | humanizePercentage }}가 실패하고 있어요
```

```bash
docker compose exec prometheus promtool check rules /etc/prometheus/alerts.yml
docker compose restart prometheus
```

두 번째 터미널을 열어 같은 폴더에서 `docker compose logs -f inbox --no-log-prefix`로 담당자 화면을 켜 둬요. 첫 번째 터미널에서는 데이터베이스를 멈춰요. 알람이 오면 `docker compose start db`로 다시 켜고 해결 알람을 기다려요.

```
14:19:34 [울림] 급한 정도 없음 | OrdersFailing | 주문의 6.337%가 실패하고 있어요
14:20:34 [해결] 급한 정도 없음 | OrdersFailing
```

데이터베이스를 14:19:20에 멈췄어요. 급한 정도는 5번에서 정해요.

### 4. 새벽의 거짓 알람 없애기 (14~16쪽)

`customers`를 멈추고 1분 뒤에 주문을 네 번 보내요. 네 번째만 데이터베이스가 멈춘 사이에 보내요.

```bash
docker compose stop customers
sleep 70
order() { curl -s -o /dev/null -w "%{http_code}\n" localhost:8000/orders --json '{"product_id": 1}'; }
order; order; order
docker compose stop db
order
docker compose start db
```

```
201
201
201
500
14:22:04 [울림] 급한 정도 없음 | OrdersFailing | 주문의 25%가 실패하고 있어요
14:22:54 [해결] 급한 정도 없음 | OrdersFailing
```

식의 끝에 최소 건수를 붙이고 `for`를 추가해요.

```yaml
            / sum(rate(shop_requests_total{path="/orders"}[1m])) > 0.05
          and sum(increase(shop_requests_total{path="/orders"}[1m])) >= 20
        for: 30s
```

`docker compose restart prometheus`를 실행하고 `sleep 70`부터 다시 해 봐요. 이번에는 1분을 더 기다려도 알람이 오지 않아요. `and` 줄을 지우고 `for`만 남기면 다시 울려요. 끝나면 `docker compose start customers`로 다시 켜요.

### 5. 급한 정도와 알람 경로 (19~24쪽)

완성 파일의 `monitoring/alerts.yml`과 `monitoring/alertmanager.yml`을 복사해요. 규칙마다 `severity`와 `runbook`이 있고, `PagesSlow`, `MetricsMissing`, `Heartbeat` 규칙이 새로 있어요. `alertmanager.yml`에는 정기 신호를 받을 곳과 `inhibit_rules`가 있어요.

```bash
docker compose restart prometheus alertmanager
docker compose stop app
```

`[울림] 지금 확인 | MetricsMissing | 쇼핑몰의 지표가 들어오지 않아요`가 나와요. `docker compose start app`으로 다시 켠 다음, 시험 알람을 보내요.

```bash
docker compose exec alertmanager amtool alert add TestAlarm severity=page --annotation='summary="시험이에요. 보이면 답해 주세요"' --alertmanager.url=http://localhost:9093
```

담당자 화면에 `[울림] 지금 확인 | TestAlarm`이 나와요. 이번에는 `docker compose stop alertmanager`로 알람을 보내는 쪽을 멈춰요. 1분쯤 지나면 정기 신호가 끊겼다고 나와요. 확인한 뒤 `docker compose start alertmanager`로 다시 켜요.

### 6. runbook을 쓰고 장애 연습하기 (25~28쪽)

`runbook.md`의 빈 곳을 채워요. 누가 맡는지, 알람마다 무엇을 보고 어떤 명령을 칠지 적어요. 다 적었으면 완성 파일의 `runbook.md`와 비교해요. 그다음 옆 사람에게 부탁해서 아래 둘 가운데 하나를 몰래 실행하게 하고, 내가 쓴 문서만 보고 복구해요. 혼자라면 하나씩 차례로 해요.

```bash
docker compose stop db
```

```bash
SHOW_SOLD=1 docker compose up -d app
```

첫째 명령은 데이터베이스를 멈추고, 둘째 명령은 상품 옆에 판매량을 보여 주는 기능을 켜요. 컴퓨터마다 결과가 달라지지 않게 집계 쿼리 대신 1.5초 기다리는 쿼리를 넣었어요. 알람이 온 뒤 Prometheus에서 `shop_db_connections_used`와 `rate(process_cpu_seconds_total{job="shop"}[1m])`을 조회해서, 연결은 최댓값 5개에 가까운데 CPU는 몇 %뿐인지 봐요.

### 7. 기록하고 규칙 테스트하기 (29~30, 35쪽)

`postmortem.md`에 담당자 화면의 시각과 내가 친 명령을 옮기고, 다시 막을 일을 담당, 기한과 함께 적어요. 원인 절에 사람 이름을 적었다면, 그 실수를 막지 못한 명령이나 권한으로 고쳐 적어요. 규칙을 고칠 때마다 장애를 낼 수는 없으니 테스트로 확인해요. [alerts_test.yml](./project/monitoring/alerts_test.yml)에는 새벽 주문 4건과 낮의 장애가 숫자로 적혀 있어요.

```bash
docker compose exec -w /etc/prometheus prometheus promtool test rules alerts_test.yml
```

`alerts.yml`에서 최소 건수 줄을 지우고 다시 실행하면 새벽 테스트가 `FAILED`로 바뀌어요. 되돌린 뒤 `docker compose down -v`로 실습을 끝내요.

### 8. 클라우드 명령 (32~33쪽)

`cloud` 폴더의 파일은 실습에서 만든 규칙을 AWS와 GCP의 모양으로 옮긴 거예요. AWS 명령은 [3강](../194-cloud-vm)에서 만든 `lab` 프로필로 흉내 AWS에 쳐 볼 수 있어요. 흉내 AWS는 규칙을 저장하기만 하고 지표를 계산하거나 메일을 보내지는 않아요.

```bash
docker compose -f cloud/compose.yaml up -d
export AWS_PROFILE=lab
TOPIC=$(aws sns create-topic --name shop-oncall --query TopicArn --output text)
aws sns subscribe --topic-arn "$TOPIC" --protocol email --notification-endpoint oncall@example.com
aws cloudwatch put-metric-alarm --alarm-name shop-failing --alarm-description 'runbook.md의 "주문이 실패할 때"' --metrics file://cloud/shop-alarm.json --comparison-operator GreaterThanThreshold --threshold 5 --evaluation-periods 3 --datapoints-to-alarm 2 --treat-missing-data notBreaching --alarm-actions "$TOPIC"
aws cloudwatch set-alarm-state --alarm-name shop-failing --state-value ALARM --state-reason "알람 경로 시험"
aws cloudwatch describe-alarms --query 'MetricAlarms[].[AlarmName,StateValue,StateReason]' --output table
```

```
---------------------------------------------
|              DescribeAlarms               |
+---------------+--------+------------------+
|  shop-failing |  ALARM |  알람 경로 시험  |
+---------------+--------+------------------+
```

끝나면 `docker compose -f cloud/compose.yaml down`으로 꺼요. 진짜 계정에서는 SNS가 보낸 확인 메일의 링크를 눌러야 알람이 와요. GCP에서는 `gcloud monitoring policies create --policy-from-file=cloud/shop-policy.yaml --notification-channels=채널_이름`을 써요. 이 명령은 읽기만 해요.

### 변형: 주문이 한 건도 들어오지 않을 때

주문 버튼이 고장 나면 실패한 주문도 없어서 지금까지 만든 알람은 하나도 울리지 않아요. "평소에는 주문이 있는 시간인데 10분 동안 0건"일 때 울리는 규칙을 만들어 보세요. 새벽에도 울려도 되는지, 지금 확인할 알람인지 근무 시간에 볼 알람인지 정하고, `docker compose stop customers`로 확인해요. `increase`와 `for`를 쓰면 돼요.

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `bash check.sh` | 고객이 쓰는 주소의 상태 코드 보기 |
| `docker compose exec prometheus promtool check rules /etc/prometheus/alerts.yml` | 알람 규칙의 문법 확인 |
| `docker compose exec -w /etc/prometheus prometheus promtool test rules alerts_test.yml` | 알람 규칙 테스트 |
| `docker compose exec alertmanager amtool alert add TestAlarm severity=page` | 시험 알람 보내기 |
| `aws cloudwatch put-metric-alarm` | CloudWatch 알람 만들기 |
| `gcloud monitoring policies create` | Cloud Monitoring 알림 정책 만들기 |

## 문제 해결

| 증상 | 원인 | 해결 |
| --- | --- | --- |
| 규칙을 고쳤는데 그대로예요 | Prometheus가 예전 규칙을 쓰고 있어요 | `docker compose restart prometheus` |
| 조회 결과가 비어 있어요 | 켠 지 얼마 안 됐거나 레이블 이름이 틀렸어요 | 10초 뒤에 나누는 쪽의 식만 따로 조회해요 |
| 첫 실패가 세어지지 않아요 | `5xx` 줄이 실패한 뒤에 생겼어요 | `watch`처럼 레이블을 먼저 만들어요 |
| 고쳤는데 해결 알람이 안 와요 | 실패한 주문이 최근 1분 안에 남아 있어요 | `check.sh`로 먼저 확인하고 1분쯤 기다려요 |
| `Bind for 127.0.0.1:8000 failed` | 앞 강의의 서버가 켜져 있어요 | 그 폴더에서 `docker compose down` |
| 서버를 여러 프로세스로 켜니 숫자가 줄었다 늘어요 | 프로세스마다 따로 세요 | 프로세스는 하나로 두고 컨테이너를 늘리거나 [여러 프로세스 설정](https://prometheus.github.io/client_python/multiprocess/)을 써요 |

## 강사용

<details>
<summary>파일 구조, 확인한 것, 출처</summary>

```bash
python3 tools/demo.py
node tools/shots.js
python3 tools/gen.py slides && python3 tools/practice.py
node ../tools/build_player.js slides cloud-alarms-slides.html
```

- `demo.py`는 `start`를 임시 폴더에 옮겨 실습을 차례로 실행하고 출력을 `tools/out`에 저장해요. 전부 돌리면 50분쯤 걸려요. 시간은 세 번 쟀고 세 번의 값은 `out/res.json`에 있어요. Prometheus를 멈췄을 때 정기 신호가 끊기는 시간만 한 번 쟀어요.
- 버전: Python 3.15.3, FastAPI 0.170.8, prometheus-client 0.27.0, Prometheus 3.17.0, Alertmanager 0.35.1, PostgreSQL 18. 2026년 12월 31일에 코어 네 개짜리 Linux에서 실행했어요. Mac과 Windows에서는 실행해 보지 못했어요.
- `aws` 명령은 AWS CLI 2.44.11로 `motoserver/moto`에 쳤어요. Moto는 계산식을 평가하지 않아서 `shop-alarm.json`의 결과는 진짜 계정에서 확인해야 해요. `shop-policy.yaml`은 PromQL 문법만 `promtool`로 확인했고, 진짜 프로젝트에는 만들지 않았어요.
- 아래 문서는 모두 2026년 12월 31일에 읽었어요. 읽는 도구가 저장해 둔 사본도 있어서, 일부는 11월 하순에서 12월 사이의 내용이에요.
  - 기준과 대응: [SRE 워크북, SLO로 알람 만들기](https://sre.google/workbook/alerting-on-slos/), [SRE 책, 모니터링](https://sre.google/sre-book/monitoring-distributed-systems/), [SLO](https://sre.google/sre-book/service-level-objectives/), [장애 기록](https://sre.google/sre-book/postmortem-culture/), [상태 확인 구현하기](https://builder.aws.com/content/3Ev53O39izHCtWLzp4XU6t8PC1O/implementing-health-checks), Well-Architected의 [이벤트 대응](https://docs.aws.amazon.com/wellarchitected/latest/operational-excellence-pillar/responding-to-events.html)과 [runbook](https://docs.aws.amazon.com/wellarchitected/2025-02-25/framework/ops_ready_to_support_use_runbooks.html)
  - Prometheus: [알람 규칙](https://prometheus.io/docs/prometheus/latest/configuration/alerting_rules/), [Alertmanager 설정](https://prometheus.io/docs/alerting/latest/configuration/), [히스토그램](https://prometheus.io/docs/practices/histograms/), [파이썬 클라이언트](https://prometheus.github.io/client_python/instrumenting/)
  - AWS: [put-metric-alarm](https://docs.aws.amazon.com/cli/latest/reference/cloudwatch/put-metric-alarm.html), [set-alarm-state](https://docs.aws.amazon.com/cli/latest/reference/cloudwatch/set-alarm-state.html), [알람 평가](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/alarm-evaluation.html), [지표 계산식](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/using-metric-math.html), [로드 밸런서 지표](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/load-balancer-cloudwatch-metrics.html)
  - GCP: [policies create](https://docs.cloud.google.com/sdk/gcloud/reference/monitoring/policies/create), [알림 정책의 필드](https://docs.cloud.google.com/monitoring/api/ref_v3/rest/v3/projects.alertPolicies), [PromQL](https://docs.cloud.google.com/monitoring/promql), [Cloud Run 모니터링](https://docs.cloud.google.com/run/docs/monitoring), [알림 채널](https://docs.cloud.google.com/sdk/gcloud/reference/beta/monitoring/channels/create)

</details>

---

<!-- curriculum:nav -->

[← 이전: AWS와 GCP 13강 · 조금씩 배포하고 되돌리기](../234-cloud-rollout) · [커리큘럼](../README.md) · [다음: 풀스택 코드 구조 1강 · 규칙을 웹에서 떼어 내기 →](../219-fastapi-layers)

<!-- /curriculum:nav -->
