from sqlmodel import CheckConstraint, Field, Identity, SQLModel, Text, text


class MenuRow(SQLModel, table=True):
    __tablename__ = "menus"
    __table_args__ = (CheckConstraint("price > 0"),)

    id: int | None = Field(
        default=None, primary_key=True, sa_column_args=[Identity(always=True)]
    )
    name: str = Field(sa_type=Text)
    price: int
    soldOut: bool = Field(
        default=False, sa_column_kwargs={"name": "sold_out", "server_default": text("false")}
    )


class UserRow(SQLModel, table=True):
    __tablename__ = "users"

    id: int | None = Field(
        default=None, primary_key=True, sa_column_args=[Identity(always=True)]
    )
    name: str = Field(sa_type=Text, unique=True)
    password_hash: str = Field(sa_type=Text)
    isAdmin: bool = Field(
        default=False, sa_column_kwargs={"name": "is_admin", "server_default": text("false")}
    )


class OrderRow(SQLModel, table=True):
    __tablename__ = "orders"
    __table_args__ = (CheckConstraint("qty BETWEEN 1 AND 10"),)

    id: int | None = Field(
        default=None, primary_key=True, sa_column_args=[Identity(always=True)]
    )
    menuId: int = Field(foreign_key="menus.id", sa_column_kwargs={"name": "menu_id"})
    userId: int = Field(foreign_key="users.id", sa_column_kwargs={"name": "user_id"})
    qty: int
    status: str = Field(
        default="접수", sa_type=Text, sa_column_kwargs={"server_default": "접수"}
    )
    memo: str = Field(default="", sa_type=Text, sa_column_kwargs={"server_default": ""})
