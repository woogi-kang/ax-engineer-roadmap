import uuid

from send_order import post_order

for n in range(1, 3):
    key = str(uuid.uuid4())
    print(n, key[:8], post_order(key, {"productId": 1, "qty": 2}))
