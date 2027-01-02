# 카페 API

- 주문 규칙은 `order_rules.py`의 `check_order`에만 더해요. 이 파일은 FastAPI와 데이터베이스를 몰라요.
- 주문 SQL은 `order_store.py`에 적어요. 새 주문은 `orders.py`와 `phone_order.py` 모두 `place_order`로 넣어요.
- 고친 뒤에는 `uv run pytest -q`를 돌려요.
