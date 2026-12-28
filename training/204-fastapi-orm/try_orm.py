from sqlmodel import Field, Session, SQLModel, create_engine

from settings import settings


class MenuRow(SQLModel, table=True):
    __tablename__ = "menus"

    id: int | None = Field(default=None, primary_key=True)
    name: str
    price: int


engine = create_engine(settings.dsn, echo=True)

with Session(engine) as session:
    menu = session.get(MenuRow, 1)
    print(menu.name, menu.price)
