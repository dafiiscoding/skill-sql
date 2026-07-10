-- @title: PIVOT — tong tien theo loai giao dich x nam
-- @why: Postgres khong co lenh PIVOT -> dung conditional aggregation (SUM(CASE WHEN ...)).
SELECT extract(year FROM txn_date)::int AS yr,
       round(sum(CASE WHEN txn_type = 'DEPOSIT'    THEN amount END), 2) AS "DEPOSIT",
       round(sum(CASE WHEN txn_type = 'FEE'        THEN amount END), 2) AS "FEE",
       round(sum(CASE WHEN txn_type = 'INTEREST'   THEN amount END), 2) AS "INTEREST",
       round(sum(CASE WHEN txn_type = 'TRANSFER'   THEN amount END), 2) AS "TRANSFER",
       round(sum(CASE WHEN txn_type = 'WITHDRAWAL' THEN amount END), 2) AS "WITHDRAWAL"
FROM txn
GROUP BY 1
ORDER BY 1;
