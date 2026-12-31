from collections.abc import Generator

from sqlalchemy import create_engine, text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import settings


def _build_engine(url: str):
    connect_args = {"check_same_thread": False} if url.startswith("sqlite") else {}
    engine = create_engine(url, pool_pre_ping=True, future=True, connect_args=connect_args)
    with engine.connect() as conn:
        conn.execute(text("SELECT 1"))
    return engine


def _init_engine():
    try:
        engine = _build_engine(settings.database_url)
        settings.active_database = "sqlite" if settings.database_url.startswith("sqlite") else "mysql"
        return engine
    except SQLAlchemyError:
        if not settings.allow_sqlite_fallback:
            raise
        fallback_engine = _build_engine(settings.sqlite_url)
        settings.active_database = "sqlite"
        return fallback_engine
    except Exception:
        if not settings.allow_sqlite_fallback:
            raise
        fallback_engine = _build_engine(settings.sqlite_url)
        settings.active_database = "sqlite"
        return fallback_engine


engine = _init_engine()
SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False, future=True)


def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
