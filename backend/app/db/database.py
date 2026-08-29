import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from app.core.config import settings

# Determine database URL
# Safe fallback: only allow SQLite locally for development/testing.
# Production must always set DATABASE_URL to PostgreSQL/pgvector.
db_url = settings.DATABASE_URL
if not db_url or "placeholder" in db_url:
    is_local_dev = settings.ENVIRONMENT.lower() in {"development", "testing"} and settings.ALLOW_SQLITE_FALLBACK
    if is_local_dev:
        base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        db_path = os.path.join(base_dir, "campusrag.db")
        db_url = f"sqlite:///{db_path}"
    else:
        raise RuntimeError(
            "DATABASE_URL must be configured for production. "
            "Set DATABASE_URL and keep ALLOW_SQLITE_FALLBACK disabled."
        )

connect_args = {"check_same_thread": False} if db_url.startswith("sqlite") else {}

engine = create_engine(
    db_url,
    connect_args=connect_args,
    pool_pre_ping=True
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
