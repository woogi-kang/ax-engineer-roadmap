# FastAPI 27강 · 상황에 맞는 상태 코드 고르기

> FastAPI 과목의 마무리 강의예요. 품절이어도, 수량이 틀려도, 로그인이 끝나도 "주문을 고쳐 주세요"만 말하는 주문 화면에서 시작해요. 19강까지 만난 번호를 모두 꺼내 놓고 질문 네 개로 고르는 연습을 한 다음, 번호만 보고도 화면이 할 일을 아는 카페 API로 고쳐요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/227-fastapi-status-codes/fastapi-status-codes-slides.html) · [PDF 받기](https://axroadmap.com/decks/227-fastapi-status-codes/fastapi-status-codes-slides.pdf) | [FastAPI 19강 · 배포 준비](../209-fastapi-deploy-ready) | [로컬 LLM 시작하기 1강 · 로컬 LLM은 언제 쓰나요](../180-why-local-llm) |

<!-- /curriculum:top -->

## 학습 목표

- 처음 보는 상황에서 질문 네 개로 상태 코드를 고르고, 왜 다른 번호가 아닌지 한 문장으로 말해요.
- 400, 422, 409를 가르고, 품절과 겹친 이름을 409로 바꿔요.
- 401, 403, 404를 가르고, 남의 주문을 404로 숨겨요.
- 주소를 옮길 때 302와 308이 주문을 어떻게 바꾸는지 직접 보고 고쳐요.
- 데이터베이스가 꺼진 때를 500 대신 503과 `Retry-After`로 알려요.
- 번호를 받은 프로그램과 화면이 다시 보낼지, 멈출지, 새로 받을지 정하게 해요.

## 시작하기 전에

- FastAPI 19강까지 배운 것으로 써요. 20~26강은 안 들었어도 돼요. 특히 [6강](../134-fastapi-errors)의 `HTTPException`, [10강](../178-retry-idempotency)의 다시 보내기, [13강](../191-fastapi-auth)의 로그인, [19강](../209-fastapi-deploy-ready)의 연결 풀이 나와요.
- `my-pg`와 `my-redis` 컨테이너가 켜져 있어야 해요. 꺼져 있으면 `docker start my-pg my-redis`를 쳐요.
- `~/cafe-api`는 그대로 두고 새 폴더 `~/practice/cafe-codes`와 새 데이터베이스 `codes_demo`, `codes_test`를 써요. 시작 파일은 19강 끝 코드에 주문 화면(`shop.html`, `shop.py`)과 `cards.py`를 더한 거예요.
- 터미널을 두 개 써요. 하나는 서버, 하나는 요청을 보내는 곳이에요. Windows는 Git Bash에서 쳐요.
- 다루지 않아요: 1로 시작하는 번호, 캐시와 304, 410과 412, 오류 본문 표준(RFC 9457), 예외 처리기를 여러 개 쓰는 방법.

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 들어가기 | 1~2 | 표지, 오늘의 순서 |
| 1 · 400 하나로는 모자라요 | 3~6 | 같은 말만 하는 화면, 네 가지 일이 모두 400, 번호를 읽는 쪽 셋, 지금까지 만난 번호 |
| 2 · 질문 네 개로 고르기 | 7~11 | 고르는 차례, FastAPI가 대신 보내는 번호, 카드 다섯 장, `cards.py`, 번호를 이름으로 적기 |
| 3 · 성공과 주소 옮기기 | 12~17 | 200·201·202·204, 204에서 사라지는 값, 302에서 사라진 주문, 308, 옮기는 번호 네 개 |
| 4 · 손님 쪽에서 할 일 | 18~25 | 422·400·409, 세 곳 고치기와 테스트, 다시 보내도 409, 401·403·404, 주문 취소, `responses=` |
| 5 · 서버 쪽에서 할 일 | 26~28 | 데이터베이스를 끄면 500, 503과 `Retry-After`, 500번대를 보낸 쪽 찾기 |
| 6 · 번호를 받는 쪽 | 29~35 | `next_step`, 화면의 `failed`, 앞뒤 화면, 카드 여덟 장, `cards.py` 다시 돌리기, 약속, 자주 하는 실수 |
| 정리 | 36~38 | 막힐 때 보는 표, 언제 쓰는지, 한 장 요약 |

## 핵심 개념

### detail에 다 적어 두었는데 번호가 왜 필요한가요? (3~5쪽)

`detail`은 사람이 읽는 글이에요. 화면이 `"라떼는 품절이에요"`라는 글자를 보고 갈래를 정하면, 문구를 "다 팔렸어요"로 바꾼 날 화면이 깨져요. 10강의 다시 보내는 프로그램과 클라우드도 한국어를 읽지 않아요. 글은 사람에게, 번호는 프로그램에게 하는 말이에요.

### 번호는 어떤 차례로 고르나요? (7쪽)

위에서부터 묻고, 네가 나오면 멈춰요.

| 차례 | 질문 | 네라면 |
| --- | --- | --- |
| 1 | 주소를 옮겼나요? | 아주 옮겼으면 308, 잠깐이면 307 |
| 2 | 부탁받은 일을 했나요? | 새로 만들었으면 201, 받아만 뒀으면 202, 돌려줄 것이 없으면 204, 그 밖에는 200 |
| 3 | 손님 쪽에서 할 일이 있나요? | 로그인 401, 권한 없음 403, 주소의 것이 없음 404, 모양 422, 값 400, 지금 상태와 부딪침 409, 너무 잦음 429 |
| 4 | 기다리면 풀리나요? | 우리 서버가 잠깐 못 하면 503, 앞에 선 nginx가 보내면 502나 504 |

모두 아니라면 우리 코드를 고쳐야 하는 500이에요. 500은 고르지 않아도 처리하지 못한 오류가 나면 저절로 나가요. FastAPI가 대신 보내는 번호도 있어요. 없는 주소 404, 못 하는 메서드 405, 틀린 모양 422, 토큰 없는 요청 401은 함수가 시작되기 전에 나가요(8쪽).

### 품절은 400인가요, 409인가요? (18~21쪽)

6강에서는 400으로 정했고, 그때는 그걸로 충분했어요. 이제는 없는 메뉴와 품절에 화면이 할 일이 달라서 나눠요. 이렇게 물어봐요. **똑같은 주문을 어제 보냈다면 됐을까요?**

- 수량 0은 어제도 안 됐어요. 글자만 봐도 알 수 있으니 422예요.
- 99번 메뉴도 어제도 안 됐어요. 표를 찾아봐야 아니 400이에요.
- 라떼 주문은 어제는 됐어요. 지금 가게 상태와 부딪친 거라 409예요.

이 질문은 422, 400, 409를 가를 때만 써요. 주소가 가리키는 것이 지금 없으면 어제 있었더라도 404예요.

HTTP 표준은 409를 "지금 상태와 부딪치고, 보낸 쪽이 풀고 다시 보낼 수 있을 때" 쓰라고 해요. 품절을 꼭 409로 하라는 말은 없어요. 우리가 정한 약속이에요. 409는 기다리거나 그대로 다시 보내도 또 409예요. 메뉴판을 새로 받거나 다른 이름을 골라야 풀려요.

### 남의 주문에는 왜 403이 아니라 404인가요? (22쪽)

403은 "있지만 안 돼요"라는 뜻이라, 그 번호의 주문이 있다고 알려 주게 돼요. 번호를 1부터 넣어 보면 주문이 몇 건인지 셀 수 있어요. 그래서 없는 주문과 글자까지 똑같은 404로 답해요. 메뉴 지우기는 메뉴가 있다는 것이 비밀이 아니라서 403으로 둬요.

### 302로 옮겼더니 주문은 어디로 갔나요? (14~17쪽)

302를 받은 curl은 `Switch from POST to GET`이라고 적고, 본문을 버린 채 `GET /orders`를 보냈어요. 주문이 목록 요청으로 바뀐 거예요. 옛 브라우저들이 그렇게 해 와서 표준도 301과 302에서는 허락해요. 307과 308은 메서드와 본문을 바꾸면 안 되는 번호예요.

| | POST가 GET으로 바뀔 수 있어요 | 그대로 가요 |
| --- | --- | --- |
| 아주 옮겼어요 | 301 | 308 |
| 잠깐 옮겼어요 | 302 | 307 |

308은 브라우저가 기억해 둘 수 있어서 되돌리기 어려워요. 바뀔지도 모르면 307부터 써요.

### 500과 503은 누가 읽나요? (26~28쪽)

500을 받은 동료는 우리 코드에서 버그를 찾아요. 503을 받은 동료는 데이터베이스가 켜져 있는지 봐요. 데이터베이스가 잠깐 꺼진 때에 500을 보내면 엉뚱한 곳을 찾게 돼요. `Retry-After: 10`은 10초 뒤에 다시 오라는 헤더예요. 번호를 503으로 바꿔도 답은 5초 뒤에 와요. 19강의 연결 풀이 5초 동안 기다리기 때문이에요.

### 둘 다 맞는 번호는 어떻게 정하나요? (34쪽)

품절은 400과 409, 본문에 적힌 없는 메뉴는 400과 422가 모두 말이 돼요. 이런 때는 팀이 약속을 정해요. 가장 곤란한 것은 같은 일에 이 번호 저 번호를 섞는 거예요. **같은 일에는 늘 같은 번호, 자세한 까닭은 `detail`에** 적어요. 다른 회사의 API를 쓸 때는 그쪽 문서를 따라요.

## 실습

다 고친 코드는 [완성 파일](./project/)에 있어요. 먼저 직접 고치고 막힐 때만 봐요.

### 1. 새 폴더와 데이터베이스 준비하기

19강의 카페 서버가 켜져 있으면 그 터미널에서 `Ctrl+C`로 먼저 꺼요. 둘 다 8000번을 써요.

[시작 파일](./start/)을 받아요. `.env.example`처럼 점으로 시작하는 파일은 Finder에 안 보여서 명령으로 풀어요. Windows에서 `unzip: command not found`가 나오면 `unzip -o`를 `/c/Windows/System32/tar.exe -xf`로, `-d`를 `-C`로 바꿔 쳐요.

```bash
mkdir -p ~/practice/cafe-codes
unzip -o ~/Downloads/227-fastapi-status-codes-start.zip -d ~/practice/cafe-codes
cd ~/practice/cafe-codes
cp .env.example .env
docker exec my-pg createdb -U postgres codes_demo
docker exec my-pg createdb -U postgres codes_test
docker exec -i my-pg psql -U postgres -d codes_demo < cafe.sql
docker exec -i my-pg psql -U postgres -d codes_test < cafe.sql
```

`.env`를 열어 `여기에_비밀번호`와 `SECRET_KEY`를 `~/cafe-api/.env`에 적은 값으로 바꿔요. 그다음 테스트와 서버를 돌려요.

```bash
uv run pytest
uv run fastapi dev
```

`48 passed`가 나오고 서버가 켜지면 준비가 끝났어요.

### 2. 상황 카드 먼저 풀어 보기 (9~10쪽)

`cards.py`를 열지 말고, 아래 상황에 번호와 까닭 한 문장을 종이에 적어요.

새 메뉴 등록 · 매출 보고서 부탁 · 주문 취소 · 수량 0 · 본문의 99번 메뉴 · 주소의 99번 메뉴 · 품절된 라떼 · 완료된 주문 취소 · 기한이 지난 토큰 · 손님이 메뉴 지우기 · 남의 주문 열기 · 여섯 번째 로그인 · 옮긴 주소 `/order`

두 번째 터미널에서 실제로 보내 봐요. `cards.py`는 `codes_demo`의 표를 처음 상태로 돌린 다음 한 번씩 보내요.

```bash
cd ~/practice/cafe-codes
uv run cards.py
```

적은 것과 다른 줄에 표시해요. 품절이 400이고, 405가 셋, 마지막 줄이 404예요. 이 다섯 줄을 오늘 고쳐요.

이제 `cards.py`가 만든 손님 `haneul`로 로그인해요. `복사한_토큰` 자리에 답의 `access_token` 글자를 붙여요. 30분이 지나 401이 나오면 다시 받아요.

```bash
curl localhost:8000/token -d "username=haneul" -d "password=cafe-pass-1"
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
curl -i -L localhost:8000/order -H "Authorization: Bearer $TOKEN" --json '{"menuId": 1}'
curl localhost:8000/orders -H "Authorization: Bearer $TOKEN"
```

302 다음에 200이 오고, 본문은 주문 목록이에요. 두 번째 줄로 봐도 새 주문이 없어요. `302`를 `308`로 바꾸고 첫 줄을 다시 치면 308 다음에 201이 오고 새 주문이 생겨요. `-X POST`는 붙이지 않아요. 302에서 메서드만 POST로 남고 본문은 빠져서 422가 와요.

### 4. 세 곳을 409로 바꾸기 (19~21쪽, 25쪽)

세 파일에서 `status_code=400`을 `409`로 바꿔요. `orders.py`에는 400이 두 곳이에요. `는 품절이에요`가 있는 줄만 바꿔요.

| 파일 | 찾을 글자 |
| --- | --- |
| `orders.py` | `는 품절이에요` |
| `auth.py` | `이미 있는 이름이에요` |
| `menus.py` | `주문이 있는 메뉴는 지울 수 없어요` |

```bash
uv run pytest
```

`3 failed, 45 passed`예요. 실패한 세 테스트에서 `400`을 `409`로 바꾸고, `test_same_name_is_400`과 `test_sold_out_is_400`은 이름도 바꿔요. 다시 `48 passed`가 되면 돼요.

문서에도 적어요. `orders.py`의 `@router.post("", status_code=201)`을 이렇게 바꾸고 `localhost:8000/docs`에서 `POST /orders`를 열어 409가 생겼는지 봐요.

```python
@router.post("", status_code=201, responses={409: {"description": "그사이 품절된 메뉴"}})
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
curl -i localhost:8000/menus/1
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
      await loadMenus();
      return say(`${detail}. 메뉴판을 새로 받았어요`);
    }
    say(detail);
  }
```

`localhost:8000/shop`을 열고 `haneul`과 `cafe-pass-1`로 로그인해서 하나씩 해 봐요.

- **품절**: 다른 탭에서 `localhost:8000/docs`를 열고 Authorize에 `boss`, `cafe-pass-1`을 넣어요. `PUT /menus/3`에 `{"name": "모카", "price": 5500, "soldOut": true}`를 보내요. 주문 화면으로 돌아와 모카를 주문하면 모카 옆에 (품절)이 붙어요.
- **수량**: 수량에 0을 적고 주문해요. 본 다음 1로 돌려요.
- **꺼진 데이터베이스**: `docker stop my-pg` 다음에 주문하면 5초 뒤부터 10초를 세요. 그사이 `docker start my-pg`를 쳐요.
- **끝난 로그인**: 개발자 도구 Console에 `token = "old"`를 치고 주문하면 로그인 칸이 다시 나와요.

`detail`은 500번대와 422를 돌려보낸 다음에 읽어요. nginx가 보낸 502는 본문이 JSON이 아니라서 먼저 읽으면 화면이 멈춰요.

### 8. 카드와 테스트로 마무리하기 (33쪽)

```bash
uv run cards.py
```

204, 409, 409, 404, 308로 다섯 줄이 바뀌었어요. [완성 파일](./project/)을 받아 압축을 풀고, `project` 폴더의 `test_codes.py`를 `cafe-codes` 폴더로 복사해요. `uv run pytest`를 돌리면 `61 passed`예요.

### 변형: 완료된 주문을 접수로 되돌리면

지금은 사장님이 `PATCH /orders/2`에 `{"status": "접수"}`를 보내면 200이에요. 완료된 주문은 되돌릴 수 없다고 정하고, 이때 보낼 번호를 골라 `change_status`를 고쳐 봐요. 없는 주문은 여전히 404여야 해요. 고른 번호와 까닭을 `detail`에 한 문장으로 적어요.

## 명령어 요약

| 쓰는 것 | 하는 일 |
| --- | --- |
| `raise HTTPException(status_code=409, detail="…")` | 지금 상태와 부딪쳤다고 답하기 |
| `status.HTTP_409_CONFLICT` | 번호를 이름으로 적기. 값은 409예요 |
| `RedirectResponse("/orders", status_code=308)` | 메서드와 본문을 지키며 주소 옮기기 |
| `responses={409: {"description": "…"}}` | `/docs`에 실패 번호 적기 |
| `@app.exception_handler(PoolTimeout)` | 이 오류가 나면 모든 주소에서 같은 답 보내기 |
| `headers={"Retry-After": "10"}` | 10초 뒤에 다시 오라고 알리기 |
| `curl -i -L 주소` | 옮긴 주소까지 따라가며 헤더 보기 |
| `curl -L -v 주소` | 따라갈 때 메서드가 바뀌는지 보기 |

## 문제 해결

| 보이는 것 | 원인 | 해결 |
| --- | --- | --- |
| `405 Method Not Allowed` | 주소는 있는데 그 메서드가 없어요 | `@router.delete("/{order_id}")`를 적고 저장했는지 봐요 |
| `401` `다시 로그인해 주세요` | `$TOKEN`이 비었거나(새 터미널) 30분이 지났어요 | `echo $TOKEN`으로 보고 다시 로그인해요 |
| `.env의 DSN이 codes_demo를 가리키는지 확인해 주세요` | `cards.py`가 다른 데이터베이스를 지우지 않으려고 멈췄어요 | `.env`의 `dbname=codes_demo`를 확인해요 |
| `httpx2.ConnectError` | 서버가 꺼져 있어요 | 다른 터미널에서 `uv run fastapi dev` |
| `relation "users" does not exist` | `cafe.sql`을 안 넣었어요 | 실습 1의 `psql` 두 줄을 다시 쳐요 |
| 302인데 `422`가 와요 | `curl`에 `-X POST`를 붙여서 본문 없이 POST가 갔어요 | `-X` 없이 `--json`만 써요 |
| 302로 바꿨는데 주문이 생겨요 | 저장이 안 됐거나 아직 308이에요 | 저장하고 첫 줄이 302인지 봐요 |
| `StarletteDeprecationWarning` | 422의 옛 이름을 썼어요 | `HTTP_422_UNPROCESSABLE_CONTENT`로 적어요 |

## 강사용

`demo.py`는 `start`와 `project`를 임시 폴더에 복사해 실제 서버를 켜고, 데이터베이스를 껐다 켜요. 꼭 따로 만든 컨테이너를 써요. 1분 반쯤 걸려요.

```bash
docker run --name codes-pg -e POSTGRES_PASSWORD=cafe1234 -p 127.0.0.1:55427:5432 -d postgres:18
docker run --name codes-redis -p 127.0.0.1:56327:6379 -d redis:8
for db in codes_demo codes_test; do docker exec codes-pg createdb -U postgres $db; docker exec -i codes-pg psql -U postgres -d $db < start/cafe.sql; done
(cd start && uv sync)
npm install --prefix /tmp/shop jsdom
PG_PORT=55427 REDIS_PORT=56327 PG_CONTAINER=codes-pg PYTHON="$PWD/start/.venv/bin/python" NODE_PATH=/tmp/shop/node_modules python3 tools/demo.py
python3 tools/gen.py slides && python3 tools/practice.py
node ../tools/build_player.js slides fastapi-status-codes-slides.html
```

- 버전: Python 3.15.3, FastAPI 0.168.3, Starlette 1.11.2, uvicorn 0.58.0, psycopg 3.3.10, psycopg-pool 3.3.4, PostgreSQL 18.7, Redis 8, curl 8.5.0. 2026년 12월 30일에 Linux에서 실행했어요. Mac과 Windows에서는 돌려 보지 못했어요.
- 주문 화면의 글은 `tools/shop.js`가 `shop.html`을 실제 서버에 붙여 `jsdom`(가짜 화면)에서 돌리고 옮긴 거예요. 진짜 브라우저로는 아직 보지 못했어요. 슬라이드의 화면 그림은 그 글로 다시 그렸어요.
- 302에서 `POST`가 `GET`으로 바뀌는 것은 curl 8.5.0과 Node.js 22의 `fetch`로 봤어요. `httpx2`는 따로 켜지 않으면 따라가지 않아요.
- 502와 504는 다시 돌리지 않았어요. [Docker와 데이터베이스 3강](../31-nginx-basics)에서 찍은 화면이 있어요.
- 근거: [RFC 9110](https://www.rfc-editor.org/rfc/rfc9110.html) 15절, FastAPI 문서의 [응답 상태 코드](https://fastapi.tiangolo.com/tutorial/response-status-code/), [오류 다루기](https://fastapi.tiangolo.com/tutorial/handling-errors/), [문서에 다른 응답 더하기](https://fastapi.tiangolo.com/advanced/additional-responses/). 2026년 12월 30일에 봤어요.

---

<!-- curriculum:nav -->

[← 이전: FastAPI 19강 · 배포 준비](../209-fastapi-deploy-ready) · [커리큘럼](../README.md) · [다음: 로컬 LLM 시작하기 1강 · 로컬 LLM은 언제 쓰나요 →](../180-why-local-llm)

<!-- /curriculum:nav -->
