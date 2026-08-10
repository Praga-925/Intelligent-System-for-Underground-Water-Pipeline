"""
Database initialization script.
Run this once to create PostgreSQL tables before running the API server.

Usage:
    python init_database.py
"""

from db import init_db

if __name__ == "__main__":
    print("Initializing WaterGuard PostgreSQL database...")
    try:
        init_db()
        print("✓ Database initialization completed")
    except ConnectionRefusedError:
        print("✗ Error: Cannot connect to PostgreSQL server")
        print("  Make sure PostgreSQL is running and config.DATABASE_URL is correct")
        exit(1)
    except Exception as exc:
        print(f"✗ Error during database initialization: {exc}")
        exit(1)
