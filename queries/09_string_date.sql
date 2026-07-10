-- @title: Xu ly chuoi: viet tat + tach domain email
-- @why: upper/left + split_part — thao tac chuoi co ban.
SELECT customer_id,
       upper(left(full_name, 2))      AS initials,
       email,
       split_part(email, '@', 2)      AS domain
FROM customer
WHERE email IS NOT NULL
ORDER BY customer_id
LIMIT 10;

-- @title: Boc tach ngay giao dich
-- @why: extract(year/month), dayname — lam viec voi DATE.
SELECT txn_id, txn_date,
       extract(year  FROM txn_date) AS yr,
       extract(month FROM txn_date) AS mo,
       dayname(txn_date)            AS dow
FROM txn
ORDER BY txn_date DESC
LIMIT 10;

-- @title: Tuoi tai khoan (so ngay) tinh den moc 2025-06-01
-- @why: date_diff — chenh lech giua hai moc thoi gian.
SELECT account_id, open_date,
       date_diff('day', open_date, DATE '2025-06-01') AS age_days
FROM account
ORDER BY age_days DESC
LIMIT 10;
