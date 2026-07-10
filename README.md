# SQL Analytics Operation Coverage

![SQL](https://img.shields.io/badge/SQL-operation%20coverage-blue)
![DuckDB](https://img.shields.io/badge/DuckDB-local%20analytics-yellow)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-blue)
[![CI](https://github.com/dafiiscoding/skill-sql/actions/workflows/ci.yml/badge.svg)](https://github.com/dafiiscoding/skill-sql/actions/workflows/ci.yml)

Mini banking analytics project that demonstrates practical SQL coverage across
two engines: DuckDB for local analytical SQL and PostgreSQL 16 for server-style
execution, indexing, and `EXPLAIN`.

Suggested GitHub metadata:
- Description: Mini-banking SQL showcase covering joins, aggregates, CTEs, windows, pivots, transactions, EXPLAIN, and indexing in DuckDB and PostgreSQL.
- Topics: `sql`, `duckdb`, `postgresql`, `window-functions`, `analytics`

## TL;DR

- Reproducible synthetic banking dataset, seed 42.
- Scale: 8 branches, 51 employees, 2,000 customers, 3,973 accounts, 59,207 transactions.
- Coverage: 12 SQL operation groups, each with runnable query, result table, and why it matters.
- Outputs: `SHOWCASE.md` for DuckDB and `SHOWCASE_pg.md` for PostgreSQL.
- Honest optimization note: DuckDB's columnar engine shows almost no index speedup on this small demo; PostgreSQL shows a real indexed lookup improvement in the saved showcase.

## What This Demonstrates

| Area | Covered operations |
|---|---|
| Basic query | SELECT, WHERE, ORDER BY, LIMIT, DISTINCT |
| Joins | INNER, LEFT, RIGHT, FULL OUTER, SELF, CROSS |
| Aggregation | GROUP BY, HAVING, COUNT, SUM, AVG, MIN, MAX |
| Subquery | Scalar, IN, EXISTS, correlated subquery |
| CTE | Standard CTE and recursive CTE |
| Window | RANK, ROW_NUMBER, NTILE, LAG, running total, moving average, PARTITION BY |
| Set operations | UNION ALL, INTERSECT, EXCEPT |
| Null and conditional logic | IS NULL, COALESCE, CASE |
| String/date functions | upper, left, split_part, extract, date_trunc, date_diff/dayname equivalents |
| DDL and control | CREATE TABLE, PK/FK/CHECK, VIEW, TRANSACTION, ROLLBACK |
| Pivoting | DuckDB PIVOT and PostgreSQL conditional aggregation |
| Optimization | EXPLAIN and before/after index timing |

## Showcase Excerpts

These excerpts are generated output, not hand-written examples. See the full
DuckDB run in [`SHOWCASE.md`](SHOWCASE.md) and the PostgreSQL run in
[`SHOWCASE_pg.md`](SHOWCASE_pg.md).

### Recursive CTE: organization tree

```sql
WITH RECURSIVE chain AS (
    SELECT employee_id, full_name, manager_id, role, 1 AS lvl, full_name AS path
    FROM employee
    WHERE manager_id IS NULL
    UNION ALL
    SELECT e.employee_id, e.full_name, e.manager_id, e.role,
           c.lvl + 1, c.path || ' > ' || e.full_name
    FROM employee e
    JOIN chain c ON e.manager_id = c.employee_id
)
SELECT employee_id, lvl, role, path
FROM chain
ORDER BY lvl, employee_id
LIMIT 15;
```

| employee_id | lvl | role | path |
|---:|---:|---|---|
| 1 | 1 | CEO | NV 001 |
| 2 | 2 | Regional Manager | NV 001 > NV 002 |
| 3 | 2 | Regional Manager | NV 001 > NV 003 |
| 4 | 2 | Regional Manager | NV 001 > NV 004 |
| 5 | 3 | Branch Manager | NV 001 > NV 002 > NV 005 |

### Window functions: top customers per segment

```sql
WITH cust_total AS (
    SELECT c.customer_id, c.segment, round(sum(t.amount), 2) AS net
    FROM customer c
    JOIN account a ON a.customer_id = c.customer_id
    JOIN txn t     ON t.account_id  = a.account_id
    GROUP BY c.customer_id, c.segment
)
SELECT segment, customer_id, net,
       RANK() OVER (PARTITION BY segment ORDER BY net DESC) AS rnk
FROM cust_total
QUALIFY rnk <= 3
ORDER BY segment, rnk;
```

| segment | customer_id | net | rnk |
|---|---:|---:|---:|
| RETAIL | 626 | 40,507.56 | 1 |
| RETAIL | 1289 | 31,917.05 | 2 |
| RETAIL | 1006 | 31,459.73 | 3 |
| SME | 735 | 39,199.93 | 1 |
| WEALTH | 1570 | 27,361.47 | 1 |

### Index timing: DuckDB vs PostgreSQL

| Engine | No index | With index | Note |
|---|---:|---:|---|
| DuckDB | 0.60 ms | 0.61 ms | Columnar engine; index does not help this tiny scan meaningfully. |
| PostgreSQL | 4.25 ms | 0.53 ms | Row-store lookup benefits from `CREATE INDEX` + `ANALYZE`. |

## Reproduce

DuckDB path, no server required:

```powershell
python src/build_db.py
python src/run_showcase.py
```

Verified in this session:

```text
Built bank.duckdb
  branch            8
  employee         51
  customer       2000
  account        3973
  txn           59207
Wrote SHOWCASE.md (24544 bytes)
```

PostgreSQL path, requires Docker daemon:

```powershell
docker compose -f postgres/docker-compose.yml up -d
python src/build_pg.py
python src/run_showcase_pg.py
docker compose -f postgres/docker-compose.yml down
```

If local Windows policy blocks `psycopg`/`libpq`, run the Python client inside
Docker instead:

```powershell
docker compose -f postgres/docker-compose.yml up -d
$dsn = "host=skill_sql_pg port=5432 dbname=bank user=demo password=demo"
docker run --rm --network postgres_default -v "${PWD}:/work" -w /work -e PG_DSN="$dsn" python:3.12-slim bash -lc "pip install --quiet 'psycopg[binary]' && python src/build_pg.py && python src/run_showcase_pg.py"
docker compose -f postgres/docker-compose.yml down
```

The compose file maps PostgreSQL to host port `5433` to avoid conflicts with a
local PostgreSQL instance on `5432`.

## Repo Map

```text
schema/schema.sql       DDL with PK/FK/CHECK constraints
src/build_db.py         Generate CSV data and load DuckDB
src/run_showcase.py     Run DuckDB queries and render SHOWCASE.md
src/build_pg.py         Load generated CSV data into PostgreSQL
src/run_showcase_pg.py  Run PostgreSQL queries and render SHOWCASE_pg.md
queries/                Shared SQL examples grouped by operation type
postgres/queries_pg/    PostgreSQL-specific replacements for QUALIFY/date/PIVOT syntax
SHOWCASE.md             DuckDB generated output
SHOWCASE_pg.md          PostgreSQL generated output
```

## Limitations

- The dataset is synthetic. It is designed for operation coverage, not banking realism.
- The benchmark is intentionally small; timing numbers demonstrate method and engine behavior, not production performance.
- DuckDB and PostgreSQL support different SQL dialect details, so PostgreSQL uses replacements for `QUALIFY`, `PIVOT`, and date function syntax.
- `bank.duckdb` and `data/*.csv` are generated artifacts and ignored from git; regenerate them with `python src/build_db.py`.

## CV Pitch

Built a reproducible mini-banking SQL analytics showcase covering 12 operation groups across DuckDB and PostgreSQL, including joins, recursive CTEs, window functions, pivoting, transactions, EXPLAIN, and index timing.

## License

MIT License. See [LICENSE](LICENSE).
