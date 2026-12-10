
from typing import Generator
from sqlalchemy.orm import Session

from backend.database import SessionLocal


def get_db() -> Generator[Session, None, None]:
    if SessionLocal is None:
        raise RuntimeError(
            "Database connection is not configured. "
            "Please configure DATABASE_URL."
        )

    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()
