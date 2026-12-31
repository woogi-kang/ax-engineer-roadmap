from typing import Literal

from pydantic import MISSING, BaseModel, Field


class Page[T](BaseModel):
    items: list[T]
    nextBefore: int | None = None


class NumberedPage[T](BaseModel):
    items: list[T]
    page: int
    size: int
    total: int


class ProductIn(BaseModel):
    name: str
    price: int = Field(gt=0)
    soldOut: bool = False
    memo: str | None = None


class ProductPatch(BaseModel):
    name: str | MISSING = MISSING
    price: int | MISSING = Field(default=MISSING, gt=0)
    soldOut: bool | MISSING = MISSING
    memo: str | None | MISSING = MISSING


class Product(BaseModel):
    id: int
    name: str
    price: int
    soldOut: bool
    memo: str | None


class OrderIn(BaseModel):
    productId: int
    qty: int = Field(default=1, ge=1, le=10)


class Order(BaseModel):
    id: int
    productId: int
    qty: int
    status: str


class OrderLine(Order):
    productName: str


class OrderPatch(BaseModel):
    status: Literal["접수", "완료"]


class UserIn(BaseModel):
    name: str = Field(min_length=1)
    password: str = Field(min_length=8, max_length=128)


class User(BaseModel):
    id: int
    name: str
    isAdmin: bool


class Night(BaseModel):
    start: int
    end: int


class Alerts(BaseModel):
    mail: bool
    kinds: list[str]
    night: Night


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
