"""build_db.py — sinh du lieu mini-banking (seed co dinh) va nap vao DuckDB.

Chay: python src/build_db.py
- Sinh du lieu reproducible (random.seed).
- Ghi CSV ra data/ roi COPY vao DuckDB (nhanh hon executemany row-by-row).
- Tao bank.duckdb o goc project.
"""
from pathlib import Path
import csv
import datetime as dt
import random

import duckdb

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "bank.duckdb"
SCHEMA_SQL = ROOT / "schema" / "schema.sql"
DATA_DIR = ROOT / "data"

random.seed(42)

CITIES = ["Hanoi", "HCMC", "Da Nang", "Hai Phong", "Can Tho", "Hue", "Nha Trang", "Vinh"]
SEGMENTS = ["RETAIL", "RETAIL", "RETAIL", "SME", "WEALTH"]
ACC_TYPES = ["SAVINGS", "CHECKING", "CHECKING", "LOAN", "CARD"]
ACC_STATUS = ["ACTIVE", "ACTIVE", "ACTIVE", "ACTIVE", "DORMANT", "CLOSED"]
TXN_TYPES = ["DEPOSIT", "WITHDRAWAL", "WITHDRAWAL", "FEE", "INTEREST", "TRANSFER"]
CATEGORIES = ["SALARY", "SHOPPING", "BILLS", "TRANSFER", "OTHER", None]
CHANNELS = ["ATM", "ONLINE", "ONLINE", "BRANCH", "POS"]

COLUMNS = {
    "branch": ["branch_id", "branch_name", "city", "opened_date"],
    "employee": ["employee_id", "full_name", "branch_id", "manager_id", "role", "hire_date", "salary"],
    "customer": ["customer_id", "full_name", "city", "segment", "signup_date", "email"],
    "account": ["account_id", "customer_id", "branch_id", "account_type", "open_date", "status"],
    "txn": ["txn_id", "account_id", "txn_date", "amount", "txn_type", "category", "channel"],
}


def rand_date(start: dt.date, end: dt.date) -> dt.date:
    delta = max((end - start).days, 0)
    return start + dt.timedelta(days=random.randint(0, delta))


def generate():
    branches = [(i, f"CN {c}", c, rand_date(dt.date(2010, 1, 1), dt.date(2018, 12, 31)))
                for i, c in enumerate(CITIES, start=1)]
    branch_ids = [b[0] for b in branches]

    employees = []
    eid = 0

    def add_emp(branch_id, manager_id, role, salary):
        nonlocal eid
        eid += 1
        employees.append((eid, f"NV {eid:03d}", branch_id, manager_id, role,
                          rand_date(dt.date(2012, 1, 1), dt.date(2023, 12, 31)), salary))
        return eid

    ceo = add_emp(None, None, "CEO", 9000)
    regionals = [add_emp(random.choice(branch_ids), ceo, "Regional Manager", 6000) for _ in range(3)]
    branch_mgrs = [(b, add_emp(b, random.choice(regionals), "Branch Manager", 4000)) for b in branch_ids]
    for b, mgr in branch_mgrs:
        for _ in range(random.randint(3, 6)):
            add_emp(b, mgr, random.choice(["Teller", "Loan Officer", "Analyst"]), random.randint(1200, 2500))

    customers = []
    for cid in range(1, 2001):
        signup = rand_date(dt.date(2018, 1, 1), dt.date(2024, 6, 30))
        email = f"cust{cid}@mail.com" if random.random() > 0.15 else None
        customers.append((cid, f"KH {cid:04d}", random.choice(CITIES),
                         random.choice(SEGMENTS), signup, email))
    cust_signup = {c[0]: c[4] for c in customers}

    accounts = []
    aid = 0
    for cid in range(1, 2001):
        for _ in range(random.randint(1, 3)):
            aid += 1
            accounts.append((aid, cid, random.choice(branch_ids), random.choice(ACC_TYPES),
                            rand_date(cust_signup[cid], dt.date(2024, 12, 31)), random.choice(ACC_STATUS)))

    txns = []
    tid = 0
    for a_id, _c, _b, _t, open_d, _s in accounts:
        for _ in range(random.randint(0, 30)):
            tid += 1
            ttype = random.choice(TXN_TYPES)
            sign = {"DEPOSIT": 1, "WITHDRAWAL": -1, "FEE": -1, "INTEREST": 1,
                    "TRANSFER": random.choice([-1, 1])}[ttype]
            lo, hi = {"DEPOSIT": (50, 5000), "WITHDRAWAL": (20, 3000), "FEE": (1, 30),
                      "INTEREST": (1, 200), "TRANSFER": (10, 4000)}[ttype]
            txns.append((tid, a_id, rand_date(open_d, dt.date(2025, 6, 1)),
                        round(sign * random.uniform(lo, hi), 2), ttype,
                        random.choice(CATEGORIES), random.choice(CHANNELS)))

    return {"branch": branches, "employee": employees, "customer": customers,
            "account": accounts, "txn": txns}


def main() -> None:
    DATA_DIR.mkdir(exist_ok=True)
    data = generate()

    # ghi CSV
    for table, rows in data.items():
        with open(DATA_DIR / f"{table}.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(COLUMNS[table])
            w.writerows(rows)

    if DB_PATH.exists():
        DB_PATH.unlink()
    con = duckdb.connect(str(DB_PATH))

    ddl = SCHEMA_SQL.read_text(encoding="utf-8")
    for stmt in (s.strip() for s in ddl.split(";")):
        if stmt:
            con.execute(stmt)

    for table in ["branch", "employee", "customer", "account", "txn"]:
        if table == "employee":
            # self-ref FK (manager_id): nap row-by-row de FK thoa man tang dan
            ph = ",".join(["?"] * len(COLUMNS[table]))
            con.executemany(f"INSERT INTO employee VALUES ({ph})", data["employee"])
        else:
            csv_path = (DATA_DIR / f"{table}.csv").as_posix()
            con.execute(f"COPY {table} FROM '{csv_path}' (FORMAT CSV, HEADER, NULL '')")

    print("Built", DB_PATH.name)
    for t in ["branch", "employee", "customer", "account", "txn"]:
        n = con.execute(f"SELECT count(*) FROM {t}").fetchone()[0]
        print(f"  {t:10s} {n:>8d}")
    con.close()


if __name__ == "__main__":
    main()
