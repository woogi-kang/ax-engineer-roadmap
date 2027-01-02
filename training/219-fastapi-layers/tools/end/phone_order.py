import sys

from db import connect, pool
from order_rules import OrderError
from order_service import place_order

PHONE_USER = 1


def phone_order(menu_id, qty):
    jobs = []

    def later(*job):
        jobs.append(job)

    with pool:
        with connect() as conn:
            order = place_order(conn, later, PHONE_USER, menu_id, qty)
        for add, *args in jobs:
            add(*args)
    return order


if __name__ == "__main__":
    try:
        order = phone_order(int(sys.argv[1]), int(sys.argv[2]))
        print(f"{order['id']}번 주문을 받았어요")
    except OrderError as error:
        print(f"주문을 못 받았어요: {error}")
