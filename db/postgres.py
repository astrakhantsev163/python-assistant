from sqlalchemy import create_engine
from sqlalchemy.engine import Engine
from sqlalchemy.orm import declarative_base, sessionmaker

from config import build_database_url, settings

engine = create_engine(build_database_url(settings))
Base = declarative_base()


def create_session_factory(bind: Engine):
    """Возвращает фабрику сессий для указанного движка."""
    return sessionmaker(autocommit=False, autoflush=False, bind=bind)


SessionLocal = create_session_factory(engine)
