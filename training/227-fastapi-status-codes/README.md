# FastAPI 27강 · 상황에 맞는 상태 코드 고르기

> 품절, 잘못된 수량, 로그인 만료를 모두 같은 안내로 처리하면 사용자는 무엇을 해야 할지 알 수 없어요. FastAPI 과목의 마지막인 이 강의에서는 19강까지 나온 상태 코드에 302, 308, 409를 더해 상황에 맞게 고르는 순서를 정해요. 그다음 실습 앱의 서버와 주문 화면을 고쳐요. 고친 화면은 번호에 따라 상품 목록을 새로 받거나, 로그인 칸을 보여 주거나, 버튼을 잠시 잠가요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/227-fastapi-status-codes/fastapi-status-codes-slides.html) · [PDF 받기](https://axroadmap.com/decks/227-fastapi-status-codes/fastapi-status-codes-slides.pdf) | [FastAPI 26강 · 부하 테스트](../225-fastapi-load-test) | [로컬 LLM 시작하기 1강 · 로컬 LLM은 언제 쓰나요](../180-why-local-llm) |

<!-- /curriculum:top -->

## 학습 목표

- 처음 보는 상황에서 상태 코드를 고르고, 비슷한 다른 번호를 쓰지 않은 이유를 설명해요.
- 400, 422, 409를 구분하고, 품절과 이미 있는 이름에 409를 보내요.
- 401, 403, 404를 구분하고, 다른 사람의 주문은 없는 주문과 똑같이 404로 응답해요.
- 주소를 옮길 때 302와 308이 주문 요청을 어떻게 바꾸는지 직접 확인하고 고쳐요.
- 데이터베이스가 꺼졌을 때 500 대신 503과 `Retry-After`를 보내요.
- 받은 상태 코드에 따라 다시 보낼지, 멈출지, 새로 받을지 정하는 코드를 써요.

## 시작하기 전에

- FastAPI 19강까지 들었다면 따라 할 수 있고, 20~26강은 듣지 않아도 괜찮아요. [6강](../134-fastapi-errors)의 `HTTPException`, [10강](../178-retry-idempotency)의 다시 보내기, [13강](../191-fastapi-auth)의 로그인, [19강](../209-fastapi-deploy-ready)의 연결 풀을 다시 써요.
- 실습 앱은 앞 강의부터 이어 온 주문 앱이에요. 실습과 슬라이드에서는 상품을 상품, 고객을 고객이라고 불러요.
- `my-pg`와 `my-redis` 컨테이너가 켜져 있어야 해요. 꺼져 있으면 `docker start my-pg my-redis`를 쳐요.
- `~/shop-api`는 그대로 두고 새 폴더 `~/practice/shop-codes`와 새 데이터베이스 `codes_demo`, `codes_test`를 써요. 시작 파일은 19강 끝 코드에 주문 화면(`shop.html`, `shop.py`)과 `cards.py`를 더한 거예요.
- 터미널을 두 개 써요. 하나는 서버, 하나는 요청을 보내는 곳이에요. Windows는 Git Bash에서 쳐요.
- 다루지 않아요: 1로 시작하는 번호, 캐시와 304, 410과 412, 오류 본문 표준(RFC 9457), 예외 처리기를 여러 개 쓰는 방법.

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 들어가기 | 1~2 | 표지, 오늘의 순서 |
| 1 · 400 하나로는 모자라요 | 3~6 | 같은 말만 하는 화면, 네 가지 일이 모두 400, 번호를 읽는 쪽 셋, 지금까지 만난 번호 |
| 2 · 질문 네 개로 고르기 | 7~11 | 고르는 차례, FastAPI가 대신 보내는 번호, 카드 다섯 장, `cards.py`, 번호를 이름으로 적기 |
| 3 · 성공과 주소 옮기기 | 12~17 | 200·201·202·204, 204에서 사라지는 값, 302에서 사라진 주문, 308, 옮기는 번호 네 개 |
| 4 · 고객 쪽에서 할 일 | 18~25 | 422·400·409, 세 곳 고치기와 테스트, 다시 보내도 409, 401·403·404, 주문 취소, `responses=` |
| 5 · 서버 쪽에서 할 일 | 26~28 | 데이터베이스를 끄면 500, 503과 `Retry-After`, 500번대를 보낸 쪽 찾기 |
| 6 · 번호를 받는 쪽 | 29~35 | `next_step`, 화면의 `failed`, 앞뒤 화면, 카드 여덟 장, `cards.py` 다시 돌리기, 약속, 자주 하는 실수 |
| 정리 | 36~38 | 막힐 때 보는 표, 언제 쓰는지, 한 장 요약 |

## 핵심 개념

### 실패 안내가 모두 똑같은 상황 (3~5쪽)

쇼핑몰 주문 화면을 맡았는데, 주문이 안 될 때 무엇을 해야 할지 모르겠다는 문의가 들어왔다고 해 볼게요. 상품이 품절됐을 때도, 수량을 0으로 적었을 때도, 로그인이 만료됐을 때도 화면에는 "주문을 고쳐 주세요"만 나와요. 품절된 상품은 주문을 고쳐도 살 수 없고, 로그인이 만료된 사람은 고칠 내용이 없는데도 같은 안내를 봐요.

실습 앱의 서버는 품절된 상품 주문, 없는 상품 주문, 이미 있는 이름으로 가입, 주문이 있는 상품 삭제에 모두 400으로 응답해요. 응답의 `detail`에는 이유가 적혀 있지만 사람이 읽는 글이에요. 화면 코드가 "품절이에요"라는 문구를 비교해서 처리하면, 누군가 문구를 "다 팔렸어요"로 바꾸는 순간 품절 처리가 동작하지 않아요. 실패한 요청을 다시 보내는 프로그램이나 서버 앞에 두는 nginx도 문구 대신 상태 코드를 보고 판단해요.

### 상태 코드를 나누면 달라지는 것 (31~33쪽)

상태 코드는 요청이 어떻게 처리됐는지 알려 주는 세 자리 숫자예요. 이 강의에서는 19강까지 나온 번호에 302, 308, 409를 더해 상황에 맞게 고르는 순서를 정하고, 실습 앱의 서버와 주문 화면을 거기에 맞춰 고쳐요.

| 상황 | 고치기 전 | 고친 뒤 | 받은 쪽이 하는 일 |
| --- | --- | --- | --- |
| 고르는 사이에 품절됐어요 | 400 | 409 | 상품 목록을 새로 받아 품절을 표시해요 |
| 로그인이 만료됐어요 | 401 | 401 | 로그인 칸을 다시 보여 줘요 |
| 데이터베이스가 꺼졌어요 | 500 | 503, `Retry-After: 10` | 10초 동안 버튼을 잠그고 남은 시간을 보여 줘요 |
| 예전 주소로 주문했어요 | 404 | 308 | 새 주소로 같은 주문을 다시 보내요 |

### 번호를 고르는 순서 (7~8쪽)

위에서부터 차례로 확인하다가 "네"가 나오면 그 칸의 번호 가운데서 골라요.

```mermaid
flowchart TB
    A["주소를 옮겼나요?"] -->|"네"| A1["308 완전히 옮김<br/>307 잠깐 옮김"]
    A -->|"아니요"| B["요청한 일을<br/>처리했나요?"]
    B -->|"네"| B1["201 새로 만듦<br/>202 접수만 함<br/>204 본문 없음<br/>200 그 밖"]
    B -->|"아니요"| C["보낸 쪽이<br/>할 일이 있나요?"]:::hot
    C -->|"네"| C1["400 · 401 · 403<br/>404 · 409 · 422<br/>429"]
    C -->|"아니요"| D["기다리면<br/>해결되나요?"]
    D -->|"네"| D1["503<br/>nginx는 502 · 504"]
    D -->|"아니요"| E["500<br/>코드를 고쳐야 함"]
```

500은 직접 고르지 않아도 처리하지 못한 오류가 나면 FastAPI가 보내요. 없는 주소의 404, 지원하지 않는 메서드의 405, 형식이나 범위가 틀린 값의 422, 토큰이 없는 요청의 401도 우리 함수를 실행하기 전에 FastAPI가 보내는 번호예요. 429는 17강에서 로그인 횟수를 제한할 때 썼어요.

### 400, 422, 409 구분하기 (18~21쪽)

세 번호는 서버가 무엇을 확인하다가 문제를 찾았는지에 따라 나눠요. 수량 0은 요청에 적힌 값만 봐도 잘못됐으니 422이고, 99번 상품이 없다는 것은 테이블을 조회해야 알 수 있으니 400이에요. 품절된 상품을 주문한 요청은 형식도 맞고 상품도 있지만 지금 재고 상태와 맞지 않아서 409를 보내요.

헷갈릴 때는 똑같은 주문을 어제 보냈다면 성공했을지 생각해 봐요. 수량 0과 99번 상품은 어제도 실패했을 주문이라 422와 400이고, 품절된 상품은 어제는 살 수 있었으니 409예요. 다만 주소가 가리키는 데이터가 지금 없으면, 어제 있었더라도 404를 보내요.

409를 받으면 같은 요청을 다시 보내도 상태가 바뀌기 전에는 계속 409가 와요. 그래서 주문 화면은 상품 목록을 새로 받고, 가입 화면은 다른 이름을 입력하라고 안내해야 해요. HTTP 표준에 품절은 409라고 적혀 있지는 않고, 이 앱에서 그렇게 정한 거예요.

### 401, 403, 404 구분하기 (22쪽)

401은 누구인지 확인하지 못했다는 뜻이라 다시 로그인하면 해결돼요. 403은 누구인지는 알지만 권한이 없다는 뜻이어서 다시 로그인해도 결과가 같아요.

다른 사람의 주문을 열었을 때 403을 보내면 그 번호의 주문이 있다는 사실이 드러나요. 번호를 1부터 넣어 보면 주문이 몇 건인지도 셀 수 있어요. 이 앱에서는 없는 주문과 다른 사람의 주문에 `detail`까지 똑같은 404를 보내요. 상품은 누구나 볼 수 있으니, 고객이 상품을 지우려고 할 때는 403을 그대로 써요.

### 주소를 옮길 때 302와 308의 차이 (14~17쪽)

예전 앱이 아직 `/order`로 주문을 보내서, 새 주소 `/orders`로 안내하는 302를 붙였다고 해 볼게요. 실습에서 주문을 보내면 200이 오지만 새 주문은 생기지 않아요. 302를 받은 curl이 `POST`를 `GET`으로 바꾸고 본문도 버려서, 주문 대신 주문 목록을 요청했기 때문이에요. HTTP 표준은 예전 브라우저의 동작을 인정해서 301과 302에서 이렇게 바꾸는 것을 허용해요.

주소를 완전히 옮겼으면 301 대신 308, 잠깐 옮겼으면 302 대신 307을 써요. 두 번호는 메서드와 본문을 그대로 유지해요. 308은 브라우저가 저장해 둘 수 있어서 되돌리기 어려우니, 주소를 다시 바꿀 가능성이 있으면 307을 먼저 써요.

### 500번대 번호 구분하기 (26~28쪽)

500을 받으면 담당자는 코드에서 버그를 찾아요. 데이터베이스가 잠깐 꺼졌을 뿐인데 500을 보내면 엉뚱한 곳을 확인하게 되니, 이때는 503을 보내요. `Retry-After: 10`은 10초 뒤에 다시 요청하라고 알려 주는 헤더예요. 번호를 바꿔도 응답은 여전히 5초 뒤에 와요. 19강에서 만든 연결 풀이 5초 동안 연결을 기다리기 때문이에요.

502와 504는 FastAPI 앞에 둔 nginx가 보내는 번호예요. 502는 FastAPI에 연결하지 못했거나 연결이 끊겼을 때, 504는 정해 둔 시간 안에 응답이 오지 않았을 때 나와요. FastAPI에는 기록이 없을 수 있어서 nginx 기록을 먼저 확인해요.

### 장점과 한계 (20쪽, 34쪽)

| 장점 | 한계 |
| --- | --- |
| 화면과 프로그램이 문구를 읽지 않고도 다음에 할 일을 정해요 | 번호만으로는 자세한 이유를 알 수 없어서 `detail`도 함께 적어야 해요 |
| 다시 보낼 요청과 고쳐야 할 요청을 구분해요 | 표준만 보고 하나로 정할 수 없는 상황이 있어서 팀에서 약속을 정해야 해요 |
| 오류가 났을 때 코드, 데이터베이스, nginx 가운데 어디부터 볼지 알 수 있어요 | 이미 쓰는 번호를 바꾸면 테스트와 화면도 고쳐야 해요. 실습에서는 세 곳을 409로 바꾸자 테스트 세 개가 실패해요 |

### 번호를 나눌지 정하는 기준 (34쪽)

받는 쪽이 할 일이 다르면 번호를 나누고, 할 일이 같으면 한 번호로 두고 `detail`에 이유를 적어요. 6강에서는 없는 상품과 품절을 모두 안내 문구로만 보여 줬기 때문에 400 하나로 충분했어요. 지금은 품절일 때 목록을 새로 받아야 해서 409로 나눠요.

품절에는 400과 409가, 본문에 적힌 없는 상품에는 400과 422가 모두 쓰여요. 어느 쪽을 고르든 같은 상황에는 항상 같은 번호를 보내고, 고른 번호를 API 문서에 적어 둬요. 다른 회사의 API를 쓸 때는 그 회사의 문서를 따라요.

## 실습

다 고친 코드는 [완성 파일](./project/)에 있어요. 먼저 직접 고치고 막힐 때만 봐요.

### 1. 새 폴더와 데이터베이스 준비하기

앞 강의의 서버가 켜져 있으면 그 터미널에서 `Ctrl+C`로 먼저 꺼요. 둘 다 8000번 포트를 써요.

[시작 파일](./start/)을 받아요. `.env.example`처럼 점으로 시작하는 파일은 Finder에 안 보여서 명령으로 풀어요. Windows에서 `unzip: command not found`가 나오면 `unzip -o`를 `/c/Windows/System32/tar.exe -xf`로, `-d`를 `-C`로 바꿔 쳐요.

```bash
mkdir -p ~/practice/shop-codes
unzip -o ~/Downloads/227-fastapi-status-codes-start.zip -d ~/practice/shop-codes
cd ~/practice/shop-codes
cp .env.example .env
docker exec my-pg createdb -U postgres codes_demo
docker exec my-pg createdb -U postgres codes_test
docker exec -i my-pg psql -U postgres -d codes_demo < shop.sql
docker exec -i my-pg psql -U postgres -d codes_test < shop.sql
```

`.env`를 열어 `여기에_비밀번호`와 `SECRET_KEY`를 `~/shop-api/.env`에 적은 값으로 바꿔요. 그다음 테스트와 서버를 돌려요. `48 passed`가 나오고 서버가 켜지면 준비가 끝나요.

```bash
uv run pytest
uv run fastapi dev
```

### 2. 상황 카드 먼저 풀어 보기 (9~10쪽)

`cards.py`를 열지 말고, 아래 상황에 번호와 까닭 한 문장을 종이에 적어요.

새 상품 등록 · 매출 보고서 부탁 · 주문 취소 · 수량 0 · 본문의 99번 상품 · 주소의 99번 상품 · 품절된 볼펜 · 완료된 주문 취소 · 기한이 지난 토큰 · 고객이 상품 지우기 · 남의 주문 열기 · 여섯 번째 로그인 · 옮긴 주소 `/order`

두 번째 터미널에서 실제로 보내 봐요. `cards.py`는 `codes_demo`의 표를 처음 상태로 돌린 다음 한 번씩 보내요.

```bash
cd ~/practice/shop-codes
uv run cards.py
```

적은 것과 다른 줄에 표시해요. 품절이 400이고, 405가 셋, 마지막 줄이 404예요. 이 다섯 줄을 오늘 고쳐요.

이제 `cards.py`가 만든 고객 `haneul`로 로그인해요. `복사한_토큰` 자리에 답의 `access_token` 글자를 붙여요. 30분이 지나 401이 나오면 다시 받아요.

```bash
curl localhost:8000/token -d "username=haneul" -d "password=shop-pass-1"
TOKEN=복사한_토큰
```

### 3. 옮긴 주소 이어 주기 (14~16쪽)

`main.py`의 `from fastapi.middleware.cors import CORSMiddleware` 아래에 한 줄을 더해요.

```python
from fastapi.responses import RedirectResponse
```

맨 아래 `@app.get("/")` 위에는 이 함수를 더해요. 일부러 302로 적어요.

```python
@app.post("/order", include_in_schema=False)
def moved():
    return RedirectResponse("/orders", status_code=302)
```

옛 앱처럼 `/order`로 주문해요. `-L`은 알려 준 주소로 따라가라는 뜻이에요.

```bash
curl -i -L localhost:8000/order -H "Authorization: Bearer $TOKEN" --json '{"productId": 1}'
curl localhost:8000/orders -H "Authorization: Bearer $TOKEN"
```

302 다음에 200이 오고, 본문은 주문 목록이에요. 두 번째 줄로 봐도 새 주문이 없어요. `302`를 `308`로 바꾸고 첫 줄을 다시 치면 308 다음에 201이 오고 새 주문이 생겨요. `-X POST`는 붙이지 않아요. 302에서 메서드만 POST로 남고 본문은 빠져서 422가 와요.

### 4. 세 곳을 409로 바꾸기 (19~21쪽, 25쪽)

세 파일에서 아래 글자와 함께 있는 `status_code=400`을 `409`로 바꿔요. `orders.py`에는 400이 하나 더 있는데, 없는 상품을 알리는 번호라서 그대로 둬요.

- `orders.py`: `는 품절이에요`
- `auth.py`: `이미 있는 이름이에요`
- `products.py`: `주문이 있는 상품은 지울 수 없어요`

```bash
uv run pytest
```

`3 failed, 45 passed`예요. 실패한 세 테스트에서 `400`을 `409`로 바꾸고, `test_same_name_is_400`과 `test_sold_out_is_400`은 이름도 바꿔요. 다시 `48 passed`가 되면 돼요.

문서에도 적어요. `orders.py`의 `@router.post("", status_code=201)`을 이렇게 바꾸고 `localhost:8000/docs`에서 `POST /orders`를 열어 409가 생겼는지 봐요.

```python
@router.post("", status_code=201, responses={409: {"description": "그사이 품절된 상품"}})
```

### 5. 주문 하나 보기와 취소 만들기 (22~24쪽)

`orders.py`의 `router = APIRouter(…)` 아래에 내 주문을 찾는 함수를 더해요.

```python
def find_mine(order_id, user, conn):
    sql = f"SELECT {ORDER_COLS}, user_id FROM orders WHERE id = %s"
    order = conn.execute(sql, (order_id,)).fetchone()
    if order is None or (order["user_id"] != user["id"] and not user["isAdmin"]):
        raise HTTPException(status_code=404, detail=f"{order_id}번 주문은 없어요")
    return order
```

`@router.patch("/{order_id}", …)` 위에는 두 기능을 더해요.

```python
@router.get("/{order_id}")
def read_order(
    order_id: int, user=Depends(get_user), conn=Depends(get_conn, scope="function")
) -> Order:
    return find_mine(order_id, user, conn)


@router.delete("/{order_id}", status_code=204)
def cancel_order(
    order_id: int, user=Depends(get_user), conn=Depends(get_conn, scope="function")
):
    find_mine(order_id, user, conn)
    sql = "DELETE FROM orders WHERE id = %s AND status = '접수' RETURNING id"
    if conn.execute(sql, (order_id,)).fetchone() is None:
        raise HTTPException(status_code=409, detail="이미 완료된 주문은 취소할 수 없어요")
```

`uv run cards.py`로 표를 되돌린 다음 한 줄씩 쳐요. 치기 전에 번호를 맞혀 봐요.

```bash
curl -i localhost:8000/orders/3 -H "Authorization: Bearer $TOKEN"
curl -i localhost:8000/orders/3
curl -i localhost:8000/orders/abc -H "Authorization: Bearer $TOKEN"
curl -i -X DELETE localhost:8000/orders/3 -H "Authorization: Bearer $TOKEN"
curl -i -X DELETE localhost:8000/orders/3 -H "Authorization: Bearer $TOKEN"
curl -i -X DELETE localhost:8000/orders/2 -H "Authorization: Bearer $TOKEN"
```

200, 401, 422, 204, 404, 409 순서예요.

### 6. 데이터베이스가 꺼진 때를 503으로 (26~27쪽)

먼저 지금은 어떤지 봐요. 5초쯤 뒤에 500이 와요.

```bash
docker stop my-pg
curl -i localhost:8000/products/1
```

`main.py`의 `RedirectResponse` 줄을 고치고 아래에 한 줄을 더해요.

```python
from fastapi.responses import JSONResponse, RedirectResponse
from psycopg_pool import PoolTimeout
```

`@app.post("/order", …)` 위에는 이 함수를 더해요.

```python
@app.exception_handler(PoolTimeout)
def database_is_down(request, error):
    body = {"detail": "잠시 뒤에 다시 해 주세요"}
    return JSONResponse(body, status_code=503, headers={"Retry-After": "10"})
```

같은 `curl`을 다시 치면 503과 `retry-after: 10`이 와요. 저장할 때 서버가 다시 켜지면서 데이터베이스를 찾으니, 답이 안 오거나 아직 500이면 몇 초 뒤에 다시 쳐요. 끝나면 `docker start my-pg`로 켜요. 켠 뒤 첫 요청은 한 번 더 503일 수 있어요.

### 7. 번호를 받는 쪽 만들기 (29~31쪽)

`next_step.py`를 만들어요. 10강의 `worth_retry`를 키운 함수예요.

```python
def next_step(status):
    if status is None or status in (408, 429) or status >= 500:
        return "기다렸다 다시 보내기"
    if status == 401:
        return "다시 로그인하기"
    if status == 409:
        return "최신 내용 다시 받기"
    if status >= 400:
        return "멈추고 요청 고치기"
    return "그대로 쓰기"
```

300번대는 따라간 다음에 받은 번호를 넣어요. `httpx2`는 `follow_redirects=True`를 켜야 따라가요.

이번에는 화면이에요. `shop.html`에서 `async function failed(res)`를 통째로 바꿔요.

```js
  async function failed(res) {
    if (res.status === 401) {
      login.hidden = false;
      order.hidden = true;
      return say("다시 로그인해 주세요");
    }
    if (res.status === 503) {
      send.disabled = true;
      for (let left = Number(res.headers.get("Retry-After")); left > 0; left--) {
        say(`${left}초 뒤에 다시 주문할 수 있어요`);
        await wait(1000);
      }
      send.disabled = false;
      return say("이제 다시 주문해 주세요");
    }
    if (res.status >= 500) return say("잠시 뒤에 다시 해 주세요");
    if (res.status === 422) return say("수량을 1에서 10 사이로 적어 주세요");
    const { detail } = await res.json();
    if (res.status === 409) {
      await loadProducts();
      return say(`${detail}. 상품 목록을 새로 받았어요`);
    }
    say(detail);
  }
```

`localhost:8000/shop`을 열고 `haneul`과 `shop-pass-1`로 로그인해서 하나씩 해 봐요.

- **품절**: 다른 탭에서 `localhost:8000/docs`를 열고 Authorize에 `boss`, `shop-pass-1`을 넣어요. `PUT /products/3`에 `{"name": "필통", "price": 5500, "soldOut": true}`를 보내요. 주문 화면으로 돌아와 필통을 주문하면 필통 옆에 (품절)이 붙어요.
- **수량**: 수량에 0을 적고 주문해요. 본 다음 1로 돌려요.
- **꺼진 데이터베이스**: `docker stop my-pg` 다음에 주문하면 5초 뒤부터 10초를 세요. 그사이 `docker start my-pg`를 쳐요.
- **끝난 로그인**: 개발자 도구 Console에 `token = "old"`를 치고 주문하면 로그인 칸이 다시 나와요.

`detail`은 500번대와 422를 돌려보낸 다음에 읽어요. nginx가 보낸 502는 본문이 JSON이 아니라서 먼저 읽으면 화면이 멈춰요.

### 8. 카드와 테스트로 마무리하기 (33쪽)

`uv run cards.py`를 다시 돌리면 2번에서 표시한 다섯 줄이 204, 409, 409, 404, 308로 바뀌어요. [완성 파일](./project/)을 받아 압축을 풀고, `project` 폴더의 `test_codes.py`를 `shop-codes` 폴더로 복사해요. `uv run pytest`를 돌리면 `61 passed`예요.

### 변형: 완료된 주문을 접수로 되돌리면

지금은 관리자가 `PATCH /orders/2`에 `{"status": "접수"}`를 보내면 200이에요. 완료된 주문은 되돌릴 수 없다고 정하고, 이때 보낼 번호를 골라 `change_status`를 고쳐 봐요. 없는 주문은 여전히 404여야 해요. 고른 번호와 까닭을 `detail`에 한 문장으로 적어요.

## 명령어 요약

| 쓰는 것 | 하는 일 |
| --- | --- |
| `raise HTTPException(status_code=409, detail="…")` | 지금 상태와 부딪쳤다고 답하기 |
| `RedirectResponse("/orders", status_code=308)` | 메서드와 본문을 지키며 주소 옮기기 |
| `responses={409: {"description": "…"}}` | `/docs`에 실패 번호 적기 |
| `@app.exception_handler(PoolTimeout)` | 이 오류가 나면 모든 주소에서 같은 답 보내기 |
| `headers={"Retry-After": "10"}` | 10초 뒤에 다시 오라고 알리기 |
| `curl -i -L 주소` | 옮긴 주소까지 따라가며 헤더 보기 |

## 문제 해결

| 보이는 것 | 원인 | 해결 |
| --- | --- | --- |
| `405 Method Not Allowed` | 주소는 있는데 그 메서드가 없어요 | `@router.delete("/{order_id}")`를 적고 저장했는지 봐요 |
| `401` `다시 로그인해 주세요` | `$TOKEN`이 비었거나(새 터미널) 30분이 지났어요 | `echo $TOKEN`으로 보고 다시 로그인해요 |
| `.env의 DSN이 codes_demo를 가리키는지 확인해 주세요` | `cards.py`가 다른 데이터베이스를 지우지 않으려고 멈췄어요 | `.env`의 `dbname=codes_demo`를 확인해요 |
| `httpx2.ConnectError` | 서버가 꺼져 있어요 | 다른 터미널에서 `uv run fastapi dev` |
| `relation "users" does not exist` | `shop.sql`을 안 넣었어요 | 실습 1의 `psql` 두 줄을 다시 쳐요 |
| 302인데 `422`가 와요 | `curl`에 `-X POST`를 붙여서 본문 없이 POST가 갔어요 | `-X` 없이 `--json`만 써요 |
| `StarletteDeprecationWarning` | 422의 옛 이름을 썼어요 | `HTTP_422_UNPROCESSABLE_CONTENT`로 적어요 |

## 강사용

```bash
python3 tools/demo.py
python3 tools/gen.py slides && python3 tools/practice.py
node ../tools/build_player.js slides fastapi-status-codes-slides.html
```

- `demo.py`는 `start`와 `project`를 임시 폴더에 복사해 실제 서버를 켜고, 데이터베이스를 껐다 켜요. 따로 만든 컨테이너에서만 돌려야 해요. 컨테이너를 만드는 명령과 환경 변수는 `demo.py` 맨 위에 적어 두었어요.
- 버전: Python 3.15.3, FastAPI 0.168.3, Starlette 1.11.2, uvicorn 0.58.0, psycopg 3.3.10, psycopg-pool 3.3.4, PostgreSQL 18.7, Redis 8, curl 8.5.0. 2026년 12월 30일에 Linux에서 실행했어요. Mac과 Windows에서는 돌려 보지 못했어요.
- 주문 화면의 글은 `tools/shop.js`가 `shop.html`을 실제 서버에 붙여 `jsdom`(가짜 화면)에서 돌리고 옮긴 거예요. 진짜 브라우저로는 아직 보지 못했어요. 슬라이드의 화면 그림은 그 글로 다시 그렸어요.
- 302에서 `POST`가 `GET`으로 바뀌는 것은 curl 8.5.0과 Node.js 22의 `fetch`로 봤어요. `httpx2`는 따로 켜지 않으면 따라가지 않아요.
- 502와 504는 다시 돌리지 않았어요. [Docker와 데이터베이스 3강](../31-nginx-basics)에서 찍은 화면이 있어요.
- 근거: [RFC 9110](https://www.rfc-editor.org/rfc/rfc9110.html) 15절, FastAPI 문서의 [응답 상태 코드](https://fastapi.tiangolo.com/tutorial/response-status-code/), [오류 다루기](https://fastapi.tiangolo.com/tutorial/handling-errors/), [문서에 다른 응답 더하기](https://fastapi.tiangolo.com/advanced/additional-responses/). 2026년 12월 30일에 봤어요.

---

<!-- curriculum:nav -->

[← 이전: FastAPI 26강 · 부하 테스트](../225-fastapi-load-test) · [커리큘럼](../README.md) · [다음: 로컬 LLM 시작하기 1강 · 로컬 LLM은 언제 쓰나요 →](../180-why-local-llm)

<!-- /curriculum:nav -->
