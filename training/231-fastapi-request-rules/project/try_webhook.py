from pydantic import BaseModel, ConfigDict, ValidationError


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid")

    orderId: int
    state: str


class Loose(BaseModel):
    orderId: int
    state: str


today = {"orderId": 3, "state": "배송 완료"}
next_month = {"orderId": 3, "state": "배송 완료", "driver": "7호차"}

for model in (Strict, Loose):
    for message in (today, next_month):
        try:
            print(model.__name__, model.model_validate(message))
        except ValidationError as error:
            print(model.__name__, error.errors()[0]["type"], error.errors()[0]["loc"])
