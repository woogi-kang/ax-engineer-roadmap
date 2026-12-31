import json
from datetime import datetime, timezone

from pydantic import BaseModel


class PatchBody(BaseModel):
    name: str | None = None
    price: int | None = None
    memo: str | None = None


body = PatchBody.model_validate_json('{"price": 5300, "memo": null}')
print("그대로         ", body.model_dump())
print("exclude_unset  ", body.model_dump(exclude_unset=True))
print("exclude_none   ", body.model_dump(exclude_none=True))


class Restock(BaseModel):
    product: str
    at: datetime


pen = Restock(product="볼펜", at=datetime(2027, 1, 8, 9, tzinfo=timezone.utc))
print(json.dumps(pen.model_dump(mode="json"), ensure_ascii=False))
print(json.dumps(pen.model_dump(), ensure_ascii=False))
