from pydantic import BaseModel, Field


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
    qty: int = Field(default=1, ge=1, le=10)
    memo: str = Field(default="", max_length=100)


class Order(BaseModel):
    id: int
    menuId: int
    qty: int
    status: str
    memo: str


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
