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
