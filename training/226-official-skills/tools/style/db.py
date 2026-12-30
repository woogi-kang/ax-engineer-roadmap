import asyncio
from typing import Annotated

from fastapi import Depends
from psycopg import Connection
from psycopg.rows import dict_row
from psycopg_pool import ConnectionPool

from settings import settings

MENU_COLS = 'id, name, price, sold_out AS "soldOut"'
ORDER_COLS = 'id, menu_id AS "menuId", qty, status'
USER_COLS = 'id, name, is_admin AS "isAdmin"'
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


def get_conn(turn: Annotated[None, Depends(wait_turn, scope="function")]):
    with connect() as conn:
        yield conn


ConnDep = Annotated[Connection, Depends(get_conn, scope="function")]
