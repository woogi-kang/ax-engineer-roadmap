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


class Order(BaseModel):
    id: int
    menuId: int
    qty: int
    status: str
