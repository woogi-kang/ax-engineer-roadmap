from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column

from settings import settings


class Base(DeclarativeBase):
    pass


class ProductRow(Base):
    __tablename__ = "products"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str]
    price: Mapped[int]


engine = create_engine(settings.dsn, echo=True)

with Session(engine) as session:
    product = session.get(ProductRow, 1)
    print(product.name, product.price)
