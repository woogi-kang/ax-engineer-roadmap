import asyncio

from fastapi import Depends
from psycopg.rows import dict_row
from psycopg_pool import ConnectionPool

DSN = "postgresql://postgres:shop1234@127.0.0.1:5433/sale"
SIZE = 10

pool = ConnectionPool(DSN, max_size=SIZE, kwargs={"row_factory": dict_row}, open=False)
turns = asyncio.Semaphore(SIZE)


async def wait_turn():
    async with turns:
        yield


def get_conn(turn=Depends(wait_turn, scope="function")):
    with pool.connection() as conn:
        yield conn
