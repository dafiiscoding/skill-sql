-- @title: Tien gui theo thang (CTE)
-- @why: WITH tach buoc tinh trung gian cho de doc, dung lai duoc.
WITH monthly AS (
    SELECT date_trunc('month', txn_date) AS mth, sum(amount) AS total
    FROM txn
    WHERE txn_type = 'DEPOSIT'
    GROUP BY 1
)
SELECT mth, round(total, 2) AS total
FROM monthly
ORDER BY mth DESC
LIMIT 6;

-- @title: Cay to chuc tu CEO (RECURSIVE CTE)
-- @why: WITH RECURSIVE duyet quan he cha-con (manager_id), tinh cap bac + duong dan.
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
