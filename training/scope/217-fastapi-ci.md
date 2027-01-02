# 217 테스트부터 배포까지 자동으로 범위

217 `fastapi-ci`(테스트부터 배포까지 자동으로, FastAPI 23강)는 테스트를 실행하지 않고 병합한 PR 때문에 고객에게 다른 사람의 주문이 보이는 장면에서 시작해요. GitHub Actions로 PR마다 테스트를 실행하고, 실패하면 병합을 막고, 통과한 코드로 만든 이미지를 받아 실행해요. 22강 끝의 `~/shop-api`(s216)를 이어 써요.

## 끝나면 할 수 있는 일

- 워크플로 파일의 `on`, `jobs`, `steps`, `services`를 읽고 고쳐요.
- 러너에 없는 것(접속 주소, PostgreSQL, Redis, 테이블, 비밀 키)을 준비해요.
- 실패한 단계의 로그에서 첫 오류를 찾고, main 규칙으로 병합을 막아요.
- 이미지를 GitHub의 이미지 저장소에 올리고, 받아 실행하고, 커밋 번호로 되돌려요.

## 앞에서 배운 것

- 이미지와 `docker compose`(29, 30), `git push`와 PR(06, 11), main 보호(121), 비밀 값 관리(125), `.env`와 `settings.py`(189), 테스트(190), `/health`(209), SQL 파일들(209, 214, 215, 216).
- 여기서 처음 나오는 것: GitHub Actions, 러너, 액션과 버전, `services`, `--health-cmd`, `ON_ERROR_STOP`, `GITHUB_ENV`, 상태 확인 규칙, `needs`, GHCR, `GITHUB_TOKEN` 권한, `docker compose pull`, 이미지로 되돌리기.

## 다루는 것

- 설정을 하나씩 빠뜨린 워크플로의 실제 실패(설정 값 없음, 접속 거절, 테이블 없음)와 모두 추가한 결과.
- 이미지 태그 두 개, 처음에는 비공개인 이미지, 대문자가 있는 아이디.
- 이전 이미지로 되돌려도 테이블은 되돌아가지 않는 것.

## 다루지 않는 것

- 클라우드 서버에 직접 배포하기(AWS와 GCP 과목), Dockerfile을 한 줄씩 작성하기(AWS와 GCP 5강). 여기서는 나눠 준 파일을 읽기만 해요.
- 쿠버네티스, 내 컴퓨터를 러너로 쓰기, 여러 버전을 한꺼번에 테스트하는 matrix.
- 화면 테스트(25강)와 부하 테스트(26강).

## 다음 강의에서 이어 쓰는 코드

끝 코드는 `131-fastapi-first/tools/shop-api-steps/s217`이고 테스트는 66개 그대로예요. `.github/workflows/test.yml`, `Dockerfile`, `.dockerignore`, `compose.yml`이 추가됐어요. 25강은 `test.yml`의 `test` 옆에 화면 테스트 job을 추가할 수 있어요.

## 근거

- 터미널 화면과 숫자는 `217-fastapi-ci/tools/demo.py`가 2026-12-30에 Linux에서 act 0.2.99와 `registry:3`로 실행한 결과예요. 액션 세 개는 같은 일을 하는 짧은 액션으로 바꿨어요.
- GitHub Actions와 ghcr.io에서는 실행해 보지 못했어요. 연습용 공개 레포에서 한 번 실행해 봐야 해요.
- 공개 레포 조건, 7일 조건, 패키지의 처음 공개 범위는 2026년 12월에 GitHub 문서에서 확인했어요.
- GitHub 화면은 다시 그린 그림이에요. Windows와 M 칩 Mac은 확인하지 못했어요.
