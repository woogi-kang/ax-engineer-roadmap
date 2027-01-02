from typing import Annotated, Literal

from pydantic import (
    MISSING,
    AwareDatetime,
    BaseModel,
    ConfigDict,
    Field,
    StringConstraints,
    field_validator,
    model_validator,
)
from pydantic.alias_generators import to_camel

Name = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
LAST_ID = 2_147_483_647


class ShopModel(BaseModel):
    model_config = ConfigDict(alias_generator=to_camel, validate_by_name=True)


class InModel(ShopModel):
    model_config = ConfigDict(extra="forbid")


class Page[T](ShopModel):
    items: list[T]
    next_before: int | None = None


class NumberedPage[T](ShopModel):
    items: list[T]
    page: int
    size: int
    total: int


class ProductIn(InModel):
    name: Name
    price: int = Field(gt=0)
    sold_out: bool = False
    memo: str | None = None


class ProductPatch(InModel):
    name: Name | MISSING = MISSING
    price: int | MISSING = Field(default=MISSING, gt=0)
    sold_out: bool | MISSING = MISSING
    memo: str | None | MISSING = MISSING


class Product(ShopModel):
    id: int
    name: str
    price: int
    sold_out: bool
    memo: str | None


class OrderIn(InModel):
    product_id: int
    qty: int = Field(default=1, ge=1, le=10)


class Order(ShopModel):
    id: int
    product_id: int
    qty: int
    status: str


class OrderLine(Order):
    product_name: str


class OrderPatch(InModel):
    status: Literal["접수", "완료"]


class OrderFilter(InModel):
    limit: int = Field(default=20, ge=1, le=100)
    before: int = LAST_ID
    status: Literal["접수", "완료"] | None = None


class CouponFields(ShopModel):
    code: str
    amount: int
    starts_at: AwareDatetime
    ends_at: AwareDatetime


class CouponIn(CouponFields):
    model_config = ConfigDict(extra="forbid")

    amount: int = Field(gt=0)

    @field_validator("code")
    @classmethod
    def clean_code(cls, value):
        value = value.strip().upper()
        if not value.isalnum():
            raise ValueError("글자와 숫자만 적어 주세요")
        return value

    @model_validator(mode="after")
    def check_period(self):
        if self.ends_at <= self.starts_at:
            raise ValueError("끝나는 시각은 시작하는 시각보다 늦어야 해요")
        return self


class Coupon(CouponFields):
    id: int


class UserIn(InModel):
    name: Name
    password: str = Field(min_length=8, max_length=128)


class User(ShopModel):
    id: int
    name: str
    is_admin: bool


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
