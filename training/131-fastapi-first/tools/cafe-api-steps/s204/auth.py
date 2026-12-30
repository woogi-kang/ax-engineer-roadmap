from datetime import datetime, timedelta, timezone

import jwt
from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from pwdlib import PasswordHash
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from db import get_session
from models import Token, User, UserIn
from settings import settings
from tables import UserRow

router = APIRouter(tags=["로그인"])
password_hash = PasswordHash.recommended()
DUMMY_HASH = password_hash.hash("없는 손님에게도 같은 시간을 써요")
get_token = OAuth2PasswordBearer(tokenUrl="token")
LOGIN_AGAIN = HTTPException(
    status_code=401,
    detail="다시 로그인해 주세요",
    headers={"WWW-Authenticate": "Bearer"},
)


def make_token(user_id: int) -> str:
    end = datetime.now(timezone.utc) + timedelta(minutes=30)
    payload = {"sub": str(user_id), "exp": end}
    return jwt.encode(payload, settings.secret_key, algorithm="HS256")


def get_user(token=Depends(get_token), session=Depends(get_session)):
    try:
        payload = jwt.decode(
            token, settings.secret_key, algorithms=["HS256"], options={"require": ["exp", "sub"]}
        )
    except jwt.InvalidTokenError:
        raise LOGIN_AGAIN
    user = session.get(UserRow, int(payload["sub"]))
    if user is None:
        raise LOGIN_AGAIN
    return user


def get_admin(user=Depends(get_user)):
    if not user.isAdmin:
        raise HTTPException(status_code=403, detail="사장님만 할 수 있어요")
    return user


@router.post("/users", status_code=201)
def create_user(body: UserIn, session=Depends(get_session)) -> User:
    user = UserRow(name=body.name, password_hash=password_hash.hash(body.password))
    session.add(user)
    try:
        session.commit()
    except IntegrityError:
        raise HTTPException(status_code=400, detail="이미 있는 이름이에요")
    session.refresh(user)
    return user


@router.post("/token")
def login(form: OAuth2PasswordRequestForm = Depends(), session=Depends(get_session)) -> Token:
    row = session.scalars(select(UserRow).where(UserRow.name == form.username)).first()
    saved = DUMMY_HASH if row is None else row.password_hash
    ok = password_hash.verify(form.password, saved)
    if row is None or not ok:
        raise HTTPException(
            status_code=401,
            detail="이름이나 비밀번호가 달라요",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return {"access_token": make_token(row.id), "token_type": "bearer"}


@router.get("/users/me")
def read_me(user=Depends(get_user)) -> User:
    return user
