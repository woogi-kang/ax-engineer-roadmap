from sqlalchemy import CheckConstraint, ForeignKey, Identity, Text, text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class ProductRow(Base):
    __tablename__ = "products"
    __table_args__ = (CheckConstraint("price > 0"),)

    id: Mapped[int] = mapped_column(Identity(always=True), primary_key=True)
    name: Mapped[str] = mapped_column(Text)
    price: Mapped[int]
    soldOut: Mapped[bool] = mapped_column("sold_out", server_default=text("false"))


class UserRow(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Identity(always=True), primary_key=True)
    name: Mapped[str] = mapped_column(Text, unique=True)
    password_hash: Mapped[str] = mapped_column(Text)
    isAdmin: Mapped[bool] = mapped_column("is_admin", server_default=text("false"))


class OrderRow(Base):
    __tablename__ = "orders"
    __table_args__ = (CheckConstraint("qty BETWEEN 1 AND 10"),)

    id: Mapped[int] = mapped_column(Identity(always=True), primary_key=True)
    productId: Mapped[int] = mapped_column("product_id", ForeignKey("products.id"))
    userId: Mapped[int] = mapped_column("user_id", ForeignKey("users.id"))
    qty: Mapped[int]
    status: Mapped[str] = mapped_column(Text, server_default="접수")
    memo: Mapped[str] = mapped_column(Text, server_default="")
