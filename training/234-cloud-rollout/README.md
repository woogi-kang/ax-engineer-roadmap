# AWS와 GCP 13강 · 조금씩 배포하고 되돌리기

> 새 버전 v2를 배포하자 가위를 주문한 고객이 모두 오류를 받았고, 되돌리려고 보니 이전 이미지의 이름이 남아 있지 않았어요. nginx로 요청을 5%만 새 버전에 보내고, 미리 적어 둔 기준을 넘으면 스크립트가 0%로 되돌리게 만들어요. 데이터베이스는 이미지처럼 되돌릴 수 없으니, 테이블은 여러 단계로 나눠서 바꿔 봐요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/234-cloud-rollout/cloud-rollout-slides.html) · [PDF 받기](https://axroadmap.com/decks/234-cloud-rollout/cloud-rollout-slides.pdf) | [AWS와 GCP 12강 · 어느 클라우드를 고를까요](../203-cloud-choose) | [AWS와 GCP 14강 · 지표와 알람, 장애 대응](../235-cloud-alarms) |

<!-- /curriculum:top -->

## 학습 목표

- 이미지마다 다른 태그를 붙여 되돌릴 버전을 남겨요.
- 새 버전에 요청을 5%만 보내고, 두 버전의 오류율과 p95를 나눠서 세요.
- 되돌리는 기준을 배포하기 전에 파일에 적고, 기준에 따라 비율을 올리거나 되돌리는 스크립트를 완성해요.
- 요청이 적으면 5%로 판단하기 어려운 이유를 숫자로 설명해요.
- 열 이름을 더하기, 옮기기, 지우기로 나눠 바꿔서 이전 버전으로 되돌릴 수 있게 해요.
- 서비스의 크기를 보고 다섯 가지 배포 방법 가운데 하나를 골라요.

## 시작하기 전에

| 할 일 | 강의 |
| --- | :---: |
| `docker compose`, nginx의 `proxy_pass`와 `reload` | [Docker 2강](../30-docker-image), [3강](../31-nginx-basics) |
| 앱을 이미지로 묶고 클라우드에 배포하기 | [5강](../196-cloud-dockerfile), [6강](../197-cloud-deploy) |
| 커밋 번호 태그로 이전 이미지 실행하기 | [FastAPI 23강](../217-fastapi-ci) |

Docker를 켜 두고 18200번과 18201번 포트를 써요. 클라우드 계정과 카드는 필요 없어요. Cloud Run과 ECS 명령은 읽기만 해요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | :---: | --- |
| 들어가기 | 1~2 | 표지, 오늘의 순서 |
| 1 · 되돌릴 이미지에 이름 붙이기 | 3~6 | 실패한 주문, 사라진 `latest`, 버전 태그, 실습 구조 |
| 2 · 요청 5%만 새 버전으로 보내기 | 7~11 | `split.conf`, 직접 시험, 버전별 오류율, 한 번에 배포했을 때와 비교, `reload` |
| 3 · 기준을 정하고 스크립트에 맡기기 | 12~17 | `rules.json`, `judge`, 자동으로 되돌리기, 100%까지 올리기, 되돌린 뒤 할 일 |
| 4 · 요청이 적은 서비스 | 18~20 | 2건만 본 배포, 오류를 못 볼 확률, 다른 확인 방법 |
| 5 · 되돌아가지 않는 데이터베이스 | 21~26 | 열 이름을 바꾼 뒤의 오류, 더하기, 두 열에 저장, 옮기기, 지우기 |
| 6 · 실무에서 쓰는 방식 | 27~32 | 다섯 가지 방법, Cloud Run, ECS, Express Mode, 회사에서 더하는 것, 필요 없는 경우 |
| 정리 | 33~35 | 막힐 때 보는 표, 언제 쓰나요, 한 장 요약 |

## 핵심 개념

### 가위를 주문하면 오류가 난 v2 (3~4쪽)

쇼핑몰 "우리 문구"에 상품별 할인을 추가한 v2를 배포했어요. 개발자는 노트를 주문해 보고 할인된 금액이 맞는 것을 확인했어요. 그런데 할인율을 적은 딕셔너리에 가위가 빠져 있어서, 가위를 주문한 고객은 모두 500 오류를 받았어요. 네 상품을 고르게 주문하는 요청을 20초 동안 보냈더니 주문 500건 가운데 122건이 실패했어요.

되돌리는 일도 쉽지 않았어요. 이미지를 만들 때 태그를 적지 않아서 v1과 v2 모두 이름이 `latest`였어요. v2를 만들자 `latest`는 새 이미지를 가리키게 됐고, 이전 이미지는 목록에서 사라졌어요. v1의 코드를 찾아 이미지를 다시 만드는 동안 고객의 주문은 계속 실패했어요.

### 배우는 내용 (6쪽)

카나리 배포는 새 버전을 요청의 일부에만 먼저 보내고, 문제가 없으면 비율을 올리는 배포 방법이에요. 실습에서는 같은 앱을 이전 버전(`stable`)과 새 버전(`canary`) 두 개로 실행하고 nginx가 요청을 나눠요.

```mermaid
flowchart TB
    U["고객 요청"] --> N["nginx<br/>비율대로 나누기"]:::hot
    N -->|"95%"| S["stable<br/>이전 버전"]
    N -->|"5%"| C["canary<br/>새 버전"]
    S --> R["rollout.py<br/>기록을 기준과 비교"]
    C --> R
    R -->|"기준 안"| G["25%, 100%로<br/>올리기"]
    R -->|"기준 초과"| B["0%로<br/>되돌리기"]
```

`rollout.py`는 nginx가 남긴 요청 기록에서 두 버전의 결과를 읽어요. 두 버전이 데이터베이스 하나를 함께 쓰기 때문에, 테이블을 바꿀 때는 따로 순서를 정해야 해요.

### 필요한 이유 (10쪽)

오류가 있는 같은 v2를 두 가지 방법으로 배포하고, 1분 동안 실패한 주문을 셌어요. 주문은 1분에 1,500건이에요. 세 번 실행한 가운데 값이에요.

| 배포 방법 | 실패한 주문 | 세 번의 범위 |
| --- | ---: | ---: |
| 모두에게 한 번에 | 373건 | 372~378건 |
| 5%부터 보내고 기준을 넘으면 되돌리기 | 3건 | 3~4건 |

한 번에 배포하면 사람이 알아채고 되돌릴 때까지 실패가 계속 늘어요. 조금씩 배포해도 처음 몇 건은 실패해요. 오류를 봐야 되돌릴 수 있기 때문이에요.

### 요청을 나누고 버전별로 세기 (7~11쪽)

`split_clients`는 요청을 비율대로 나누는 nginx 설정이에요. nginx가 요청마다 새로 만드는 `$request_id`로 5%를 고르고, 고른 버전의 이름을 `$target`에 담아요.

```nginx
split_clients $request_id $target {
    5%  canary;
    *    stable;
}
```

nginx는 `$target`에 적힌 서버로 요청을 넘기고 같은 값을 기록에도 남겨요. `shop.conf`의 `resolve`는 컨테이너의 주소를 1초마다 다시 찾게 하는 설정이에요. 이 설정이 없으면 새 버전의 컨테이너가 꺼졌을 때 nginx가 설정을 다시 읽지 못해서 0%로 되돌릴 수 없어요. 배포하는 도중에 새 버전의 컨테이너를 강제로 꺼 봤더니 스크립트가 0%로 되돌렸고, 그 뒤의 주문 250건은 모두 성공했어요.

5%로 1,000건을 보냈을 때 두 버전을 합친 오류율은 0.6%였지만, 새 버전만 세면 12.2%였어요. 같은 시간에 이전 버전은 한 건도 실패하지 않았으니 새 버전에서 생긴 오류예요. 속도는 p95로 비교해요. 요청 100건을 빠른 순서로 세웠을 때 95번째 요청이 걸린 시간이에요.

비율을 바꾼 뒤에는 `nginx -s reload`로 설정을 다시 읽게 해요. 이전 설정으로 일하던 프로세스는 처리하던 요청을 끝내고 종료돼요. 1초에 50건씩 요청을 보내면서 30초 동안 20번 `reload`해도 실패한 요청이 없었어요. 컨테이너를 한 번 다시 시작했을 때는 1,500건 가운데 17건이 실패했어요.

### 기준을 먼저 적고 스크립트에 맡기기 (12~17쪽)

되돌리는 기준은 배포하기 전에 `rules.json`에 적어요. 오류가 난 뒤에 정하면 원인을 조금 더 찾아보자며 결정을 미루기 쉬워요.

- **되돌리기**: 오류가 3건 이상이고 오류율이 1%를 넘으면 시간이 남았어도 바로 0%로 바꿔요.
- **통과**: 정한 시간을 모두 지켜보고, 새 버전이 요청을 60건 이상 받았고, 오류율과 p95가 기준 안이면 다음 비율로 올려요.
- **요청 부족**: 시간이 끝났는데 60건보다 적으면 통과시키지 않고 0%로 되돌려요.

100%를 통과하면 `stable`도 새 버전으로 바꿔요. 이전 버전을 100% 단계가 끝날 때까지 실행해 두기 때문에 그 전에는 언제든 되돌릴 수 있어요. v3를 배포하는 동안 보낸 요청 10,000건은 한 건도 실패하지 않았어요. 되돌린 뒤에는 오류가 멈췄는지, 틀린 값이 저장되지 않았는지 확인하고, 실패한 주문의 수와 시간을 고객 문의 담당자에게 전해요.

### 요청이 적을 때 (18~20쪽)

1초에 두 건이 오는 서비스에서는 40초 동안 새 버전이 2건만 받았어요. 두 건 가운데 한 건만 실패해도 오류율이 50%가 되고, 우연히 모두 성공하면 0%가 돼요. 오류가 있는 버전에서 오류를 한 건도 못 볼 확률은 (1 - 오류율)을 요청 수만큼 곱한 값이에요.

| 새 버전의 실제 오류율 | 요청 2건 | 요청 60건 | 요청 300건 |
| --- | ---: | ---: | ---: |
| 12.5% (v2) | 76.6% | 0.0% | 0.0% |
| 1% | 98.0% | 54.7% | 4.9% |

하루에 1,000건이 오는 서비스라면 5%로 100건을 보는 데 이틀이 걸려요. 이럴 때는 새 버전을 따로 실행해 주요 기능을 직접 확인한 뒤 한 번에 전환하고, 이전 버전을 잠시 남겨 두는 방법이 나아요.

### 데이터베이스는 단계를 나눠 바꾸기 (21~26쪽)

이미지를 되돌려도 테이블은 되돌아가지 않아요. 열 이름을 `unit_price`에서 `paid_price`로 한 번에 바꾸면, 이전 이름을 쓰는 버전의 주문이 모두 실패해요. 두 버전이 모두 동작하는 상태를 거치도록 나눠서 바꿔요. 이 순서를 expand and contract라고 해요.

| 순서 | 테이블 변경 | 실행하는 버전 | 되돌릴 수 있는 버전 |
| --- | --- | --- | --- |
| 더하기 | `paid_price` 추가 | v3 | v3 |
| 둘 다 저장 | 없음 | v4 | v3 |
| 옮기기 | 이전 주문의 값 채우기, `unit_price`에 빈 값 허용 | v4 | v3 |
| 새 열만 저장 | 없음 | v5 | v4 |
| 지우기 | `unit_price` 삭제 | v5 | 없음 |

### 실무에서 쓰는 방식 (27~32쪽)

| 실습 코드 | 회사에서 더하는 것 | 없으면 생기는 일 | 직접 해 보기 |
| --- | --- | --- | --- |
| 태그 `v1`, `v2` | 커밋 번호 태그, 저장소의 태그 덮어쓰기 금지 | 같은 태그의 내용이 바뀌어 다른 코드로 되돌아가요 | 실습 폴더를 `git init`으로 커밋한 뒤 `docker build -t shop-rollout:$(git rev-parse --short HEAD) app` |
| 5xx와 p95만 비교 | 주문 수, 결제 성공률, 평균 금액도 버전별로 비교 | 금액이 틀려도 201이라 통과해요 | 할인율을 90으로 잘못 적은 버전을 배포해 보기 |
| 요청마다 무작위로 나누기 | 회원 번호처럼 고정된 값으로 나눠 버전 고정 | 한 고객이 두 화면을 오가요 | `$request_id`를 `$remote_addr`(고객의 IP)로 바꾸고 모두 한 버전으로 가는지 보기 |
| 내 컴퓨터의 `rollout.py` | 배포 서비스와 알람, 되돌렸을 때 팀에 알림 | 노트북이 꺼지면 비율이 5%에 남아요 | 배포하는 도중에 터미널 창을 닫고 `split.conf` 확인하기 |
| `UPDATE` 한 번 | 주문 번호를 나눠 조금씩 옮기기 | 주문이 많으면 고치는 동안 그 주문들이 잠겨요 | `WHERE`에 `id` 범위를 더해 두 번에 나누기 |

클라우드에서는 로드 밸런서가 요청을 나누고 배포 서비스가 비율을 바꿔요. 아래 명령은 읽기만 해요. 첫 네 줄은 GCP Cloud Run에서 새 버전을 0%로 배포하고, 5%와 100%로 올리고, 이전 버전으로 되돌려요. 그 아래는 AWS ECS의 배포 설정에 비율과 알람을 적고, 진행 중인 배포를 사람이 멈추고 되돌리는 명령이에요.

```bash
gcloud run deploy shop-api --region asia-northeast3 --image 이미지_주소:커밋번호 --no-traffic --tag v2
gcloud run services update-traffic shop-api --region asia-northeast3 --to-tags v2=5
gcloud run services update-traffic shop-api --region asia-northeast3 --to-latest
gcloud run services update-traffic shop-api --region asia-northeast3 --to-revisions shop-api-00012-abc=100
aws ecs update-service --cluster shop --service shop-api --task-definition shop-api:12 \
  --deployment-configuration '{"strategy": "CANARY", "canaryConfiguration": {"canaryPercent": 5.0, "canaryBakeTimeInMinutes": 10}, "bakeTimeInMinutes": 10, "alarms": {"alarmNames": ["shop-api-5xx"], "enable": true, "rollback": true}}'
aws ecs stop-service-deployment --service-deployment-arn 배포_ARN --stop-type ROLLBACK
```

Cloud Run은 비율을 한 번 나누면 다음 배포도 그 비율을 따라서, 끝나면 `--to-latest`를 실행해야 해요. 오류율을 보고 되돌리는 일은 스크립트나 배포 도구에 맡겨요. ECS는 CloudWatch 알람이 울리면 스스로 되돌려요. 이 알람은 새 버전이 받은 요청만 세게 만들어요. 로드 밸런서 전체를 세면 5%에서 난 오류가 작은 오류율로 묻혀요. ECS Express Mode는 카나리가 기본이에요. 5%를 보내고 3분 뒤에 100%로 바꾼 다음 3분을 더 지켜봐요. 4xx와 5xx를 더한 오류율이 1%를 넘은 측정이 3분 안에 두 번 나오면 되돌려요. 로그인 실패 같은 4xx가 평소에 많은 서비스라면 새 버전에 문제가 없어도 되돌아갈 수 있으니, 평소의 4xx 비율부터 확인해요. 배포 회로 차단기는 차례로 바꾸는 배포에서 새 컨테이너가 계속 켜지지 않거나 상태 확인에 실패하면 배포를 멈추는 설정이에요. v2는 켜지고 상태 확인도 통과하니, 주문의 오류는 CloudWatch 알람으로 찾아요.

- 근거: AWS의 [되돌릴 계획 세우기](https://docs.aws.amazon.com/wellarchitected/latest/operational-excellence-pillar/ops_mit_deploy_risks_plan_for_unsucessful_changes.html), [ECS 카나리 배포](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/canary-deployment.html), [Express Mode 업데이트](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/express-service-update-full.html), GCP의 [Cloud Run 비율 나누기와 되돌리기](https://docs.cloud.google.com/run/docs/rollouts-rollbacks-traffic-migration), 구글 SRE 워크북의 [카나리 배포](https://sre.google/workbook/canarying-releases/).
- 이 강의에서 다루지 않은 것: 고객마다 버전을 고정하는 설정, 알람 만들기, 배포 서비스(CodePipeline, Cloud Deploy) 설정, 여러 리전에 나눠 배포하기.

### 장단점 (27, 32쪽)

| 방법 | 되돌리기 | 단점 | 고르는 경우 |
| --- | --- | --- | --- |
| 한 번에 바꾸기 | 이전 이미지로 다시 배포해요 | 바꾸는 동안 멈추고, 문제를 모든 고객이 겪어요 | 사내 도구처럼 잠깐 멈춰도 될 때 |
| 차례로 바꾸기(rolling) | 이전 버전으로 다시 차례로 바꿔요 | 되돌리는 데도 배포만큼 시간이 걸려요 | 서버가 여러 대인 보통 서비스 |
| 두 벌 두기(blue/green) | 남겨 둔 이전 서버로 전환해요 | 전환할 때 서버가 두 배로 필요해요 | 요청이 적지만 멈추면 안 될 때 |
| 조금씩(canary) | 비율을 0으로 바꿔요 | 두 버전의 숫자를 나눠 봐야 해요 | 요청이 많고 오류 한 건의 손해가 클 때 |
| 기능 스위치(feature flag) | 설정값으로 기능을 꺼요 | 켰을 때와 껐을 때를 모두 시험하고, 다 쓰면 지워야 해요 | 배포와 기능 공개를 나눌 때 |

### 선택 기준 (20, 32쪽)

- 어떤 방법을 쓰든 버전 태그와 되돌리는 명령은 먼저 갖추고, 테이블은 더하기, 옮기기, 지우기로 나눠 바꿔요.
- 5%로도 30분 안에 100건 넘게 볼 수 있으면 카나리를 시작해요. 이 숫자는 이 강의에서 고른 기준이에요. 단계마다 볼 시간은 AWS 문서가 권하는 10~30분에서 시작해요.
- 그보다 요청이 적으면 두 벌 두기를 써요. 전환하기 전에 상품 네 개를 모두 주문해 보는 것처럼 주요 기능을 직접 확인해요.

## 실습

완성한 코드는 [완성 파일](./project/)에 있어요. 먼저 직접 고쳐 보고 막힐 때만 열어 보세요. 요청을 무작위로 나누기 때문에 건수와 오류율은 실행할 때마다 달라요.

### 1. 시작 파일 준비하기 (5~6쪽)

[시작 파일](./start/)을 새 폴더에 풀어요. `unzip`이 없는 Windows Git Bash에서는 둘째 줄을 `/c/Windows/System32/tar.exe -xf ~/Downloads/234-cloud-rollout-start.zip -C ~/practice/cloud-rollout`으로 바꿔요.

```bash
mkdir -p ~/practice/cloud-rollout
unzip -o ~/Downloads/234-cloud-rollout-start.zip -d ~/practice/cloud-rollout
cd ~/practice/cloud-rollout
cp .env.example .env
docker build -t shop-rollout:v1 --build-arg VERSION=v1 app
docker compose up -d --wait
curl localhost:18200
```

`{"version":"v1"}`이 나오면 준비가 끝났어요. `.env`의 `STABLE`과 `CANARY`에는 두 컨테이너가 쓸 이미지 태그를 적어요. 지금은 둘 다 `v1`이고 요청은 모두 `stable`로 가요. `--wait`는 컨테이너가 `/health`에 200으로 응답할 때까지 기다려요. 요청을 보내기 전에 데이터베이스 연결까지 한 번 확인하려고 `/health`를 적었어요. 클라우드의 로드 밸런서에는 [6강](../197-cloud-deploy)처럼 `/`를 적어요.

### 2. 할인을 추가한 v2 만들기 (3, 5, 8쪽)

`app/main.py`에서 `app = FastAPI(lifespan=open_pool)` 아래에 첫 줄을 추가하고, `price = product["price"]`를 둘째 줄로 바꿔요. 4번 상품인 가위는 일부러 빠뜨려요.

```python
DISCOUNTS = {1: 10, 2: 0, 3: 20}
        price = product["price"] * (100 - DISCOUNTS[order.product_id]) // 100
```

새 태그로 이미지를 만들고, `.env`의 둘째 줄을 `CANARY=v2`로 고친 다음 `canary`만 새로 실행해요. 18201번 포트는 nginx를 거치지 않고 `canary`로 바로 연결돼요.

```bash
docker build -t shop-rollout:v2 --build-arg VERSION=v2 app
docker compose up -d --wait canary
curl localhost:18201
curl localhost:18201/orders --json '{"product_id": 1, "qty": 2}'
```

`"total":8100`이 나와요. 4,500원짜리 노트 두 권을 10% 할인한 금액이라 v2가 잘 동작하는 것처럼 보여요.

### 3. 모두에게 보내고, 5%만 보내기 (3, 7, 9쪽)

`door/split.conf`에서 `*    stable;` 위에 `100%  canary;`를 한 줄 추가해 모든 요청을 새 버전으로 보내요. `reload`는 고친 설정을 nginx가 다시 읽게 해요. `traffic.py`는 고객 대신 1초에 50번씩 20초 동안 상품 목록 조회와 주문을 번갈아 보내요.

```bash
docker compose exec door nginx -s reload
uv run traffic.py 50 20
```

```
목록 500건 가운데 실패 0건
주문 500건 가운데 실패 122건
```

이번에는 `100%`를 `5%`로 바꾸고 다시 보내요. `measure.py 1000`은 nginx 기록의 최근 1,000건을 버전별로 나눠 세요.

```bash
docker compose exec door nginx -s reload
uv run traffic.py 50 20
uv run measure.py 1000
```

```
목록 500건 가운데 실패 0건
주문 500건 가운데 실패 6건
stable 요청   951건  오류   0건  오류율   0.0%  p95 8ms
canary 요청    49건  오류   6건  오류율  12.2%  p95 7ms
```

### 4. 기준을 적고 스스로 되돌리게 하기 (12~14쪽)

`rules.json`을 만들어요. 40초와 60건은 실습을 빨리 끝내려고 고른 값이에요.

```json
{
  "steps": [5, 25, 100],
  "watch_seconds": 40,
  "check_seconds": 5,
  "min_requests": 60,
  "stop_errors": 3,
  "max_error_rate": 1.0,
  "max_p95_ms": 300
}
```

`rollout.py`에는 비율을 바꾸고 기록을 읽는 코드가 이미 있어요. `judge` 함수는 시간만 지나면 통과시키니, `return` 줄을 지우고 기준과 비교하는 코드를 채워요.

```python
    too_many = canary["error_rate"] > RULES["max_error_rate"]
    if too_many and canary["errors"] >= RULES["stop_errors"]:
        return "오류율 초과"
    if not time_is_up:
        return "기다리기"
    if canary["count"] < RULES["min_requests"]:
        return "요청 부족"
    if too_many:
        return "오류율 초과"
    if canary["p95_ms"] > RULES["max_p95_ms"]:
        return "p95 초과"
    return "통과"
```

터미널을 하나 더 열고 같은 폴더에서 `uv run traffic.py 50 300`을 실행해 5분 동안 요청을 보내요. 첫 번째 터미널에서는 v2를 배포해요.

```bash
uv run rollout.py v2
```

```
  5%    5초  요청 10건  오류 2건(20.0%)  p95 6ms  기다리기
  5%   10초  요청 15건  오류 2건(13.3%)  p95 6ms  기다리기
  5%   15초  요청 32건  오류 3건(9.4%)  p95 6ms  오류율 초과
v2 되돌림(오류율 초과), 5% 단계, 요청 32건, 오류 3건, p95 6ms
```

`door/split.conf`를 열어 보면 `canary` 줄이 없어요. 되돌린 이유는 `releases.txt`에 남아요.

### 5. 요청이 적을 때 (18~19쪽)

두 번째 터미널에서 `Ctrl+C`를 누르고 `uv run traffic.py 2 80`을 실행한 다음, 첫 번째 터미널에서 `uv run rollout.py v2`를 다시 실행하면 `요청 부족`으로 끝나요. 오류를 못 볼 확률은 `uv run odds.py`로 계산해요. `rules.json`의 `min_requests`를 1로 바꾸고 여러 번 배포하면 오류가 있는 v2가 25%로 올라갈 때도 있어요. 확인했으면 60으로 되돌려요.

### 6. 고친 v3를 100%까지 올리기 (15~17쪽)

`DISCOUNTS[order.product_id]`를 `DISCOUNTS.get(order.product_id, 0)`으로 바꿔요. 두 번째 터미널에서 `uv run traffic.py 50 300`을 다시 실행하고 배포해요.

```bash
docker build -t shop-rollout:v3 --build-arg VERSION=v3 app
uv run rollout.py v3
curl localhost:18200
```

단계마다 `통과`가 나오고, 2분쯤 뒤에 `v3 배포 완료`로 끝나요. `curl`은 `{"version":"v3"}`를 보여 줘요.

### 7. 열 이름을 한 번에 바꿔 보기 (21~22쪽)

두 번째 터미널의 `traffic.py`를 멈추고 열 이름을 바꿔요.

```bash
docker compose exec -T db psql -U postgres -d shop_demo -c "ALTER TABLE orders RENAME COLUMN unit_price TO paid_price"
uv run traffic.py 50 10
```

`주문 250건 가운데 실패 250건`이 나와요. v3가 저장할 `unit_price`가 없어졌기 때문이에요. 두 이름의 자리를 바꿔 같은 명령을 한 번 더 실행하면 원래대로 돌아가요.

### 8. 더하고, 옮기고, 지우기 (23~26쪽)

시작 파일의 `expand.sql`, `move.sql`, `contract.sql`을 차례로 써요. 세 파일의 첫 줄에 있는 `lock_timeout`은 테이블을 잠그려고 기다리는 시간의 한도예요. 2초 안에 잠그지 못하면 SQL만 실패하고 주문은 계속 처리돼요.

열을 추가하고, `app/main.py`가 두 열에 저장하게 바꿔요.

```bash
docker compose exec -T db psql -U postgres -d shop_demo -v ON_ERROR_STOP=1 < expand.sql
```

```python
        sql = "INSERT INTO orders (product_id, qty, unit_price, paid_price) VALUES (%s, %s, %s, %s) RETURNING id"
        saved = conn.execute(sql, (order.product_id, order.qty, price, price)).fetchone()
```

두 번째 터미널에서 `uv run traffic.py 50 300`을 실행하고 v4를 배포해요. `rollout.py`는 되돌렸을 때 실패로 끝나요. 그래서 앞 명령이 성공했을 때만 뒤 명령을 실행하는 `&&`로 이으면, 배포가 끝난 경우에만 이전 주문의 값을 옮겨요.

```bash
docker build -t shop-rollout:v4 --build-arg VERSION=v4 app
uv run rollout.py v4 && docker compose exec -T db psql -U postgres -d shop_demo -v ON_ERROR_STOP=1 < move.sql
```

`app/main.py`에서 `unit_price`와 `%s` 하나, `price` 하나를 빼서 `paid_price`에만 저장하게 해요. 두 번째 터미널에서 `uv run traffic.py 50 300`을 다시 실행하고 v5를 배포해요.

```bash
docker build -t shop-rollout:v5 --build-arg VERSION=v5 app
uv run rollout.py v5
```

`v5 배포 완료`가 나온 뒤에만 이전 열을 지워요. 되돌아간 상태에서 지우면 v4의 주문이 모두 실패해요. 실제 서비스에서는 `contract.sql`을 며칠 뒤에 실행해요.

```bash
docker compose exec -T db psql -U postgres -d shop_demo -v ON_ERROR_STOP=1 < contract.sql
uv run traffic.py 50 10
```

주문 실패가 0건이면 끝났어요. `docker compose down -v`로 컨테이너와 연습용 데이터를 지워요.

### 변형: 느려진 버전 되돌리기

`create_order`의 첫 줄에 `time.sleep(0.5)`를 넣은 v6를 만들어 배포해 보세요(`import time`도 필요해요). 오류는 한 건도 없는데 되돌아가야 해요. 어떤 기준에 걸렸는지, 몇 초에 멈췄는지 확인하고, 더 빨리 멈추려면 `judge`를 어떻게 바꿀지 적어 보세요.

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `docker build -t shop-rollout:v2 --build-arg VERSION=v2 app` | 버전마다 다른 태그로 이미지를 만들어요 |
| `docker compose up -d --wait canary` | 새 버전만 바꾸고 준비될 때까지 기다려요 |
| `docker compose exec door nginx -s reload` | 요청을 끊지 않고 비율을 바꿔요 |
| `uv run measure.py 1000` | 최근 1,000건을 버전별로 나눠 세요 |
| `uv run rollout.py v2` | 기준에 맞춰 올리거나 되돌려요 |
| `gcloud run services update-traffic` | Cloud Run의 비율을 바꿔요 |

## 문제 해결

| 증상 | 원인 | 해결 |
| --- | --- | --- |
| `The "STABLE" variable is not set` | `.env`가 없어요 | `cp .env.example .env`를 실행해요 |
| `door`의 로그에 `canary could not be resolved` | `canary` 컨테이너가 꺼졌어요 | `docker compose up -d --wait`로 다시 켜요 |
| 계속 `요청 0건`이고 `요청 부족`으로 끝나요 | `traffic.py`가 끝났거나 너무 적게 보내요 | 두 번째 터미널에서 다시 실행해요 |
| 파일을 고쳤는데 비율이 그대로예요 | nginx가 설정을 다시 읽지 않았어요 | `docker compose exec door nginx -s reload`를 실행해요 |
| `column "unit_price" of relation "orders" does not exist` | 실행 중인 버전이 쓰는 열을 바꿨어요 | 열 이름을 되돌리고 새 열을 추가하는 순서로 바꿔요 |

## 강사용

```bash
python3 tools/demo.py ~/practice/rollout-demo
python3 tools/gen.py slides && python3 tools/practice.py
node ../tools/build_player.js slides cloud-rollout-slides.html
```

- `demo.py`는 `start`를 적은 폴더에 복사해 실습을 처음부터 끝까지 실행해요. 25분쯤 걸리고, 고친 파일이 `project`와 같은지도 확인해요. compose 프로젝트 이름은 `l234-rollout`이에요.
- 버전: Docker 29.10.2, nginx 1.31.11, PostgreSQL 18.7, Python 3.15.3, FastAPI 0.168.3. 2026년 12월 31일에 Linux에서 실행했어요. Mac과 Windows에서는 실행해 보지 못했어요.
- `latest` 화면은 Docker 29의 이미지 저장 방식(containerd)에서 나온 결과예요. 이전 저장 방식에서는 앞의 이미지가 이름 자리에 `<none>`으로 남아요. 화면에는 `docker build`와 `docker compose up`의 진행 글자를 빼고 옮겼어요.
- 클라우드 명령은 문서로만 확인했어요. ECS의 배포 회로 차단기와 알람을 쓸 수 있는 전략은 문서마다 설명이 달라요. 회로 차단기 문서는 차례로 바꾸기만, 실패 찾기 문서는 blue/green까지 적고, 카나리 문서는 알람으로 되돌리기를 권해요. 카나리 만들기 문서의 예시에는 `canaryBakeTime`이라고 적혀 있지만, 강의에는 API 문서의 이름인 `canaryBakeTimeInMinutes`를 썼어요. AWS의 "되돌릴 계획 세우기" 페이지에는 앞으로 사라질 예정이라는 안내가 있어요. 주소가 바뀌면 고쳐요.
- 근거: README 본문에 적은 다섯 문서와 [ECS 카나리 만들기](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/deploy-canary-service.html), [카나리 설정 API](https://docs.aws.amazon.com/AmazonECS/latest/APIReference/API_CanaryConfiguration.html), [차례로 나눠 올리기(linear)](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/deployment-type-linear.html), [배포 회로 차단기](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/deployment-circuit-breaker.html), [알람으로 되돌리기](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/deployment-alarm-failure.html), [배포 멈추기](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/stop-service-deployment.html), [ECR 태그 덮어쓰기 금지](https://docs.aws.amazon.com/cli/latest/reference/ecr/put-image-tag-mutability.html), [Artifact Registry 저장소 설정](https://docs.cloud.google.com/artifact-registry/docs/repositories/update-repo-settings), nginx의 [split_clients](https://nginx.org/en/docs/http/ngx_http_split_clients_module.html), [resolve](https://nginx.org/en/docs/http/ngx_http_upstream_module.html)(1.27.3부터 무료 버전에서 돼요), [reload](https://nginx.org/en/docs/control.html), PostgreSQL의 [ALTER TABLE](https://www.postgresql.org/docs/current/sql-altertable.html)과 [lock_timeout](https://www.postgresql.org/docs/current/runtime-config-client.html), [Parallel Change](https://martinfowler.com/bliki/ParallelChange.html), [기능 스위치](https://martinfowler.com/articles/feature-toggles.html), [되돌리기 안전하게 준비하기](https://builder.aws.com/content/3F04j2yRAAMBuPSPs50xwXZqg01/ensuring-rollback-safety-during-deployments). 2026년 12월 31일에 확인했어요.

---

<!-- curriculum:nav -->

[← 이전: AWS와 GCP 12강 · 어느 클라우드를 고를까요](../203-cloud-choose) · [커리큘럼](../README.md) · [다음: AWS와 GCP 14강 · 지표와 알람, 장애 대응 →](../235-cloud-alarms)

<!-- /curriculum:nav -->
