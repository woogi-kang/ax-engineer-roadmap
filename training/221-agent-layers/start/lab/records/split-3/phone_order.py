import sys

from redis import RedisError

import order_store
from db import connect, pool
from order_rules import OrderError
from order_service import place_order

USAGE = "이렇게 쳐 주세요: python phone_order.py 메뉴번호 잔수 손님번호"


def main(args):
    try:
        menu_id, qty, user_id = map(int, args)
    except ValueError:
        sys.exit(USAGE)

    # 웹처럼 주문이 저장된 뒤에 영수증 작업을 줄에 세워요
    waiting = []
    try:
        with connect() as conn:
            if order_store.find_user(conn, user_id) is None:
                raise OrderError(f"{user_id}번 손님은 없어요")
            order = place_order(conn, lambda *job: waiting.append(job), user_id, menu_id, qty)
    except OrderError as error:
        sys.exit(str(error))
    print(f"{order['id']}번 주문을 받았어요")

    try:
        for work, *values in waiting:
            work(*values)
    except RedisError:
        sys.exit("주문은 받았지만 영수증을 맡기지 못했어요. 주문을 다시 넣지 마세요")


if __name__ == "__main__":
    with pool:
        main(sys.argv[1:])
