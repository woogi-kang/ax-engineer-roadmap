from datetime import datetime, timedelta, timezone
from typing import Annotated

import jwt
from fastapi import APIRouter, Depends
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from psycopg.errors import UniqueViolation
from pwdlib import PasswordHash

from cache import count_up, forget
from db import USER_COLS, Conn
from errors import ShopError
from models import Token, User, UserIn
from settings import settings

router = APIRouter(tags=["로그인"])
password_hash = PasswordHash.recommended()
DUMMY_HASH = password_hash.hash("없는 고객에게도 같은 시간을 써요")
get_token = OAuth2PasswordBearer(tokenUrl="token")
LOGIN_AGAIN = ShopError(
    401,
    "LOGIN_AGAIN",
    "다시 로그인해 주세요",
    headers={"WWW-Authenticate": "Bearer"},
)


def make_token(user_id: int) -> str:
    end = datetime.now(timezone.utc) + timedelta(minutes=30)
    payload = {"sub": str(user_id), "exp": end}
    return jwt.encode(payload, settings.secret_key, algorithm="HS256")


def get_user(token: Annotated[str, Depends(get_token)], conn: Conn):
    try:
        payload = jwt.decode(
            token, settings.secret_key, algorithms=["HS256"], options={"require": ["exp", "sub"]}
        )
    except jwt.InvalidTokenError:
        raise LOGIN_AGAIN
    sql = f"SELECT {USER_COLS} FROM users WHERE id = %s"
    user = conn.execute(sql, (payload["sub"],)).fetchone()
    if user is None:
        raise LOGIN_AGAIN
    return user


CurrentUser = Annotated[dict, Depends(get_user)]


def get_admin(user: CurrentUser):
    if not user["is_admin"]:
        raise ShopError(403, "ADMIN_ONLY", "관리자만 할 수 있어요")
    return user


@router.post("/users", status_code=201)
def create_user(body: UserIn, conn: Conn) -> User:
    sql = f"""
    INSERT INTO users (name, password_hash) VALUES (%s, %s)
    RETURNING {USER_COLS}
    """
    try:
        return conn.execute(sql, (body.name, password_hash.hash(body.password))).fetchone()
    except UniqueViolation:
        raise ShopError(409, "NAME_TAKEN", "이미 있는 이름이에요")


@router.post("/token")
def login(form: Annotated[OAuth2PasswordRequestForm, Depends()], conn: Conn) -> Token:
    tries = f"login:{form.username}"
    if count_up(tries, 60) > 5:
        raise ShopError(
            429,
            "TOO_MANY_LOGINS",
            "잠시 뒤에 다시 로그인해 주세요",
            headers={"Retry-After": "60"},
        )
    sql = "SELECT id, password_hash FROM users WHERE name = %s"
    row = conn.execute(sql, (form.username,)).fetchone()
    saved = DUMMY_HASH if row is None else row["password_hash"]
    ok = password_hash.verify(form.password, saved)
    if row is None or not ok:
        raise ShopError(
            401,
            "WRONG_LOGIN",
            "이름이나 비밀번호가 달라요",
            headers={"WWW-Authenticate": "Bearer"},
        )
    forget(tries)
    return {"access_token": make_token(row["id"]), "token_type": "bearer"}


@router.get("/users/me")
def read_me(user: CurrentUser) -> User:
    return user
