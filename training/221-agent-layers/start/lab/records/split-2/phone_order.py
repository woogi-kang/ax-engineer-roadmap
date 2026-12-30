import sys

from redis import RedisError

import order_store
from db import connect, pool
from order_rules import OrderError
from order_service import place_order

USAGE = "이렇게 쳐 주세요: python phone_order.py 메뉴번호 잔수 손님번호"


def take_order(menu_id, qty, user_id):
    todo = []
    with connect() as conn:
        if order_store.find_user(conn, user_id) is None:
            raise OrderError(f"{user_id}번 손님은 없어요")
        order = place_order(conn, lambda *job: todo.append(job), user_id, menu_id, qty)
    # 웹처럼 주문이 저장된 뒤에 영수증 작업을 줄에 세워요
    print(f"{order['id']}번 주문을 받았어요")
    try:
        for work, *args in todo:
            work(*args)
    except RedisError as error:
        print(f"주문은 들어갔지만 영수증은 못 보내요: {error}", file=sys.stderr)


def main(args):
    try:
        menu_id, qty, user_id = map(int, args)
    except ValueError:
        sys.exit(USAGE)
    try:
        take_order(menu_id, qty, user_id)
    except OrderError as error:
        sys.exit(str(error))


if __name__ == "__main__":
    with pool:
        main(sys.argv[1:])
