"""run_showcase_pg.py — chay query tren PostgreSQL, sinh SHOWCASE_pg.md.

Dung chung file queries/ voi ban DuckDB; rieng 3 file co cu phap khac (06/09/11)
lay tu postgres/queries_pg/. EXPLAIN + 9 file con lai dung chung.
Chay: python src/run_showcase_pg.py  (sau khi build_pg.py xong)
"""
from pathlib import Path
from decimal import Decimal
import os
import time

import psycopg

ROOT = Path(__file__).resolve().parents[1]
QUERIES = ROOT / "queries"
QUERIES_PG = ROOT / "postgres" / "queries_pg"
OUT = ROOT / "SHOWCASE_pg.md"
DSN = os.environ.get("PG_DSN", "host=localhost port=5433 dbname=bank user=demo password=demo")

GROUP_NAMES = {
    "01_basic": "Truy van co ban (SELECT/WHERE/ORDER/DISTINCT)",
    "02_joins": "JOIN (INNER/LEFT/RIGHT/FULL/SELF/CROSS)",
    "03_aggregate": "Aggregate & GROUP BY / HAVING",
    "04_subquery": "Subquery (scalar/IN/EXISTS/correlated)",
    "05_cte_recursive": "CTE & Recursive CTE",
    "06_window": "Window functions",
    "07_setops": "Set operations (UNION/INTERSECT/EXCEPT)",
    "08_null_case": "NULL handling & CASE",
    "09_string_date": "Ham chuoi & ngay",
    "10_view_transaction": "VIEW & Transaction",
    "11_pivot": "PIVOT (conditional aggregation)",
    "12_optimization": "Optimization (EXPLAIN + index)",
}


def parse_blocks(text: str):
    blocks = []
    for part in text.split("-- @title:")[1:]:
        lines = part.splitlines()
        title = lines[0].strip()
        why, sql_lines = "", []
        for ln in lines[1:]:
            s = ln.strip()
            if s.startswith("-- @why:"):
                why = s[len("-- @why:"):].strip()
            elif s.startswith("--"):
                continue
            else:
                sql_lines.append(ln)
        blocks.append((title, why, "\n".join(sql_lines).strip()))
    return blocks


def fmt(v):
    if v is None:
        return "NULL"
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, int):
        return str(v)
    if isinstance(v, (float, Decimal)):
        return f"{float(v):,.2f}"
    return str(v)


def md_table(cols, rows, limit=10):
    shown = rows[:limit]
    head = "| " + " | ".join(str(c) for c in cols) + " |"
    sep = "| " + " | ".join("---" for _ in cols) + " |"
    body = "\n".join("| " + " | ".join(fmt(c) for c in r) + " |" for r in shown)
    note = f"\n\n_({len(rows)} hang, hien {limit})_" if len(rows) > limit else ""
    return f"{head}\n{sep}\n{body}{note}"


def run_block(cur, sql):
    last = None
    for stmt in (s.strip() for s in sql.split(";")):
        if not stmt:
            continue
        cur.execute(stmt)
        if cur.description:
            cols = [d.name for d in cur.description]
            data = cur.fetchall()
            kind = "explain" if stmt.lstrip().upper().startswith("EXPLAIN") else "table"
            last = (kind, cols, data)
    return last


def render_result(last):
    if last is None:
        return "_(khong tra ve bang — statement thuc thi OK)_"
    kind, cols, data = last
    if kind == "explain":
        return "```\n" + "\n".join(str(r[0]) for r in data) + "\n```"
    return md_table(cols, data)


def optimization_timing(cur):
    q = "SELECT count(*), round(sum(amount),2) FROM txn WHERE account_id = 1500"
    cur.execute("DROP INDEX IF EXISTS idx_txn_account")
    cur.execute(q); cur.fetchall()
    t0 = time.perf_counter()
    for _ in range(300):
        cur.execute(q); cur.fetchall()
    no_idx = (time.perf_counter() - t0) / 300 * 1000

    cur.execute("CREATE INDEX idx_txn_account ON txn(account_id)")
    cur.execute("ANALYZE txn")
    cur.execute(q); cur.fetchall()
    t0 = time.perf_counter()
    for _ in range(300):
        cur.execute(q); cur.fetchall()
    with_idx = (time.perf_counter() - t0) / 300 * 1000
    cur.execute("DROP INDEX IF EXISTS idx_txn_account")
    return no_idx, with_idx


def main():
    con = psycopg.connect(DSN, autocommit=True)
    cur = con.cursor()
    out = ["# SHOWCASE (PostgreSQL) — SQL operation coverage",
           "",
           "> Tu dong sinh boi `src/run_showcase_pg.py` tren PostgreSQL 16 (Docker). "
           "Cung bo query voi ban DuckDB; rieng QUALIFY/PIVOT/dayname/date_diff doi sang cu phap Postgres.",
           ""]

    for f in sorted(QUERIES.glob("*.sql")):
        override = QUERIES_PG / f.name
        src = override if override.exists() else f
        tag = " _(ban Postgres)_" if override.exists() else ""
        out.append(f"## {GROUP_NAMES.get(f.stem, f.stem)}{tag}\n")
        for title, why, sql in parse_blocks(src.read_text(encoding="utf-8")):
            out.append(f"### {title}")
            if why:
                out.append(f"*{why}*\n")
            out.append(f"```sql\n{sql}\n```\n")
            out.append(render_result(run_block(cur, sql)))
            out.append("")

    no_idx, with_idx = optimization_timing(cur)
    out.append("### Do thoi gian: truoc vs sau khi tao index")
    out.append("*CREATE INDEX idx_txn_account ON txn(account_id) + ANALYZE, trung binh 300 lan chay.*\n")
    out.append(md_table(["truong hop", "thoi gian (ms)"],
                        [("khong index", round(no_idx, 4)), ("co index", round(with_idx, 4))]))
    out.append("")

    OUT.write_text("\n".join(out), encoding="utf-8")
    con.close()
    print("Wrote", OUT.name, f"({OUT.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
