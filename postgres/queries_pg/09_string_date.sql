-- @title: Xu ly chuoi: viet tat + tach domain email
-- @why: upper/left + split_part — thao tac chuoi co ban (giong DuckDB).
SELECT customer_id,
       upper(left(full_name, 2))      AS initials,
       email,
       split_part(email, '@', 2)      AS domain
FROM customer
WHERE email IS NOT NULL
ORDER BY customer_id
LIMIT 10;

-- @title: Boc tach ngay giao dich
-- @why: Postgres dung to_char(...,'FMDay') thay cho dayname() cua DuckDB.
SELECT txn_id, txn_date,
       extract(year  FROM txn_date)::int AS yr,
       extract(month FROM txn_date)::int AS mo,
       trim(to_char(txn_date, 'FMDay')) AS dow
FROM txn
ORDER BY txn_date DESC
LIMIT 10;

-- @title: Tuoi tai khoan (so ngay) tinh den moc 2025-06-01
-- @why: Postgres tru hai DATE ra so ngay (khong dung date_diff).
SELECT account_id, open_date,
       (DATE '2025-06-01' - open_date) AS age_days
FROM account
ORDER BY age_days DESC
LIMIT 10;
