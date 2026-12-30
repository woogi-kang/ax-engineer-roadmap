import sys

from pydantic import ValidationError

from db import connect, pool
from jobs import add_job
from models import OrderIn
from ordering import OrderRefused, save_order


def take_order(args):
    try:
        menu_id, qty, user_id = [int(arg) for arg in args]
    except ValueError:
        raise OrderRefused("이렇게 써 주세요: python phone_order.py 메뉴번호 잔수 손님번호")
    try:
        order = OrderIn(menuId=menu_id, qty=qty)
    except ValidationError:
        raise OrderRefused("한 번에 1잔부터 10잔까지 주문할 수 있어요")
    with connect() as conn:
        user = conn.execute("SELECT id FROM users WHERE id = %s", (user_id,)).fetchone()
        if user is None:
            raise OrderRefused(f"{user_id}번 손님은 없어요")
        return save_order(conn, user_id, order)


def main(args):
    try:
        saved = take_order(args)
    except OrderRefused as error:
        sys.exit(str(error))
    print(f"{saved['id']}번 주문을 받았어요", flush=True)
    add_job("receipt", saved["id"])


if __name__ == "__main__":
    with pool:
        main(sys.argv[1:])
