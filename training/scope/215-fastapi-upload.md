# 215 사진 한 장 받기 범위

215 `fastapi-upload`(사진 한 장 받기, FastAPI 21강)는 메뉴 사진을 JSON에 넣다 막히는 장면에서 시작해요. 다섯 줄로 받아 본 다음 이름, 종류, 크기를 하나씩 부수며 막고, 작은 사진으로 저장해 보여 줘요. 20강 끝의 `~/cafe-api`(s214)를 이어 써요.

## 끝나면 할 수 있는 일

- 폼에 담긴 파일을 `UploadFile`로 받고 `bytes`와 메모리를 견줘요.
- 보낸 이름과 `Content-Type`을 믿지 않고 `Pillow`로 열어 확인해요.
- 요청의 바이트와 사진의 화소 수를 따로 막아요.
- 사진을 바로 세우고 줄여 새 이름으로 저장하고, 위치 정보가 빠졌는지 확인해요.
- 파일은 폴더에, 이름은 표에 두고 남은 파일을 치워요.
- 나쁜 파일을 보내는 테스트를 쓰고 nginx의 크기 제한을 맞춰요.

## 앞에서 배운 것

- nginx 리버스 프록시(31), 트랜잭션(43), 외래 키와 psycopg(136), `uuid4`(178), `TestClient`와 `conftest.py`(190), `get_admin`과 폼 로그인(191), `FileResponse`(206), 문의 번호가 적힌 500(209), 두 칸 인덱스(214).
- 여기서 처음 나오는 것: `multipart/form-data`, `UploadFile`, `curl -F`, `max_body_size`와 413, Pillow, EXIF, `ON DELETE CASCADE`, `tmp_path`, `client_max_body_size`.

## 다루는 것

- base64로 커지는 크기, 폼의 속, `../` 이름, 종류를 속인 글자 파일, 첫 바이트.
- 로그인 확인보다 받기가 먼저인 것, 300MB를 받기 전과 뒤, 17KB PNG가 1억 4,400만 화소인 것.
- 방향과 찍은 곳, 줄이기, 받지 않는 형식(HEIC, GIF, SVG).
- 파일만 남는 순서와 고친 순서, 번호로 보여 주기, `sweep.py`.

## 다루지 않는 것

- 여러 장 한꺼번에, 작업 큐로 줄이기(216). S3와 미리 서명한 주소(AWS와 GCP 과목, 216에서 그림으로).
- 바이러스 검사, 동영상, 이어 올리기, 사진마다 볼 권한. 이름과 까닭만 적어요.

## 다음 강의로 넘기는 모양

끝 코드는 `131-fastapi-first/tools/cafe-api-steps/s215`이고 테스트는 64개예요. `photos.py`, `photos.sql`, `sweep.py`, `test_photos.py`가 늘었고 `files/`에 저장해요. 216강이 `make_photos.py 20`으로 만든 스무 장을 써요.

## 근거

- 화면과 숫자는 `215-fastapi-upload/tools/demo.py`가 2026-12-30에 코어 네 개짜리 Linux에서 Python 3.15.3, FastAPI 0.168.3, Pillow 13.0.0, PostgreSQL 18.7, nginx로 실행한 결과예요.
- 요청 크기 제한과 임시 파일은 설치된 FastAPI와 Starlette 코드, FastAPI 문서에서 확인했어요(2026-12-30).
- Windows와 Mac, 진짜 휴대폰 사진, 아이폰이 JPEG로 바꿔 보내는지는 확인하지 못했어요. 슬라이드 움직임은 브라우저로 보지 못했어요.
