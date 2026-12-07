"""Seed the database with demo data from scripts/seed.sql."""

from pathlib import Path

from sqlalchemy import create_engine

from src.core.config import get_settings


def run_seed(database_url: str | None = None) -> None:
    settings = get_settings()
    target_url = database_url or settings.database_url
    sql_path = Path(__file__).with_name("seed.sql")
    sql_script = sql_path.read_text(encoding="utf-8")

    engine = create_engine(target_url, future=True)
    try:
        raw_conn = engine.raw_connection()
        try:
            with raw_conn.cursor() as cursor:
                cursor.execute(sql_script)
            raw_conn.commit()
        finally:
            raw_conn.close()
    finally:
        engine.dispose()


if __name__ == "__main__":
    run_seed()
    print("Database seeded successfully.")
