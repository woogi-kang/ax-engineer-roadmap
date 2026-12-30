import sys

from pydantic import ValidationError
from redis import RedisError

from db import connect, pool
from jobs import add_job
from models import MAX_QTY, OrderIn
from ordering import OrderRefused, place_order


def take_order(menu_id, qty, user_id):
    try:
        order = OrderIn(menuId=menu_id, qty=qty)
    except ValidationError:
        raise OrderRefused(f"한 번에 1잔부터 {MAX_QTY}잔까지 주문할 수 있어요")
    with connect() as conn:
        user = conn.execute("SELECT id FROM users WHERE id = %s", (user_id,)).fetchone()
        if user is None:
            raise OrderRefused(f"{user_id}번 손님은 없어요")
        return place_order(conn, user_id, order)


def main(args):
    try:
        menu_id, qty, user_id = [int(arg) for arg in args]
    except ValueError:
        sys.exit("이렇게 숫자로 넣어 주세요: python phone_order.py 메뉴번호 잔수 손님번호")
    try:
        saved = take_order(menu_id, qty, user_id)
    except OrderRefused as error:
        sys.exit(str(error))
    print(f"{saved['id']}번 주문을 받았어요", flush=True)
    # 주문은 이미 저장됐으니, 다시 넣지 않도록 영수증 문제만 따로 알려요
    try:
        add_job("receipt", saved["id"])
    except RedisError:
        sys.exit("주문은 저장됐지만 영수증은 보내지 못했어요. 주문을 다시 넣지 마세요")


if __name__ == "__main__":
    with pool:
        main(sys.argv[1:])
