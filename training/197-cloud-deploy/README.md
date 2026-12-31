# AWS와 GCP 6강 · 컨테이너로 배포하기

> 5강에서 만든 이미지를 주면, 클라우드가 켜고 `https` 주소를 붙이고 손님이 몰리면 여러 대로 늘려 줘요. AWS는 ECS Express Mode, GCP는 Cloud Run이에요. 편한 대신 앱이 지켜야 할 약속이 있어요. 서버가 여러 대로 늘고, 꺼졌다 켜지고, 첫 손님이 기다리는 일을 내 컴퓨터에서 먼저 겪어 봐요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/197-cloud-deploy/cloud-deploy-slides.html) · [PDF 받기](https://axroadmap.com/decks/197-cloud-deploy/cloud-deploy-slides.pdf) | [AWS와 GCP 5강 · 앱을 이미지로 묶기](../196-cloud-dockerfile) | [AWS와 GCP 7강 · 파일과 데이터베이스 맡기기](../198-cloud-storage-db) |

<!-- /curriculum:top -->

> 실습은 내 컴퓨터의 Docker로 배포 환경과 비슷한 조건을 만들어요. 진짜 배포 명령은 읽기만 해요.

## 학습 목표

- 서버 한 대를 빌리는 것과 컨테이너를 맡기는 것 중에 골라요.
- 서버가 여러 대일 때 메모리와 파일에 저장한 값이 어긋나는 것을 보고, 어디에 저장할지 정해요.
- 첫 요청이 늦는 까닭을 재 보고, 한 대를 늘 켜 둘지 정해요.
- Cloud Run과 ECS Express Mode의 배포 명령에서 짝이 되는 곳을 찾아요.
- Lambda를 쓰는 때를 말해요.

## 시작하기 전에

| 할 일 | 강의 |
| --- | :---: |
| 이미지 만들기, `PORT`, `linux/amd64` | 5강 |
| nginx가 요청을 넘겨주기 | Docker와 데이터베이스 3강 |
| 로컬 모델로 도는 Claude Code, `show_run.py` | AI 에이전트와 하네스 2강 |

## 구성

| 파트 | 쪽 | 내용 |
| --- | :---: | --- |
| 1 · 들어가기 | 3~5 | 왔다 갔다 하는 방문 횟수, 컨테이너 서비스가 해 주는 일, 앱이 지킬 약속 세 가지 |
| 2 · 서버가 여러 대로 늘면 | 6~10 | 메모리와 파일에 세는 앱, 한 대일 때, 세 대로 늘렸을 때, 다시 켰을 때, 값을 둘 곳 |
| 3 · 첫 손님은 기다려요 | 11~12 | 첫 답과 두 번째 답의 시간, 한 대를 늘 켜 둘지 정하기 |
| 4 · 진짜 배포 명령 | 13~20 | `gcloud run deploy`, ECS Express Mode의 역할과 살아 있는지 묻는 주소, 두 명령의 짝, 두 콘솔의 배포 화면과 이미지 저장소, 배포가 끝난 화면과 같이 생긴 자원 |
| 5 · 무엇을 고르나요 | 21~22 | 상황별로 고르기, Lambda에 맞는 일 |
| 6 · 에이전트에게 점검 맡기기 | 23~25 | 읽기만 열기, 에이전트의 답, 돌려 본 결과로 확인하기 |
| 정리 | 26~28 | 막힐 때 보는 표, 언제 쓰나요, 한 장 요약 |

## 핵심 개념

| | GCP Cloud Run | AWS ECS Express Mode |
| --- | --- | --- |
| 줘야 하는 것 | 이미지 | 이미지, 역할 두 개 |
| 받는 것 | `https` 주소 | `https` 주소 |
| 손님이 없으면 | 0대로 줄어요 | 기본 한 대가 늘 켜져 있어요 |
| 같이 생기는 것 | 없어요 | 로드 밸런서 |
| 앱이 듣는 포트 | `PORT`로 알려 줘요 | 80번. 다르면 적어 줘요 |

- 앱은 `0.0.0.0`에서, 정해 준 포트로 들어야 해요. 5강에서 고친 두 가지예요.
- 서버는 **언제든 꺼지고, 여러 대로 늘어요**. 그래서 서버 안에 아무것도 남기지 않아요.

## 실습

[project](./project)를 옮겨요. 방문 횟수를 메모리와 파일에 세는 작은 앱 [visits.py](./project/visits.py)와, 앞에서 요청을 나눠 주는 `door`가 있어요. `door`가 로드 밸런서 역할이에요.

```bash
mkdir -p ~/practice && cp -r project ~/practice/cloud-deploy
cd ~/practice/cloud-deploy
docker compose up -d --build
```

### 1. 한 대일 때

앱이 켜지는 데 5초쯤 걸려요. 이 강의에서 `Connection reset`이나 `502 Bad Gateway`가 나오면 잠깐 뒤에 다시 쳐요. 같은 명령을 세 번 쳐요.

```bash
curl http://localhost:8000/
```

```
{"server":"302a","memory":1,"file":1}
{"server":"302a","memory":2,"file":2}
{"server":"302a","memory":3,"file":3}
```

`server`는 답한 컨테이너 ID의 앞 네 글자예요. 메모리로 세든 파일로 세든 맞아요.

### 2. 세 대로 늘리면

손님이 몰려 클라우드가 서버를 늘렸다고 쳐요. 여섯 번 부르면 숫자가 어떻게 나올까요? 서버를 늘리고 5초쯤 기다렸다가 둘째 줄을 쳐요. 2초씩 쉬면서 여섯 번 부르는 명령이에요.

```bash
docker compose up -d --scale app=3
for i in 1 2 3 4 5 6; do curl -s http://localhost:8000/; echo; sleep 2; done
```

```
{"server":"02d4","memory":1,"file":1}
{"server":"b357","memory":1,"file":1}
{"server":"302a","memory":4,"file":4}
{"server":"302a","memory":5,"file":5}
{"server":"02d4","memory":2,"file":2}
{"server":"b357","memory":2,"file":2}
```

어느 서버가 답할지는 그때그때 달라요. 서버 이름이 하나만 나오면 둘째 줄을 한 번 더 쳐요.

서버마다 따로 세고 있어요. 파일도 컨테이너마다 따로라서 소용없어요. 로그인 정보나 장바구니를 이렇게 저장하면, 손님은 새로고침할 때마다 로그인이 풀렸다 붙었다 해요.

### 3. 껐다 켜면

새 버전을 배포했다고 쳐요.

```bash
docker compose up -d --force-recreate --scale app=1
curl http://localhost:8000/
```

```
{"server":"8804","memory":1,"file":1}
```

모두 1로 돌아갔어요. 남아야 하는 값은 서버 밖에 둬요.

| 값 | 둘 곳 |
| --- | --- |
| 주문, 회원 | 데이터베이스(7강) |
| 사진, 첨부 파일 | 객체 저장소(7강) |
| 로그인 | 토큰이나 데이터베이스 |
| 잠깐 쓰고 버리는 파일 | 서버 안에 둬도 괜찮아요 |

### 4. 첫 손님은 기다려요

0대로 줄어든 서버에 손님이 오면, 컨테이너를 켜는 시간만큼 기다려요. [first.sh](./project/first.sh)가 꺼진 상태에서 첫 답까지의 시간을 재요.

```bash
docker compose down
bash first.sh
```

```
첫 답까지 2558밀리초
두 번째 답 12밀리초
```

첫 답이 약 200배 느려요. 클라우드에서는 이미지를 가져오는 시간도 더해질 수 있어요. 이것을 콜드 스타트라고 불러요.

- 손님이 가끔 오는 동아리 서비스라면 기다리게 두고 요금을 아껴요.
- 첫 화면이 늦으면 안 되는 서비스라면 한 대를 늘 켜 둬요. Cloud Run은 `--min-instances 1`이에요. 대신 손님이 없어도 요금이 나가요.
- 켜질 때 모델 파일처럼 큰 것을 읽는 앱은 더 오래 걸려요.

### 5. 진짜 배포 명령

계정이 있어야 해서 읽기만 해요. 먼저 5강의 이미지를 저장소에 올려요. 저장소는 콘솔에서 미리 만들어 둬야 해요. Artifact Registry는 `cafe`, ECR은 `cafe-api`라는 이름으로 만들어요. 저장소 주소를 넣은 이름을 붙이고, 로그인하고, 올려요.

```bash
docker tag cafe-api asia-northeast3-docker.pkg.dev/프로젝트_ID/cafe/cafe-api:1
gcloud auth configure-docker asia-northeast3-docker.pkg.dev
docker push asia-northeast3-docker.pkg.dev/프로젝트_ID/cafe/cafe-api:1
```

AWS는 주소가 `계정번호.dkr.ecr.ap-northeast-2.amazonaws.com/cafe-api:1`이고, 로그인을 이렇게 해요. 나머지 두 줄은 같아요.

```bash
aws ecr get-login-password | docker login --username AWS --password-stdin 계정번호.dkr.ecr.ap-northeast-2.amazonaws.com
```

그다음이 배포예요. 두 명령에서 짝이 되는 곳을 찾아봐요.

```bash
gcloud run deploy cafe-api \
  --image asia-northeast3-docker.pkg.dev/프로젝트_ID/cafe/cafe-api:1 \
  --region asia-northeast3 \
  --set-secrets DSN=cafe-dsn:1,SECRET_KEY=cafe-key:1 \
  --allow-unauthenticated
```

```bash
aws ecs create-express-gateway-service \
  --service-name cafe-api \
  --primary-container '{"image":"계정번호.dkr.ecr.ap-northeast-2.amazonaws.com/cafe-api:1","containerPort":8000,"secrets":[{"name":"DSN","valueFrom":"DSN_비밀값_ARN"},{"name":"SECRET_KEY","valueFrom":"SECRET_KEY_비밀값_ARN"}]}' \
  --execution-role-arn arn:aws:iam::계정번호:role/ecsTaskExecutionRole \
  --infrastructure-role-arn arn:aws:iam::계정번호:role/ecsInfrastructureRoleForExpressServices \
  --health-check-path /
```

- 이미지 주소는 둘 다 `리전과 계정 / 저장소 / 이름:버전` 모양이에요.
- `--set-secrets`와 `secrets`는 비밀 금고의 값을 환경 변수로 넣어 줘요. 이름 뒤의 `1`은 비밀 값의 버전이에요. 5강의 이미지는 `DSN`과 `SECRET_KEY`가 없으면 켜지지 않게 만들었으니 꼭 필요해요. 비밀 금고는 8강에서 배워요.
- 비밀 값을 꺼낼 권한도 줘야 해요. Cloud Run은 서비스 계정에 `roles/secretmanager.secretAccessor`를, ECS는 첫째 역할에 `secretsmanager:GetSecretValue`를 더해요. 빼먹으면 서비스가 안 켜져요.
- AWS의 역할 두 개는 "이미지와 비밀 값을 가져올 권한"과 "로드 밸런서를 만들 권한"을 ECS에 빌려주는 거예요.
- `--allow-unauthenticated`는 누구나 부를 수 있게 열어요. 빼면 구글 계정의 권한이 있는 사람만 불러요. 관리용 API라면 빼요.
- `--health-check-path`는 ECS가 앱이 살아 있는지 물어볼 주소예요. ECS는 상태 확인에 실패한 서버를 새것으로 바꿔요. 그래서 `/`처럼 로그인도 데이터베이스도 쓰지 않고 200으로 답하는 주소를 적어요. 로그인해야 열리는 주소를 적으면 서버가 계속 다시 켜져요.
- FastAPI 19강의 `/health`는 데이터베이스까지 확인하니 여기에 적지 마세요. 데이터베이스가 멈추면 멀쩡한 앱 서버까지 계속 새것으로 바뀌고, 서버를 바꿔도 데이터베이스는 돌아오지 않아요. `/health`는 503이 이어지면 담당자에게 알리는 알람에 써요.
- 끝나면 `gcloud run services delete cafe-api --region asia-northeast3`이나 `aws ecs delete-express-gateway-service --service-arn 서비스_ARN`으로 지우고, AWS에서는 로드 밸런서까지 없어졌는지 봐요. ECS는 서비스를 지워도 클러스터, 작업 정의, 로그 그룹, 역할이 남으니 따로 지워요. 저장소의 이미지도 따로 지워요.

**Lambda는 언제 쓰나요?** 파일이 올라오면 작게 줄이기, 매일 밤 한 번 정리하기처럼 짧고 가끔 도는 일 하나에 맞아요. 여러 주소를 가진 웹 API는 컨테이너가 편해요. 2026년 10월에 웹 서버를 그대로 올리는 Lambda Web Functions가 나왔지만, 나올 때는 Node.js만 됐어요.

**무엇을 고르나요?**

| 상황 | 고를 것 |
| --- | --- |
| 손님이 가끔 와요 | Cloud Run |
| 회사가 AWS를 써요 | ECS Express Mode |
| Next.js 화면만 올려요 | Vercel |
| 운영체제까지 만져야 해요 | 가상 컴퓨터(3강) |

### 6. 같은 일을 에이전트에게

배포 명령을 에이전트가 직접 치게 하지 않아요. 배포는 손님이 보는 화면을 바꾸고 요금을 만들어요. 대신 배포하기 전 점검을 맡겨요. 파일을 읽는 도구만 열어요.

```bash
claude -p "visits.py를 읽고, 서버가 여러 대로 늘거나 다시 켜지면 틀어지는 값을 찾아 줄 번호와 함께 알려 주세요." \
  --model qwen3-4b-32k --tools Read --allowedTools Read \
  --output-format stream-json --verbose | uv run show_run.py
```

```
[시작] 쓸 수 있는 도구 1개
[도구] Read {"file_path": "…/visits.py"}
[답] …
- 이 경우, 각 서버가 동일한 `visits.txt` 파일을 독립적으로 읽고 증가시키므로, **파일에 기록된 값이 중복되어 증가**하게 됩니다.
…
- **공통된 방문 횟수를 메모리에만 관리**하고, 파일은 서버별로 기록되게 변경하거나
…
[기록] 주고받기 2번, 입력 합계 5,104토큰
```

긴 답에서 두 줄만 옮겼어요. 그럴듯하지만 두 줄 모두 틀렸어요. 2절과 3절의 출력에서 까닭을 찾아봐요.

<details>
<summary>답 보기</summary>

- 서버들은 같은 파일을 보지 않아요. 2절에서 `302a`의 `file`이 5일 때 `02d4`의 `file`은 2였어요.
- 메모리에만 세면 나아지지 않아요. 3절에서 다시 켰더니 메모리도 1로 돌아갔어요.

틀어지는 값은 15번 줄의 `count`와 16번 줄의 `saved` 두 개예요. 둘 다 서버 밖에 둬야 해요.

</details>

세 번 돌려(`tools/out/197-agent-runs.txt`) 세 번 모두 16번 줄은 짚었지만, `count`까지 줄 번호로 짚은 것은 한 번이었어요. 에이전트의 점검은 볼 곳을 좁혀 주는 데까지만 써요. 맞는지는 `--scale app=3`으로 직접 돌려 봐요.

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `docker compose up -d --scale app=3` | 같은 서버를 세 대로 늘려요 |
| `docker compose up -d --force-recreate` | 서버를 새로 만들어 켜요 |
| `gcloud run deploy 이름 --image 이미지` | Cloud Run에 배포해요 |
| `aws ecs create-express-gateway-service` | ECS Express Mode에 배포해요 |

## 문제 해결

| 증상 | 원인 | 해결 |
| --- | --- | --- |
| `Container failed to start` (Cloud Run) | 앱이 `PORT`나 `0.0.0.0`에서 안 들어요 | 5강의 `fastapi run`과 `PORT`를 확인해요 |
| 배포한 앱만 켜지다 멈춰요. 기록에 `validation errors for Settings` | `DSN`이나 `SECRET_KEY`를 안 줬어요 | 비밀 값을 환경 변수로 넣어요 |
| `502 Bad Gateway`, `Connection reset by peer` | 앱이 아직 켜지는 중이에요 | 5초쯤 뒤에 다시 불러요 |
| `exec format error` | 이미지의 CPU 종류가 달라요 | `--platform linux/amd64`로 다시 만들어요 |
| `Unable to assume the service linked role` (ECS) | ECS를 처음 쓰는 계정이라 역할이 막 만들어졌어요 | 1분쯤 뒤에 같은 명령을 다시 쳐요 |
| 서버가 켜졌다 꺼지기를 되풀이해요 | 살아 있는지 묻는 주소가 200을 안 줘요 | `/`처럼 로그인도 데이터베이스도 쓰지 않는 주소로 바꿔요 |
| 새로고침하면 로그인이 풀려요 | 로그인 정보가 한 서버의 메모리에 있어요 | 토큰이나 데이터베이스로 옮겨요 |

## 강사용

<details>
<summary>파일 구조와 다시 만드는 법</summary>

```bash
bash tools/demo.sh
```

- 1~4절의 출력을 `tools/out/197-NN.txt`에 다시 받아요. 1분 안에 끝나요. 첫 답의 시간은 컴퓨터마다 달라요.
- nginx는 서버 목록을 1초마다 다시 찾아요. 쉬지 않고 부르면 한 서버만 답해서, 2절의 명령은 2초씩 쉬어요.
- 5절의 명령은 카페 API로는 돌려 보지 않았어요. 문서로 확인했고(2026-12-28), 2026-12-30에 연습용 공개 이미지로 두 곳에 배포해 봤어요. [ECS Express Mode 시작하기](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/express-service-getting-started.html), [만들어지는 자원과 기본값](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/express-service-work.html), [gcloud run deploy](https://docs.cloud.google.com/sdk/gcloud/reference/run/deploy), [최소 인스턴스](https://docs.cloud.google.com/run/docs/configuring/min-instances), [Cloud Run 문제 해결](https://docs.cloud.google.com/run/docs/troubleshooting), [Lambda Web Functions](https://aws.amazon.com/blogs/aws/announcing-aws-lambda-web-functions-for-fast-consistent-web-app-performance-anywhere/)
- 상태 확인에 실패한 작업을 새것으로 바꾸는 동작은 [ECS 서비스](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/ecs_services.html)에서, 서버만 보는 확인과 데이터베이스까지 보는 확인을 나누는 기준은 [Implementing health checks](https://builder.aws.com/content/3Ev53O39izHCtWLzp4XU6t8PC1O/implementing-health-checks)에서 확인했어요(2026-12-31). 데이터베이스를 멈춰 ECS가 서버를 바꾸는 모습은 직접 실행해 보지 않았어요.
- 덱의 콘솔 화면은 2026-12-28과 12-30에 강사 계정에서 찍었어요. 12-30 화면은 자원을 켜서 찍고 바로 지웠어요. 계정 번호와 프로젝트 ID는 자르거나 가렸고, 자른 그림은 `tools/out/shots/`에 있어요. 배포가 끝난 화면은 카페 API 대신 연습용 공개 이미지로 찍었어요.

</details>

---

<!-- curriculum:nav -->

[← 이전: AWS와 GCP 5강 · 앱을 이미지로 묶기](../196-cloud-dockerfile) · [커리큘럼](../README.md) · [다음: AWS와 GCP 7강 · 파일과 데이터베이스 맡기기 →](../198-cloud-storage-db)

<!-- /curriculum:nav -->
