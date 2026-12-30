from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column

from settings import settings


class Base(DeclarativeBase):
    pass


class MenuRow(Base):
    __tablename__ = "menus"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str]
    price: Mapped[int]


engine = create_engine(settings.dsn, echo=True)

with Session(engine) as session:
    menu = session.get(MenuRow, 1)
    print(menu.name, menu.price)
