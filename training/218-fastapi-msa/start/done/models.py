from typing import Literal

from pydantic import BaseModel, Field


class ProductIn(BaseModel):
    name: str
    price: int = Field(gt=0)
    soldOut: bool = False


class Product(BaseModel):
    id: int
    name: str
    price: int
    soldOut: bool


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


class BoardLine(BaseModel):
    id: int
    name: str
    photoIds: list[int]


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
