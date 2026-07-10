"""run_showcase.py — chay moi query trong queries/ va sinh SHOWCASE.md.

Chay: python src/run_showcase.py
- Parse cac block "-- @title: / -- @why:" trong tung file .sql.
- Chay tren bank.duckdb, render ket qua thanh bang markdown.
- Them muc do thoi gian truoc/sau khi tao INDEX (optimization).
"""
from pathlib import Path
from decimal import Decimal
import time

import duckdb

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "bank.duckdb"
QUERIES = ROOT / "queries"
OUT = ROOT / "SHOWCASE.md"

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
    "11_pivot": "PIVOT",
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
        sql = "\n".join(sql_lines).strip()
        blocks.append((title, why, sql))
    return blocks


def fmt(v):
    if v is None:
        return "NULL"
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, (int,)):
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


def run_block(con, sql):
    """Chay (co the nhieu statement); tra ve ket qua cua statement cuoi co cot."""
    last = None
    for stmt in (s.strip() for s in sql.split(";")):
        if not stmt:
            continue
        res = con.execute(stmt)
        if con.description:
            cols = [d[0] for d in con.description]
            data = res.fetchall()
            kind = "explain" if stmt.lstrip().upper().startswith("EXPLAIN") else "table"
            last = (kind, cols, data)
    return last


def render_result(last):
    if last is None:
        return "_(khong tra ve bang — statement thuc thi OK)_"
    kind, cols, data = last
    if kind == "explain":
        text = "\n".join(str(r[-1]) for r in data)
        return f"```\n{text}\n```"
    return md_table(cols, data)


def optimization_timing(con):
    q = "SELECT count(*), round(sum(amount),2) FROM txn WHERE account_id = 1500"
    con.execute("DROP INDEX IF EXISTS idx_txn_account")
    con.execute(q).fetchall()  # warmup
    t0 = time.perf_counter()
    for _ in range(300):
        con.execute(q).fetchall()
    no_idx = (time.perf_counter() - t0) / 300 * 1000

    con.execute("CREATE INDEX idx_txn_account ON txn(account_id)")
    con.execute(q).fetchall()
    t0 = time.perf_counter()
    for _ in range(300):
        con.execute(q).fetchall()
    with_idx = (time.perf_counter() - t0) / 300 * 1000
    con.execute("DROP INDEX IF EXISTS idx_txn_account")
    return no_idx, with_idx


def main():
    con = duckdb.connect(str(DB_PATH))
    out = ["# SHOWCASE — SQL operation coverage",
           "",
           "> Tu dong sinh boi `src/run_showcase.py` tren `bank.duckdb`. "
           "Moi muc = cau hoi -> SQL -> ket qua -> ly do.",
           ""]

    for f in sorted(QUERIES.glob("*.sql")):
        group = GROUP_NAMES.get(f.stem, f.stem)
        out.append(f"## {group}\n")
        for title, why, sql in parse_blocks(f.read_text(encoding="utf-8")):
            out.append(f"### {title}")
            if why:
                out.append(f"*{why}*\n")
            out.append(f"```sql\n{sql}\n```\n")
            out.append(render_result(run_block(con, sql)))
            out.append("")

    # optimization timing
    no_idx, with_idx = optimization_timing(con)
    out.append("### Do thoi gian: truoc vs sau khi tao index")
    out.append("*CREATE INDEX idx_txn_account ON txn(account_id), trung binh 300 lan chay.*\n")
    out.append(md_table(
        ["truong hop", "thoi gian (ms)"],
        [("khong index", round(no_idx, 4)), ("co index", round(with_idx, 4))]))
    out.append(f"\n_Ghi chu: tren 59k dong, chenh lech nho; muc dich la minh hoa EXPLAIN + cach do thoi gian that, "
               f"khong phai ket qua benchmark lon._")
    out.append("")

    OUT.write_text("\n".join(out), encoding="utf-8")
    con.close()
    print("Wrote", OUT.name, f"({OUT.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
