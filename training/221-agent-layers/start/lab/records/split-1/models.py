from typing import Literal

from pydantic import BaseModel, Field

from order_rules import MAX_QTY, MIN_QTY


class MenuIn(BaseModel):
    name: str
    price: int = Field(gt=0)
    soldOut: bool = False


class Menu(BaseModel):
    id: int
    name: str
    price: int
    soldOut: bool


class OrderIn(BaseModel):
    menuId: int
    qty: int = Field(default=1, ge=MIN_QTY, le=MAX_QTY)


class Order(BaseModel):
    id: int
    menuId: int
    qty: int
    status: str


class OrderPatch(BaseModel):
    status: Literal["접수", "완료"]


class UserIn(BaseModel):
    name: str = Field(min_length=1)
    password: str = Field(min_length=8, max_length=128)


class User(BaseModel):
    id: int
    name: str
    isAdmin: bool


class Token(BaseModel):
    access_token: str
    token_type: str


class Fee(BaseModel):
    company: str
    fee: int


class Job(BaseModel):
    id: int
    kind: str
    status: str
    result: str | None = None
