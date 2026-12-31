import asyncio
from typing import Annotated

from fastapi import Depends
from psycopg import Connection
from psycopg.rows import dict_row
from psycopg_pool import ConnectionPool

from settings import settings

PRODUCT_COLS = "id, name, price, sold_out, memo"
ORDER_COLS = "orders.id, orders.product_id, orders.qty, orders.status"
USER_COLS = "id, name, is_admin"
SIZE = 10

pool = ConnectionPool(
    settings.dsn,
    max_size=SIZE,
    timeout=5,
    check=ConnectionPool.check_connection,
    kwargs={"row_factory": dict_row},
    open=False,
)
turns = asyncio.Semaphore(SIZE)


def open_pool():
    with pool:
        yield


async def wait_turn():
    async with turns:
        yield


def connect():
    return pool.connection()


def get_conn(turn=Depends(wait_turn, scope="function")):
    with connect() as conn:
        yield conn


Conn = Annotated[Connection, Depends(get_conn, scope="function")]
