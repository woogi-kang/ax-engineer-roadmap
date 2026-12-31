import asyncio

from fastapi import APIRouter, Depends, Header
from fastapi.responses import FileResponse
from fastapi.sse import EventSourceResponse, ServerSentEvent

from auth import get_admin
from db import ORDER_COLS, connect
from models import Order

router = APIRouter(prefix="/packing", tags=["출고"])
SECONDS = 10


def find_new_orders(last_id):
    sql = f"SELECT {ORDER_COLS} FROM orders WHERE id > %s AND status = '접수' ORDER BY id"
    with connect() as conn:
        return conn.execute(sql, (last_id,)).fetchall()


@router.get("")
def show_packing():
    return FileResponse("packing.html")


@router.get(
    "/orders", response_class=EventSourceResponse, dependencies=[Depends(get_admin)]
)
async def watch_orders(last_event_id: int = Header(default=0)):
    last_id = last_event_id
    for _ in range(SECONDS):
        for order in await asyncio.to_thread(find_new_orders, last_id):
            last_id = order["id"]
            body = Order.model_validate(order).model_dump(by_alias=True)
            yield ServerSentEvent(data=body, id=str(last_id))
        await asyncio.sleep(1)
