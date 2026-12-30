---
name: cafe-order-rule
description: 주문을 받을지 말지 정하는 조건을 더하거나 고칠 때 써요. 잔 수, 품절, 합계 같은 규칙이에요.
---

# 주문 규칙 고치기

1. `order_rules.py`의 `check_order`만 고쳐요. 거절은 `raise OrderError("손님에게 보일 말")`로 해요.
2. `test_order_rules.py`의 `test_reject` 목록에 막히는 경우를 한 줄 더해요.
3. `uv run pytest -q test_order_rules.py test_layers.py`를 돌려서 통과하는지 봐요.
4. 다른 파일은 고치지 않아요. 고쳐야 할 것 같으면 멈추고 사람에게 물어요.
