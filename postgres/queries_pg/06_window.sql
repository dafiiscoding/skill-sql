-- @title: Top 3 khach theo gia tri rong, trong tung phan khuc
-- @why: Postgres khong co QUALIFY -> boc window trong subquery roi WHERE.
WITH cust_total AS (
    SELECT c.customer_id, c.segment, round(sum(t.amount), 2) AS net
    FROM customer c
    JOIN account a ON a.customer_id = c.customer_id
    JOIN txn t     ON t.account_id  = a.account_id
    GROUP BY c.customer_id, c.segment
),
ranked AS (
    SELECT segment, customer_id, net,
           RANK() OVER (PARTITION BY segment ORDER BY net DESC) AS rnk
    FROM cust_total
)
SELECT segment, customer_id, net, rnk
FROM ranked
WHERE rnk <= 3
ORDER BY segment, rnk;

-- @title: Tien gui theo thang: luy ke + trung binh truot + thay doi MoM
-- @why: Window khong PARTITION: running total (SUM OVER), moving average (ROWS BETWEEN), LAG.
WITH m AS (
    SELECT date_trunc('month', txn_date) AS mth, sum(amount) AS total
    FROM txn WHERE txn_type = 'DEPOSIT' GROUP BY 1
)
SELECT mth,
       round(total, 2) AS total,
       round(sum(total) OVER (ORDER BY mth), 2) AS running_total,
       round(avg(total) OVER (ORDER BY mth ROWS BETWEEN 2 PRECEDING AND CURRENT ROW), 2) AS ma3,
       round(total - LAG(total) OVER (ORDER BY mth), 2) AS mom_change
FROM m
ORDER BY mth DESC
LIMIT 8;

-- @title: Chia tai khoan thanh tu phan vi theo so giao dich
-- @why: NTILE(4) chia nhom deu; ROW_NUMBER danh so duy nhat.
WITH a AS (SELECT account_id, count(*) AS n FROM txn GROUP BY 1)
SELECT account_id, n,
       NTILE(4)     OVER (ORDER BY n)      AS quartile,
       ROW_NUMBER() OVER (ORDER BY n DESC) AS rn
FROM a
ORDER BY n DESC
LIMIT 10;
