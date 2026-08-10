"""
Database connection and session management.
Uses SQLAlchemy ORM for PostgreSQL integration.
"""

from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker, declarative_base

import config

# Create engine with PostgreSQL connection
engine = create_engine(
    config.DATABASE_URL,
    echo=False,  # Set to True to see SQL queries
    pool_pre_ping=True,  # Validate connections before using
)

# Create session factory
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
)

# Base class for all models
Base = declarative_base()


def _apply_postgres_schema_updates():
    """Apply lightweight idempotent schema updates for existing PostgreSQL tables."""
    if engine.dialect.name != "postgresql":
        return

    statements = [
        # New context/sensor columns added after initial table creation.
        "ALTER TABLE sensor_data ADD COLUMN IF NOT EXISTS location VARCHAR(100)",
        "ALTER TABLE predictions ADD COLUMN IF NOT EXISTS location VARCHAR(100)",
        "ALTER TABLE predictions ADD COLUMN IF NOT EXISTS pressure DOUBLE PRECISION",
        "ALTER TABLE predictions ADD COLUMN IF NOT EXISTS flow DOUBLE PRECISION",
        "ALTER TABLE predictions ADD COLUMN IF NOT EXISTS demand DOUBLE PRECISION",
        "ALTER TABLE predictions ADD COLUMN IF NOT EXISTS alert_message TEXT",
    ]

    with engine.begin() as conn:
        for stmt in statements:
            conn.execute(text(stmt))


def init_db():
    """
    Initialize the database by creating all tables.
    Call this once at application startup.
    """
    # Import models before create_all so table metadata is registered.
    import models  # noqa: F401

    Base.metadata.create_all(bind=engine)
    _apply_postgres_schema_updates()
    print("✓ Database tables created successfully")


def get_db():
    """
    Dependency function for FastAPI to get database session.
    Use in FastAPI endpoints: db: Session = Depends(get_db)
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
