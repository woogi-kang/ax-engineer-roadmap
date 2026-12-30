import sys

from pydantic import ValidationError
from redis import RedisError

from db import connect, pool
from jobs import add_job
from models import MAX_QTY, OrderIn
from place_order import OrderRefused, place_order


def main(args):
    try:
        menu_id, qty, user_id = map(int, args)
    except ValueError:
        print("python phone_order.py 메뉴번호 잔수 손님번호 처럼 숫자 세 개를 넣어 주세요")
        return 1
    try:
        order = OrderIn(menuId=menu_id, qty=qty)
    except ValidationError:
        print(f"한 번에 1잔부터 {MAX_QTY}잔까지 주문할 수 있어요")
        return 1
    try:
        with connect() as conn:
            user = conn.execute("SELECT id FROM users WHERE id = %s", (user_id,)).fetchone()
            if user is None:
                raise OrderRefused(f"{user_id}번 손님은 없어요")
            saved = place_order(conn, order, user_id)
    except OrderRefused as reason:
        print(reason)
        return 1
    print(f"{saved['id']}번 주문을 받았어요")
    try:
        add_job("receipt", saved["id"])
    except RedisError:
        print("주문은 저장했지만 영수증은 맡기지 못했어요. 주문을 다시 넣지 마세요")
    return 0


if __name__ == "__main__":
    with pool:
        code = main(sys.argv[1:])
    sys.exit(code)
