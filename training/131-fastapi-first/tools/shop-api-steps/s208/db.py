import psycopg
from psycopg.rows import dict_row

from settings import settings

PRODUCT_COLS = 'id, name, price, sold_out AS "soldOut"'
ORDER_COLS = 'id, product_id AS "productId", qty, status'
USER_COLS = 'id, name, is_admin AS "isAdmin"'


def connect():
    return psycopg.connect(settings.dsn, row_factory=dict_row)


def get_conn():
    with connect() as conn:
        yield conn
