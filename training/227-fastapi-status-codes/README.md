# FastAPI 27강 · 상황에 맞는 상태 코드 고르기

> 19강까지 나온 상태 코드에 302, 308, 409를 더하고, 상황에 맞는 코드를 고르는 순서를 정해요. 그 순서대로 실습 앱의 서버를 고쳐요. 주문 화면도 받은 상태 코드에 따라 상품 목록을 새로 받거나, 로그인 화면을 다시 보여 주거나, 주문 버튼을 잠시 잠그게 바꿔요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/227-fastapi-status-codes/fastapi-status-codes-slides.html) · [PDF 받기](https://axroadmap.com/decks/227-fastapi-status-codes/fastapi-status-codes-slides.pdf) | [FastAPI 26강 · 부하 테스트](../225-fastapi-load-test) | [FastAPI 28강 · 보낸 필드만 고치기](../228-fastapi-partial-update) |

<!-- /curriculum:top -->

## 학습 목표

- 처음 보는 상황에서 상태 코드를 고르고, 비슷한 다른 코드를 쓰지 않은 이유를 설명해요.
- 400, 422, 409를 구분하고, 품절된 상품을 주문하거나 이미 있는 이름으로 가입하면 409로 응답해요.
- 401, 403, 404를 구분하고, 다른 고객의 주문을 열면 없는 주문과 똑같이 404로 응답해요.
- 주소를 옮길 때 302와 308이 주문 요청을 어떻게 바꾸는지 직접 확인하고, 주문이 사라지지 않게 고쳐요.
- 데이터베이스가 꺼졌을 때 500 대신 503과 `Retry-After`를 보내요.
- 받은 상태 코드에 따라 요청을 다시 보낼지, 멈출지, 데이터를 새로 받을지 정하는 코드를 써요.

## 시작하기 전에

- FastAPI 19강까지 들었으면 따라 할 수 있고, 20~26강은 듣지 않아도 괜찮아요. [6강](../134-fastapi-errors)의 `HTTPException`, [10강](../178-retry-idempotency)의 재시도, [13강](../191-fastapi-auth)의 로그인, [19강](../209-fastapi-deploy-ready)의 연결 풀을 다시 써요.
- 실습 앱은 앞 강의부터 이어 온 쇼핑몰의 주문 앱이에요. 시작 파일은 19강 완성 코드에 주문 화면(`shop.html`, `shop.py`)과 `cards.py`를 더한 거예요.
- `my-pg`와 `my-redis` 컨테이너가 필요해요. 꺼져 있으면 `docker start my-pg my-redis`를 실행해요.
- `~/shop-api`는 그대로 두고 새 폴더 `~/practice/shop-codes`와 새 데이터베이스 `codes_demo`, `codes_test`를 써요.
- 터미널은 서버를 실행할 창과 요청을 보낼 창, 두 개를 열어요. Windows에서는 Git Bash를 써요.
- 1로 시작하는 상태 코드, 캐시와 304, 410과 412는 다루지 않아요. 오류 본문의 모양과 예외 처리기를 여러 개 쓰는 방법은 [30강](../230-fastapi-error-format)에서 배워요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 들어가기 | 1~2 | 표지, 오늘의 순서 |
| 1 · 400 하나로는 부족한 이유 | 3~6 | 똑같은 실패 안내, 400으로 응답하는 네 가지 상황, 상태 코드를 읽는 프로그램, 지금까지 나온 상태 코드 |
| 2 · 질문 네 개로 고르기 | 7~11 | 고르는 순서, FastAPI가 대신 보내는 코드, 카드 다섯 장, `cards.py`, 이름으로 적기 |
| 3 · 성공 응답과 주소 옮기기 | 12~17 | 200·201·202·204, 204에서 빠지는 본문, 302에서 사라진 주문, 308, 주소를 옮기는 코드 네 개 |
| 4 · 400번대 구분하기 | 18~25 | 422·400·409, 세 곳 고치기와 테스트, 다시 보내도 409, 401·403·404, 주문 취소, `responses=` |
| 5 · 500번대 구분하기 | 26~28 | 데이터베이스를 끄면 500, 503과 `Retry-After`, 500번대를 보낸 서버 찾기 |
| 6 · 상태 코드를 받는 쪽 고치기 | 29~35 | `next_step`, 화면의 `failed`, 고친 뒤의 화면, 카드 여덟 장, `cards.py` 다시 실행하기, 팀에서 정할 규칙, 자주 하는 실수 |
| 정리 | 36~38 | 막힐 때 보는 표, 상황별 상태 코드, 한 장 요약 |

## 핵심 개념

### 실패 안내가 모두 똑같은 상황 (3~5쪽)

주문이 안 되는데 무엇을 해야 할지 모르겠다는 문의가 쇼핑몰 고객센터에 들어왔어요. 상품이 품절됐을 때도, 수량을 0으로 적었을 때도, 로그인이 만료됐을 때도 화면에는 "주문을 고쳐 주세요"만 나와요. 품절된 상품은 주문을 고쳐도 살 수 없고, 로그인이 만료된 고객은 주문 내용에서 고칠 것이 없어요.

실습 앱의 서버는 품절된 상품이나 없는 상품을 주문할 때, 이미 있는 이름으로 가입할 때, 주문이 있는 상품을 삭제할 때 모두 400으로 응답해요. 응답의 `detail`에 이유가 적혀 있지만 사람이 읽으라고 쓴 문장이에요. 화면 코드가 "품절이에요"라는 문구를 비교해서 처리하면, 누군가 문구를 "다 팔렸어요"로 바꾸는 순간 품절 처리가 동작하지 않아요. 실패한 요청을 다시 보내는 프로그램이나 서버 앞에 두는 nginx도 문구 대신 상태 코드를 보고 판단해요.

### 상태 코드를 나누면 달라지는 것 (31~33쪽)

상태 코드는 요청이 어떻게 처리됐는지 알려 주는 세 자리 숫자예요. 실습에서는 401만 그대로 두고 나머지 세 응답을 아래처럼 고쳐요. 주문 화면은 상태 코드에 따라 다르게 동작하게 만들어요.

| 상황 | 고치기 전 | 고친 뒤 | 받은 쪽이 하는 일 |
| --- | --- | --- | --- |
| 상품을 고르는 사이에 품절됐어요 | 400 | 409 | 상품 목록을 새로 받아 품절을 표시해요 |
| 로그인이 만료됐어요 | 401 | 401 | 로그인 화면을 다시 보여 줘요 |
| 데이터베이스가 꺼졌어요 | 500 | 503, `Retry-After: 10` | 10초 동안 버튼을 잠그고 남은 시간을 보여 줘요 |
| 예전 주소로 주문했어요 | 404 | 308 | 새 주소로 같은 주문을 다시 보내요 |

### 상태 코드를 고르는 순서 (7~8쪽)

위에서부터 차례로 확인하다가 "네"가 나오면, 화살표가 가리키는 코드 가운데서 골라요.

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

500은 우리가 고르지 않아요. 처리하지 못한 오류가 나면 FastAPI가 보내요. 없는 주소의 404, 지원하지 않는 메서드의 405, 형식이나 범위가 틀린 값의 422, 토큰이 없는 요청의 401도 우리 함수가 실행되기 전에 FastAPI가 보내요. 429는 17강에서 로그인 횟수를 제한할 때 썼어요.

### 400, 422, 409 구분하기 (18~21쪽)

세 코드는 서버가 무엇을 확인하다가 문제를 찾았는지에 따라 나눠요. 수량 0은 요청에 적힌 값만 봐도 잘못됐으니 422예요. 99번 상품이 없다는 것은 테이블을 조회해야 알 수 있으니 400이에요. 품절된 상품을 주문한 요청은 형식도 맞고 상품도 있지만, 지금 재고 상태와 맞지 않아서 409를 보내요.

헷갈릴 때는 똑같은 주문을 어제 보냈다면 성공했을지 생각해 보면 돼요. 수량 0과 99번 상품은 어제도 실패했을 주문이라 422와 400이고, 품절된 상품은 어제는 살 수 있었으니 409예요. 다만 주소가 가리키는 데이터가 지금 없으면, 어제 있었더라도 404를 보내요.

409를 받은 요청은 상태가 바뀌기 전까지 다시 보내도 계속 409예요. 그래서 주문 화면은 상품 목록을 새로 받고, 가입 화면은 다른 이름을 입력하라고 안내해야 해요. HTTP 표준에 품절은 409라고 적혀 있지는 않아요. 이 앱에서 그렇게 정한 거예요.

### 401, 403, 404 구분하기 (22쪽)

401은 누구인지 확인하지 못했다는 뜻이라 다시 로그인하면 해결돼요. 403은 누구인지는 알지만 권한이 없다는 뜻이라 다시 로그인해도 결과가 같아요.

다른 고객의 주문을 열었을 때 403을 보내면 그 번호의 주문이 있다는 사실이 드러나요. 주문 번호를 1부터 하나씩 넣어 보면 주문이 모두 몇 건인지도 셀 수 있어요. 그래서 이 앱은 없는 주문과 다른 고객의 주문에 `detail`까지 똑같은 404를 보내요. 상품은 누구나 볼 수 있어서 숨길 필요가 없으니, 고객이 상품을 삭제하려고 하면 403을 보내요.

### 주소를 옮길 때 302와 308의 차이 (14~17쪽)

예전 버전의 앱은 아직 `/order`로 주문을 보내요. 새 주소 `/orders`로 안내하려고 302를 붙이면, 주문을 보냈을 때 200이 오는데도 새 주문은 생기지 않아요. 302를 받은 curl이 `POST`를 `GET`으로 바꾸고 본문도 버려서, 주문 대신 주문 목록을 요청했기 때문이에요. HTTP 표준은 예전 브라우저들의 동작을 고려해서 301과 302를 받으면 이렇게 바꿔도 된다고 허용해요.

주소를 완전히 옮겼으면 301 대신 308, 잠깐 옮겼으면 302 대신 307을 써요. 두 코드는 메서드와 본문을 그대로 유지해요. 308은 브라우저가 저장해 둘 수 있어서 되돌리기 어려워요. 주소를 다시 바꿀 가능성이 있으면 307을 먼저 써요.

### 500번대 구분하기 (26~28쪽)

500을 받은 담당자는 코드에서 버그를 찾아요. 데이터베이스가 잠깐 꺼졌을 뿐인데 500을 보내면 엉뚱한 곳을 확인하게 되니, 이때는 503을 보내요. `Retry-After: 10`은 10초 뒤에 다시 요청하라고 알려 주는 헤더예요. 상태 코드를 바꿔도 응답은 여전히 5초 뒤에 와요. 19강에서 만든 연결 풀이 연결을 5초 동안 기다리기 때문이에요.

502와 504는 FastAPI 앞에 둔 nginx가 보내요. FastAPI에 연결하지 못했거나 연결이 끊기면 502, 정해 둔 시간 안에 응답이 오지 않으면 504예요. FastAPI에는 로그가 없을 수 있어서 nginx 로그를 먼저 확인해요.

### 장점과 한계 (20쪽, 34쪽)

| 장점 | 한계 |
| --- | --- |
| 화면과 프로그램이 문구를 읽지 않고도 다음에 할 일을 정해요 | 상태 코드만으로는 자세한 이유를 알 수 없어서 `detail`도 함께 적어야 해요 |
| 다시 보낼 요청과 고쳐야 할 요청을 구분해요 | 표준만 보고 하나로 정할 수 없는 상황이 있어서 팀에서 규칙을 정해야 해요 |
| 오류가 났을 때 코드, 데이터베이스, nginx 가운데 어디부터 볼지 알 수 있어요 | 이미 쓰던 상태 코드를 바꾸면 테스트와 화면도 고쳐야 해요. 실습에서는 세 곳을 409로 바꾸자 테스트 세 개가 실패해요 |

### 상태 코드를 나눌지 정하는 기준 (34쪽)

받는 쪽이 할 일이 다르면 상태 코드를 나누고, 할 일이 같으면 하나로 두고 `detail`에 이유를 적어요. 6강에서는 없는 상품이든 품절이든 화면에 안내 문구만 보여 줬기 때문에 400 하나로 충분했어요. 지금은 품절일 때 상품 목록을 새로 받아야 해서 409로 나눠요.

실무에서는 품절에 400을 쓰는 API도, 409를 쓰는 API도 있어요. 본문에 적힌 상품이 없을 때도 400과 422를 모두 써요. 어느 쪽을 고르든 같은 상황에는 항상 같은 코드를 보내고, API 문서에도 적어 둬요. 다른 회사의 API를 쓸 때는 그 회사의 문서를 따라요.

## 실습

완성한 코드는 [완성 파일](./project/)에 있어요. 먼저 직접 고쳐 보고 막힐 때만 열어 보세요.

### 1. 새 폴더와 데이터베이스 준비하기

앞 강의의 서버가 실행 중이면 그 터미널에서 `Ctrl+C`로 먼저 종료해요. 두 서버가 모두 8000번 포트를 쓰기 때문이에요.

[시작 파일](./start/)을 받아요. `.env.example`처럼 점으로 시작하는 파일은 Finder에 보이지 않아서 명령으로 압축을 풀어요. Windows에서 `unzip: command not found`가 나오면 `unzip -o`를 `/c/Windows/System32/tar.exe -xf`로, `-d`를 `-C`로 바꿔서 실행해요.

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

`.env`를 열어 `여기에_비밀번호`와 `SECRET_KEY`를 `~/shop-api/.env`에 적은 값으로 바꿔요. 그다음 테스트와 서버를 차례로 실행해요. `48 passed`가 나오고 서버가 켜지면 준비가 끝나요.

```bash
uv run pytest
uv run fastapi dev
```

### 2. 상황 카드 먼저 풀어 보기 (9~10쪽)

`cards.py`를 열지 말고, 아래 상황마다 상태 코드와 고른 이유 한 문장을 종이에 적어 보세요.

새 상품 등록 · 매출 보고서 요청 · 주문 취소 · 수량 0 · 본문의 99번 상품 · 주소의 99번 상품 · 품절된 볼펜 · 완료된 주문 취소 · 기한이 지난 토큰 · 고객이 상품 삭제하기 · 다른 고객의 주문 열기 · 여섯 번째 로그인 · 옮긴 주소 `/order`

이제 두 번째 터미널에서 실제로 보내요. `cards.py`는 `codes_demo`의 테이블을 처음 상태로 되돌린 다음 상황마다 요청을 하나씩 보내요.

```bash
cd ~/practice/shop-codes
uv run cards.py
```

적은 것과 다른 줄에 표시해요. 품절된 볼펜은 400, 주문 취소 두 줄과 다른 고객의 주문은 405, 마지막 줄의 옮긴 주소는 404로 나와요. 이 다섯 줄을 앞으로 고쳐요.

`cards.py`가 만든 고객 `haneul`로 로그인해요. `복사한_토큰` 자리에는 응답의 `access_token` 값을 붙여 넣어요. 30분이 지나 401이 나오면 토큰을 다시 받아요.

```bash
curl localhost:8000/token -d "username=haneul" -d "password=shop-pass-1"
TOKEN=복사한_토큰
```

### 3. 옮긴 주소로 연결하기 (14~16쪽)

`main.py`의 `from fastapi.middleware.cors import CORSMiddleware` 아래에 한 줄을 추가해요.

```python
from fastapi.responses import RedirectResponse
```

파일 끝에 있는 `@app.get("/")` 위에는 아래 함수를 추가해요. 문제를 직접 보려고 일부러 302로 적어요.

```python
@app.post("/order", include_in_schema=False)
def moved():
    return RedirectResponse("/orders", status_code=302)
```

예전 앱처럼 `/order`로 주문해요. `-L`은 서버가 알려 준 주소로 이어서 요청하는 옵션이에요.

```bash
curl -i -L localhost:8000/order -H "Authorization: Bearer $TOKEN" --json '{"productId": 1}'
curl localhost:8000/orders -H "Authorization: Bearer $TOKEN"
```

302 다음에 200이 오고, 본문은 주문 목록이에요. 두 번째 명령으로 확인해도 새 주문이 없어요. `302`를 `308`로 바꾸고 첫 번째 명령을 다시 실행하면 308 다음에 201이 오고 새 주문이 생겨요. `-X POST`는 붙이지 마세요. 302를 받은 뒤에도 메서드는 POST인데 본문만 빠져서 422가 와요.

### 4. 세 곳을 409로 바꾸기 (19~21쪽, 25쪽)

세 파일에서 아래 문구와 함께 있는 `status_code=400`을 `409`로 바꿔요. `orders.py`에는 400이 하나 더 있는데, 없는 상품을 주문했을 때 보내는 코드라서 그대로 둬요.

- `orders.py`: `상품은 품절이에요`
- `auth.py`: `이미 있는 이름이에요`
- `products.py`: `주문이 있는 상품은 지울 수 없어요`

```bash
uv run pytest
```

`3 failed, 45 passed`가 나와요. 실패한 세 테스트에서 `400`을 `409`로 바꾸고, `test_same_name_is_400`과 `test_sold_out_is_400`은 이름도 바꿔요. 다시 실행해서 `48 passed`가 나오면 돼요.

API 문서에도 409를 적어요. `orders.py`의 `@router.post("", status_code=201)`을 아래처럼 바꾸고, `localhost:8000/docs`에서 `POST /orders`를 열어 409가 생겼는지 확인해요.

```python
@router.post("", status_code=201, responses={409: {"description": "그사이 품절된 상품"}})
```

### 5. 주문 조회와 취소 만들기 (22~24쪽)

`orders.py`의 `router = APIRouter(…)` 아래에 내 주문을 찾는 함수를 추가해요.

```python
def find_mine(order_id, user, conn):
    sql = f"SELECT {ORDER_COLS}, user_id FROM orders WHERE id = %s"
    order = conn.execute(sql, (order_id,)).fetchone()
    if order is None or (order["user_id"] != user["id"] and not user["isAdmin"]):
        raise HTTPException(status_code=404, detail=f"{order_id}번 주문은 없어요")
    return order
```

`@router.patch("/{order_id}", …)` 위에는 주문 하나를 조회하는 함수와 취소하는 함수를 추가해요.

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

`uv run cards.py`로 테이블을 되돌린 다음 한 줄씩 실행해요. 실행하기 전에 어떤 상태 코드가 올지 맞혀 보세요.

```bash
curl -i localhost:8000/orders/3 -H "Authorization: Bearer $TOKEN"
curl -i localhost:8000/orders/3
curl -i localhost:8000/orders/abc -H "Authorization: Bearer $TOKEN"
curl -i -X DELETE localhost:8000/orders/3 -H "Authorization: Bearer $TOKEN"
curl -i -X DELETE localhost:8000/orders/3 -H "Authorization: Bearer $TOKEN"
curl -i -X DELETE localhost:8000/orders/2 -H "Authorization: Bearer $TOKEN"
```

차례로 200, 401, 422, 204, 404, 409가 와요.

### 6. 데이터베이스가 꺼지면 503 보내기 (26~27쪽)

고치기 전에는 어떻게 응답하는지 먼저 확인해요. 5초쯤 뒤에 500이 와요.

```bash
docker stop my-pg
curl -i localhost:8000/products/1
```

`main.py`의 `RedirectResponse` 줄을 고치고 아래에 한 줄을 추가해요.

```python
from fastapi.responses import JSONResponse, RedirectResponse
from psycopg_pool import PoolTimeout
```

`@app.post("/order", …)` 위에는 아래 함수를 추가해요.

```python
@app.exception_handler(PoolTimeout)
def database_is_down(request, error):
    body = {"detail": "잠시 뒤에 다시 해 주세요"}
    return JSONResponse(body, status_code=503, headers={"Retry-After": "10"})
```

같은 `curl`을 다시 실행하면 503과 `retry-after: 10`이 와요. 파일을 저장하면 서버가 다시 시작되면서 데이터베이스에 연결하려고 해요. 응답이 없거나 아직 500이면 몇 초 뒤에 다시 실행해요. 확인이 끝나면 `docker start my-pg`로 컨테이너를 켜요. 켠 뒤 첫 요청은 한 번 더 503일 수 있어요.

### 7. 상태 코드를 받는 쪽 고치기 (29~31쪽)

`next_step.py`를 만들어요. 10강의 `worth_retry`에 401과 409를 추가하고, `True`와 `False` 대신 할 일을 반환하게 바꾼 함수예요.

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

300번대를 받으면 새 주소로 다시 요청한 다음, 마지막에 받은 상태 코드를 넣어요. `httpx2`는 `follow_redirects=True`를 적어야 새 주소로 요청해요.

주문 화면도 고쳐요. `shop.html`의 `async function failed(res)`를 통째로 바꿔요.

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

`localhost:8000/shop`을 열고 `haneul`과 `shop-pass-1`로 로그인해서 하나씩 확인해요.

- **품절**: 다른 탭에서 `localhost:8000/docs`를 열고 Authorize에 `boss`, `shop-pass-1`을 넣어요. `PUT /products/3`에 `{"name": "필통", "price": 5500, "soldOut": true}`를 보내요. 주문 화면으로 돌아와 필통을 주문하면 목록의 필통 옆에 (품절)이 붙어요.
- **수량**: 수량에 0을 적고 주문해요. 안내를 확인한 다음 1로 되돌려요.
- **꺼진 데이터베이스**: `docker stop my-pg`를 실행하고 주문하면, 5초쯤 뒤에 화면이 10초를 세기 시작해요. 그사이 `docker start my-pg`를 실행해요.
- **만료된 로그인**: 개발자 도구 Console에서 `token = "old"`를 실행하고 주문하면 로그인 화면이 다시 나와요.

`detail`은 500번대와 422를 먼저 처리한 다음에 읽어요. nginx가 보낸 502는 본문이 JSON이 아니라서, `res.json()`을 먼저 호출하면 오류가 나고 안내가 나오지 않아요.

### 8. 카드와 테스트로 마무리하기 (33쪽)

`uv run cards.py`를 다시 실행하면 2번에서 표시한 다섯 줄이 204, 409, 409, 404, 308로 바뀌어요. [완성 파일](./project/)을 받아 압축을 풀고, `project` 폴더의 `test_codes.py`를 `shop-codes` 폴더로 복사해요. `uv run pytest`를 실행하면 `61 passed`가 나와요.

### 변형: 완료된 주문을 접수로 되돌리는 요청 막기

지금은 관리자가 `PATCH /orders/2`에 `{"status": "접수"}`를 보내면 200이 와요. 완료된 주문은 되돌릴 수 없다고 정하고, 이때 보낼 상태 코드를 골라 `change_status`를 고쳐 보세요. 없는 주문에는 여전히 404를 보내야 해요. 되돌릴 수 없는 이유는 `detail`에 한 문장으로 적어요.

## 명령어 요약

| 코드나 명령 | 하는 일 |
| --- | --- |
| `raise HTTPException(status_code=409, detail="…")` | 지금 상태와 맞지 않는 요청이라고 응답하기 |
| `RedirectResponse("/orders", status_code=308)` | 메서드와 본문을 유지하면서 새 주소로 보내기 |
| `responses={409: {"description": "…"}}` | `/docs`에 실패할 때의 상태 코드 적기 |
| `@app.exception_handler(PoolTimeout)` | 어느 주소에서든 이 오류가 나면 같은 응답 보내기 |
| `headers={"Retry-After": "10"}` | 10초 뒤에 다시 요청하라고 알리기 |
| `curl -i -L 주소` | 옮긴 주소까지 이어서 요청하고 헤더 보기 |

## 문제 해결

| 증상 | 원인 | 해결 |
| --- | --- | --- |
| `405 Method Not Allowed` | 주소는 있는데 그 메서드를 처리하는 함수가 없어요 | `@router.delete("/{order_id}")`를 적고 저장했는지 확인해요 |
| `401` `다시 로그인해 주세요` | 새 터미널이라 `$TOKEN`이 비었거나 30분이 지났어요 | `echo $TOKEN`으로 확인하고 다시 로그인해요 |
| `.env의 DSN이 codes_demo를 가리키는지 확인해 주세요` | 다른 데이터베이스의 데이터를 지우지 않으려고 `cards.py`가 멈췄어요 | `.env`의 `dbname=codes_demo`를 확인해요 |
| `httpx2.ConnectError` | 서버가 꺼져 있어요 | 다른 터미널에서 `uv run fastapi dev`를 실행해요 |
| `relation "users" does not exist` | `shop.sql`을 실행하지 않았어요 | 실습 1의 `psql` 두 줄을 다시 실행해요 |
| 302 다음에 `422`가 와요 | `curl`에 `-X POST`를 붙여서 본문 없이 POST 요청을 보냈어요 | `-X` 없이 `--json`만 써요 |
| `StarletteDeprecationWarning` | 422의 예전 이름을 썼어요 | `HTTP_422_UNPROCESSABLE_CONTENT`로 바꿔요 |

## 강사용

```bash
python3 tools/demo.py
python3 tools/gen.py slides && python3 tools/practice.py
node ../tools/build_player.js slides fastapi-status-codes-slides.html
```

- `demo.py`는 `start`와 `project`를 임시 폴더에 복사해 실제 서버를 실행하고, 데이터베이스를 껐다 켜요. 그래서 따로 만든 컨테이너에서만 실행해야 해요. 컨테이너를 만드는 명령과 환경 변수는 `demo.py` 맨 위에 적어 두었어요.
- 버전: Python 3.15.3, FastAPI 0.168.3, Starlette 1.11.2, uvicorn 0.58.0, psycopg 3.3.10, psycopg-pool 3.3.4, PostgreSQL 18.7, Redis 8, curl 8.5.0. 2026년 12월 30일에 Linux에서 실행했어요. Mac과 Windows에서는 실행해 보지 못했어요.
- 주문 화면의 문구는 `tools/shop.js`가 실제 서버의 `shop.html`을 `jsdom`(브라우저를 흉내 내는 도구)에서 실행해 얻은 결과예요. 실제 브라우저에서는 아직 확인하지 못했어요. 슬라이드의 화면은 이 문구로 다시 그렸어요.
- 302에서 `POST`가 `GET`으로 바뀌는 것은 curl 8.5.0과 Node.js 22의 `fetch`로 확인했어요. `httpx2`는 따로 설정하지 않으면 새 주소로 요청하지 않아요.
- 502와 504는 다시 실행하지 않았어요. [Docker와 데이터베이스 3강](../31-nginx-basics)에 실행한 화면이 있어요.
- 근거: [RFC 9110](https://www.rfc-editor.org/rfc/rfc9110.html) 15절, FastAPI 문서의 [응답 상태 코드](https://fastapi.tiangolo.com/tutorial/response-status-code/), [오류 다루기](https://fastapi.tiangolo.com/tutorial/handling-errors/), [문서에 다른 응답 더하기](https://fastapi.tiangolo.com/advanced/additional-responses/). 2026년 12월 30일에 봤어요.

---

<!-- curriculum:nav -->

[← 이전: FastAPI 26강 · 부하 테스트](../225-fastapi-load-test) · [커리큘럼](../README.md) · [다음: FastAPI 28강 · 보낸 필드만 고치기 →](../228-fastapi-partial-update)

<!-- /curriculum:nav -->
