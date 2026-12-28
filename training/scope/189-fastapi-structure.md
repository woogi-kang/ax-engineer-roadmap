# 189 파일 나누기와 설정 범위

189 `fastapi-structure`(파일 나누기와 설정, FastAPI 11강)는 `main.py` 한 파일에 모인 카페 API를 파일 여섯 개로 나누고, 코드에 적힌 DB 비밀번호를 `.env`로 옮겨요. 폴더는 9강 끝의 `~/cafe-api`를 그대로 이어 써요. 10강(178)의 `~/retry-lab`은 건드리지 않아요. 손님이 받는 응답은 나누기 전과 한 글자도 달라지지 않아야 해요.

## 끝나면 할 수 있는 일

- 한 파일이 커져서 불편한 자리를 말하고, 무엇을 어느 파일에 둘지 정해요.
- `APIRouter`로 경로 함수를 옮기고 `include_router`로 다시 붙여요.
- 나누기 전후에 같은 `curl`을 보내 응답이 그대로인지 확인해요.
- `BaseSettings`로 `.env`를 읽고, 빠진 값이 있으면 서버가 켜질 때 바로 알아요.
- `.env`는 Git에 올리지 않고 `.env.example`에 이름만 남겨요.

## 앞에서 배운 것

- `cafe-api` 9강 끝 코드(137), `Depends`와 `get_conn`, DSN(136), `BaseModel`과 `Field`(133), `CORSMiddleware`(137), 422와 오류 읽기(132).
- 파일을 나누고 `from 파일 import 이름`(파이썬 프로그래밍 17강), 상속(15강), 환경 변수와 `.env`(18강), `.gitignore`(터미널과 Git).
- 여기서 처음 나오는 것: `APIRouter`, `prefix`, `tags`, `include_router`, `pydantic-settings`의 `BaseSettings`와 `SettingsConfigDict`, `.env.example`, 서로 불러오는 import(circular import).

## 다루는 것

- 끝 모양: `main.py`(앱, CORS, 라우터 붙이기), `menus.py`, `orders.py`, `models.py`, `db.py`, `settings.py`. 폴더로 더 나누지 않고 한 폴더에 둬요.
- 오류와 함정: `main.py`에서 `app`을 되불러 생기는 circular import, `include_router`를 빼먹은 404, `prefix`와 경로에 `/menus`를 두 번 적은 주소, `.env`가 없거나 이름이 틀린 `ValidationError`, 다른 폴더에서 켜서 `.env`를 못 찾는 것.
- 이미 Git에 올라간 비밀번호는 `.env`로 옮겨도 기록에 남는다는 것. 바꿔야 할 것은 비밀번호예요.

## 다루지 않는 것

- `app/` 패키지와 상대 경로 import(`from .db import`), `__init__.py`, 서비스·저장소 계층 나누기, `lru_cache`로 설정 한 번만 만들기(노트에 이름만), 비밀 값 보관 서비스, 환경별 설정 파일 여러 개, SQLModel.

## 다음 강의로 넘기는 모양

끝 코드는 `131-fastapi-first/tools/cafe-api-steps/s189`예요. 12강(190)은 이 폴더에 테스트 파일을 더해요.

## 근거

- 터미널 출력은 2026-12-23 macOS에서 `tools/demo.py`로 실제로 실행했어요. uv 0.14.0, 파이썬 3.15.3, FastAPI 0.168.3, pydantic-settings 2.16.4, PostgreSQL 18.6이에요. README의 실습은 `tools/replay.py`로 9강 끝 코드에서 처음부터 따라 했고, 끝 모양이 `s189`와 같았어요.
- `APIRouter`와 `prefix`(끝에 `/`를 붙이지 않기)는 FastAPI 문서의 Bigger Applications, `BaseSettings`와 `.env`, `uv add pydantic-settings`는 같은 문서의 Settings and Environment Variables를 2026-12-23에 확인했어요. `fastapi[standard]`가 `pydantic-settings`를 데려오는 것은 PyPI의 의존성 목록에서 봤어요.
- circular import의 오류 문구는 서버를 새로 켤 때와 저장해서 다시 켜질 때가 달랐어요. 둘 다 실행해 확인했어요.
- Windows Git Bash에서는 돌려 보지 못했어요.
