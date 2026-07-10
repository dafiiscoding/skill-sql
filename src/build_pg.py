"""build_pg.py — nap du lieu (CSV da sinh boi build_db.py) vao PostgreSQL.

Yeu cau: container postgres dang chay (postgres/docker-compose.yml).
Chay: python src/build_pg.py
Tai dung schema/schema.sql (DDL chuan) + COPY tu data/*.csv.
"""
from pathlib import Path
import os
import time

import psycopg

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
SCHEMA = ROOT / "schema" / "schema.sql"
DSN = os.environ.get("PG_DSN", "host=localhost port=5433 dbname=bank user=demo password=demo")
TABLES = ["branch", "employee", "customer", "account", "txn"]


def connect_retry(tries=30, wait=2):
    last = None
    for _ in range(tries):
        try:
            return psycopg.connect(DSN, autocommit=True)
        except Exception as e:  # noqa: BLE001
            last = e
            time.sleep(wait)
    raise SystemExit(f"Khong ket noi duoc Postgres sau {tries} lan: {last}\n"
                     f"-> Kiem tra Docker Desktop da chay va container skill_sql_pg da up chua.")


def main() -> None:
    con = connect_retry()
    cur = con.cursor()

    ddl = SCHEMA.read_text(encoding="utf-8")
    for stmt in (s.strip() for s in ddl.split(";")):
        if stmt:
            cur.execute(stmt)

    for table in TABLES:
        csv_path = DATA / f"{table}.csv"
        sql = f"COPY {table} FROM STDIN (FORMAT csv, HEADER true, NULL '')"
        with open(csv_path, "rb") as f, cur.copy(sql) as cp:
            while chunk := f.read(65536):
                cp.write(chunk)

    print("Loaded into Postgres (db=bank)")
    for t in TABLES:
        cur.execute(f"SELECT count(*) FROM {t}")
        print(f"  {t:10s} {cur.fetchone()[0]:>8d}")
    con.close()


if __name__ == "__main__":
    main()
