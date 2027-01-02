# 234 조금씩 배포하고 되돌리기 범위

234 `cloud-rollout`(조금씩 배포하고 되돌리기, AWS와 GCP 13강)는 v2를 한 번에 배포했다가 가위 주문이 모두 실패하고, 이전 이미지의 이름도 남아 있지 않은 문제에서 시작해요. nginx로 요청을 5%만 새 버전에 보내고, 배포하기 전에 적은 기준으로 비율을 올리거나 되돌려요. 이미지처럼 되돌릴 수 없는 테이블은 단계를 나눠 바꿔요.

## 끝나면 할 수 있는 일

- 이미지마다 다른 태그를 붙이고 이전 버전으로 되돌려요.
- `split_clients`로 요청을 나누고, 기록에서 두 버전의 오류율과 p95를 따로 세요.
- 오류율, p95, 최소 요청 수, 보는 시간을 `rules.json`에 적고 `judge` 함수를 완성해요.
- 요청이 적으면 5%로 판단하기 어려운 이유를 확률로 설명해요.
- 열 이름 바꾸기를 더하기, 옮기기, 지우기로 나눠요.
- 한 번에, 차례로, 두 벌, 조금씩, 기능 스위치 가운데 서비스에 맞는 방법을 골라요.

## 앞에서 배운 것

- `docker compose`와 `healthcheck`(30, 217), nginx의 `proxy_pass`와 `reload`(31), Dockerfile(196), Cloud Run과 ECS Express Mode 배포(197), 카나리와 비율을 0으로 바꾸기(174), 테이블 변경 파일(204), `/health`(209), 커밋 번호 태그와 이전 이미지 실행(217).
- 여기서 처음 나오는 것: 로드 밸런서로 쓰는 nginx, `split_clients`, `resolve`, `$request_id`, nginx 기록의 형식 정하기, 되돌리는 기준, 최소 요청 수, `lock_timeout`, 백필, expand and contract, 태그 덮어쓰기 금지, revision, bake time, 배포 회로 차단기, blue/green, 기능 스위치.

## 정한 것

- nginx의 `upstream`에 `weight`를 적는 대신 `split_clients`를 써요. 비율을 퍼센트로 적고, 어느 버전이 답했는지를 500 오류까지 기록에 남기기 쉬워서예요. 무작위로 나누기 때문에 건수는 실행할 때마다 달라요.
- `rollout.py`는 요청을 만들지 않고 nginx의 기록만 읽어요. 요청은 `traffic.py`가 고객 대신 보내요.
- 되돌리는 조건은 시간이 끝나기 전에도 확인하고, 통과 조건은 시간이 끝난 뒤에만 확인해요. 판단하지 못한 버전도 0%로 되돌려요.
- 40초, 60건, 오류 3건, 1%, 300ms는 실습을 빨리 끝내려고 고른 값이에요. AWS 문서의 5~10%와 10~30분은 따로 밝혔어요.
- nginx의 `upstream`에는 `resolve`를 적었어요. 이름만 적으면 새 버전의 컨테이너가 꺼졌을 때 `nginx -t`가 실패해서 0%로 되돌리지 못해요. `resolve`는 nginx 1.27.3부터 무료 버전에서 되므로 이미지를 `nginx:1.31-alpine`으로 정했어요.
- `rollout.py`는 되돌리면 종료 코드 1로 끝나요. CI나 `&&`로 이은 다음 명령이 성공한 배포로 잘못 알지 않게 하려는 거예요.
- `compose.yaml`의 `healthcheck`는 배포 직전에 데이터베이스 연결까지 확인하려고 `/health`를 써요. 클라우드의 로드 밸런서에는 197, 235강과 같이 `/`를 적는다고 README에 밝혔어요.
- 오류는 5xx만 세요. ECS Express Mode는 4xx도 함께 센다고 적었어요.

## 다루지 않는 것

- 고객마다 버전을 고정하는 설정, CloudWatch 알람 만들기, CodePipeline과 Cloud Deploy, 쿠버네티스의 배포 도구, 여러 리전에 나눠 배포하기.
- 주문이 수백만 건인 테이블의 백필 코드. 번호를 나눠 옮긴다고만 적었어요.
- 기능 스위치 만들기.

## 시작 코드와 완성 코드

- `start`는 v1 앱과 compose, nginx 설정, `traffic.py`, `measure.py`, `rollout.py`(`judge`는 시간만 확인), SQL 파일 세 개예요. 실습을 끝내면 `rules.json`이 생기고 `app/main.py`와 `rollout.py`가 `project`와 같아져요. `.env`는 `.env.example`을 복사해서 만들고, `releases.txt`는 실습 중에 생겨요.
- 포트는 18200(nginx)과 18201(새 버전으로 바로)이에요.

## 근거

- 터미널 화면과 숫자는 `tools/demo.py`가 2026-12-31에 Linux의 Docker 29.10.2에서 실행한 결과예요.
- Cloud Run과 ECS 명령은 2026-12-31에 공식 문서로 확인했고 실행하지 않았어요. 주소는 README의 강사용 절에 있어요.
