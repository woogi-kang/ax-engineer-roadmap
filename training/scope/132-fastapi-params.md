# 132 경로와 쿼리 매개변수 범위

132 경로와 쿼리 매개변수는 131의 `~/shop-api`(3강 끝 코드)에서 시작해 4강 끝 코드로 끝나요. 실무 상황은 상품 상세 화면이에요. `/products/1`이 404라서 상품마다 `@app.get("/products/1")` 함수를 만들다가, 상품이 100개로 늘거나 가격 조건이 추가되면 함수도 계속 늘어나는 문제를 다뤄요.

경로 매개변수에서는 `@app.get("/products/{product_id}")`와 `def read_product(product_id: int):`의 이름 맞추기, `for`와 `if`로 찾기(파이썬 프로그래밍 2강, 6강), 없는 번호에 `{"message": "9번 상품은 없어요"}`를 200으로 보내는 문제(6강 예고)를 다뤄요. 타입 힌트를 뺀 `product_id`가 문자열 `"3"`이라 `p["id"] == product_id`가 모두 False인 것을 `print`와 `type()`으로 확인하고, `: int`를 붙이면 FastAPI가 바꾸고 검사한다는 것을 1강의 타입 힌트, React 4강의 TypeScript와 비교해요. 422 Unprocessable Content와 `detail`의 `type`, `loc`, `msg`, `input`을 읽고, 2강 연습 서버의 `error`와 비교해요.

쿼리 매개변수에서는 `maxPrice: int | None = None`(주소에 없는 이름은 쿼리, 기본값이 있으면 생략 가능, 없으면 422 missing), `if maxPrice is None:`(`if not maxPrice`는 0도 생략한 것으로 처리한다는 실제 비교), 리스트 컴프리헨션(파이썬 프로그래밍 12강), `?maxPrice=abc`의 422(loc의 첫 번째 값이 query), 경로와 쿼리 비교표, `/docs`의 매개변수 입력란을 다뤄요.

오류와 함정은 데코레이터의 `{id}`와 매개변수 `product_id`의 이름이 달라서 나는 422 missing, 대소문자가 다른 쿼리 이름(`maxprice`)이 오류 없이 무시되는 것, 주소 끝 `/`의 `307 Temporary Redirect`와 `curl -L`, zsh의 `no matches found`예요. 실무 예제에서는 2강의 curl 명령을 우리 서버에 보내기(5,000원 이하, 요청 다섯 개의 결과 비교)와 목록에서 고른 상품을 번호로 조회하기(`/products/3?maxPrice=5000`의 쿼리는 무시돼요)를 다뤄요.

`Path()`와 `Query()`의 검사 옵션, bool 쿼리, 리스트 쿼리, `Annotated`, 요청 본문(133), `HTTPException`과 404(134), `async def`는 다루지 않아요. 출력은 132의 `tools/demo.py`가 임시 폴더에 `uv init --no-package shop-api`와 `uv add "fastapi[standard]"`로 프로젝트를 만들고, `uv run fastapi dev`로 실행한 서버에 curl 8.5.0과 zsh 5.9로 실제로 보내서 받은 결과예요(FastAPI 0.168.3, Pydantic 2.14.4, Uvicorn 0.58.0, uv 0.14.0, Python 3.15.3, 경로는 `/Users/haneul/shop-api`). `/docs` 화면은 실제 `/openapi.json`의 parameters로 다시 그린 그림이에요.
