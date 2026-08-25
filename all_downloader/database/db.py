"""SQLite database engine connection and session management."""

from pathlib import Path
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker
from all_downloader.utils.paths import get_db_path

Base = declarative_base()

_engine = None
_SessionLocal = None


def get_engine(db_path: Path | None = None):
    global _engine
    if _engine is None:
        path = db_path or get_db_path()
        path.parent.mkdir(parents=True, exist_ok=True)
        db_url = f"sqlite:///{path}"
        _engine = create_engine(
            db_url,
            connect_args={"check_same_thread": False},
            echo=False,
        )
    return _engine


def get_session_factory(db_path: Path | None = None):
    global _SessionLocal
    if _SessionLocal is None:
        engine = get_engine(db_path)
        _SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    return _SessionLocal


def init_db(db_path: Path | None = None) -> None:
    """Create all database tables if they do not exist."""
    engine = get_engine(db_path)
    Base.metadata.create_all(bind=engine)
