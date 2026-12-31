# 135 상품 CRUD와 REST 범위

135 상품 CRUD와 REST(FastAPI 7강, 옛 계획 110)는 6강 완성 코드에서 시작해 7강 완성 코드로 끝나요.

- 시작 장면: 관리자의 부탁 세 가지(지우개 등록, 볼펜 품절 해제, 가위 삭제)를 `main.py`를 고쳐 처리해 봐요.
- 기본 개념: CRUD와 메서드와 SQL의 관계(2강 표), 주소 두 개 `/products`와 `/products/{product_id}`, 요청을 받는 `ProductIn`(name, price `Field(gt=0)`, soldOut 기본값 False, id 없음)과 응답 모델 `Product`.
- `POST /products`: 201, `body.model_dump()`, print로 출력한 모델과 딕셔너리, 빠뜨렸을 때의 `TypeError: 'ProductIn' object does not support item assignment`와 500, 요청에 넣은 id가 버려지는 결과, 반환 타입에 따라 id가 앞으로 오는 응답.
- `PUT /products/{product_id}`: 딕셔너리 `update`, 빠진 필드의 422 missing. PATCH는 만들지 않고 405와 가장 먼저 등록한 메서드만 나오는 `allow: GET`을 봐요.
- `DELETE /products/{product_id}`: `status_code=204`, `products.remove`, 두 번째 요청의 404.
- 상품 번호: `len(products) + 1`이 삭제한 뒤에 번호를 겹치게 하는 순서와 반복문으로 만든 `next_product_id()`.
- 확인: 세 경로 함수에 똑같이 들어가는 404 세 줄(색으로만 표시), `/docs`.
- 자주 나는 오류: price 0의 greater_than, 두 번 보낸 POST, 204에서 값을 반환했을 때 버려지는 본문과 `AssertionError: Status code 204 must not have a response body`, 번호 없는 DELETE의 405, 주소창에서 보내는 GET.
- 적용: 삭제한 상품을 주문했을 때의 400, 저장하거나 다시 실행하면 메모리의 리스트가 처음으로 돌아가는 결과.

PATCH 구현과 `model_dump(exclude_unset=True)`(228에서 다뤄요), APIRouter, 반복을 줄이는 함수, 데이터베이스(8강), 인증은 135에서 다루지 않아요.

출력은 135의 `tools/demo.py`로 FastAPI 0.168.3, Pydantic 2.14.4, Uvicorn 0.58.0, Python 3.15.3, uv 0.14.0, curl 8.5.0에서 실행한 결과예요. 경로는 `/Users/haneul`로 맞췄고, `/docs`는 openapi.json을 보고 다시 그린 그림이에요.
