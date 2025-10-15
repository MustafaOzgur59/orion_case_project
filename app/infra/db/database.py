import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

DB_URL = os.getenv("DB_URL", "mysql+pymysql://app:app@127.0.0.1:3306/shopdb")

engine = create_engine(
    DB_URL,
    pool_size=int(os.getenv("DB_POOL_SIZE", "20")),
    max_overflow=int(os.getenv("DB_MAX_OVERFLOW", "50")),
    pool_pre_ping=True,
    pool_recycle=int(os.getenv("DB_POOL_RECYCLE", "120")),
    pool_timeout=int(os.getenv("DB_POOL_TIMEOUT", "8")),
    isolation_level="READ COMMITTED",
    connect_args={
        "connect_timeout": 30,
        "read_timeout": 15,
        "write_timeout": 15,
    },
    future=True,
)

SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
Base = declarative_base()
