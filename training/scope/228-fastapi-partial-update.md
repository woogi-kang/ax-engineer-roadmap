# 228 보낸 필드만 고치기 범위

228 `fastapi-partial-update`(보낸 필드만 고치기, FastAPI 28강)는 "실무 요청과 응답" 네 편(228~231)의 첫 강의예요. 상품 가격만 고치려고 보낸 `PUT`이 품절 표시와 안내 문구까지 지우는 문제를 먼저 보고, `PATCH`와 `model_dump`의 옵션, `MISSING`, `model_copy`, 얕은 복사와 깊은 복사를 배워요.

## 끝나면 할 수 있는 일

- `PATCH`로 보낸 값만 저장하고, `UPDATE` 문에도 바뀐 열만 넣어요.
- 필드를 뺀 요청과 `null`을 보낸 요청을 구분해요.
- `model_copy`로 만든 사본을 저장하거나 응답하기 전에 다시 검사해요.
- 요청 사이에 값이 섞이는 코드를 찾고 깊은 복사나 새 리스트로 고쳐요.
- `PUT`, `PATCH`, 동작별 주소 가운데 하나를 고르고 이유를 말해요.

## 앞에서 배운 것

- `PUT`과 `model_dump()`(135), SQL과 `%s`(136), 테스트(190), 로그인과 권한(191), 캐시(207), 주문 목록의 `limit`과 `before`(214).
- 여기서 처음 나오는 것: `exclude_unset`, `exclude_none`, `mode="json"`, `MISSING`, `model_fields_set`, `model_copy`, `copy`와 `deepcopy`, 필드 여러 개를 고치는 `PATCH`.

## 다루지 않는 것

- JSON Patch(RFC 6902), 두 사람이 같은 값을 동시에 고칠 때 버전을 확인하는 방법.
- 응답 형식은 229, 오류 형식은 230, 요청 모델에 적는 규칙은 231에서 다뤄요.

## 시작 코드와 다음 강의로 넘기는 코드

- `start`는 227의 `project`에서 `cards.py`와 `next_step.py`를 빼고, 214의 주문 목록 조회와 `memo` 열, `seed.py`, `login.py`를 더한 코드예요. 사진과 배포 파일은 이 네 편에 필요 없어서 넣지 않았어요.
- 테스트는 시작 60개, 완성 72개예요. 229의 `start`는 이 강의의 `project`에 원가 열과 주문 목록 화면을 더한 코드예요.
- `~/shop-api`는 그대로 두고 `~/practice/shop-format`과 `format_demo`, `format_test`를 네 편이 이어서 써요. 강의마다 `start`가 있어서 한 편만 들어도 따라 할 수 있어요.

## 근거

- 슬라이드의 출력과 숫자는 2026-12-31에 `tools/demo.py`를 Linux에서 Python 3.15.3, FastAPI 0.168.3, Pydantic 2.14.4, PostgreSQL 18.7, Redis 8로 실행해서 얻었어요.
- `null`을 지우라는 뜻으로 쓰는 약속은 RFC 7396에서 확인했어요. `model_copy`가 검사하지 않는다는 것은 Pydantic 문서와 직접 실행한 결과로 확인했어요.
