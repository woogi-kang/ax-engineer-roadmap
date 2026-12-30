import sys

from redis import RedisError

import order_store
from db import connect, pool
from order_rules import OrderError
from order_service import place_order


def take_order(menu_id, qty, user_id):
    after = []
    with connect() as conn:
        if order_store.find_user(conn, user_id) is None:
            raise OrderError(f"{user_id}번 손님은 없어요")
        order = place_order(conn, lambda *task: after.append(task), user_id, menu_id, qty)
    # 웹처럼 주문이 저장된 뒤에 영수증 작업을 줄에 세워요
    print(f"{order['id']}번 주문을 받았어요", flush=True)
    try:
        for func, *args in after:
            func(*args)
    except RedisError:
        sys.exit("주문은 저장됐지만 영수증은 못 보내요. 주문을 다시 넣지 마세요")


def main(args):
    try:
        menu_id, qty, user_id = [int(arg) for arg in args]
    except ValueError:
        sys.exit("이렇게 숫자 세 개를 적어 주세요: python phone_order.py 메뉴번호 잔수 손님번호")
    try:
        take_order(menu_id, qty, user_id)
    except OrderError as error:
        sys.exit(str(error))


if __name__ == "__main__":
    with pool:
        main(sys.argv[1:])
