from sqlmodel import Session, create_engine

from settings import settings

engine = create_engine(settings.dsn)


def get_session():
    with Session(engine) as session:
        yield session
