from pathlib import Path

from database.connection import engine

SCHEMA = Path(__file__).resolve().parents[2] / "database" / "schema.sql"


def init_db():
    sql = SCHEMA.read_text(encoding="utf-8")
    with engine.begin() as conn:  # one transaction: all or nothing
        conn.execution_options(no_parameters=True).exec_driver_sql(sql)
    print("Database ready")


if __name__ == "__main__":
    init_db()