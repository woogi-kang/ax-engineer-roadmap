import asyncio
from typing import Annotated

import httpx2
from fastapi import APIRouter, Depends

from logs import log
from models import Fee
from settings import settings

router = APIRouter(prefix="/delivery-fees", tags=["배달"])


async def get_client():
    limits = httpx2.Limits(max_connections=300)
    async with httpx2.AsyncClient(
        base_url=settings.fee_url, timeout=2, limits=limits
    ) as client:
        yield client


async def ask(client, path):
    try:
        res = await client.get(path)
        res.raise_for_status()
    except httpx2.HTTPError as error:
        log.warning("배달 요금을 못 받았어요 %s %r", path, error)
        return None
    return res.json()


@router.get("")
async def read_fees(
    client: Annotated[httpx2.AsyncClient, Depends(get_client, scope="lifespan")],
) -> list[Fee]:
    answers = await asyncio.gather(
        ask(client, "/quick"),
        ask(client, "/town"),
        ask(client, "/dawn"),
    )
    return [answer for answer in answers if answer is not None]
