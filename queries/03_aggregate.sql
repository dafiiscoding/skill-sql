-- @title: So khach theo phan khuc
-- @why: GROUP BY + COUNT, nhom theo 1 cot.
SELECT segment, count(*) AS n_customers
FROM customer
GROUP BY segment
ORDER BY n_customers DESC;

-- @title: Thong ke giao dich theo loai
-- @why: Day du ham tong hop COUNT/SUM/AVG/MIN/MAX tren 1 nhom.
SELECT txn_type,
       count(*)              AS n,
       round(sum(amount), 2) AS total,
       round(avg(amount), 2) AS avg_amt,
       min(amount)           AS min_amt,
       max(amount)           AS max_amt
FROM txn
GROUP BY txn_type
ORDER BY n DESC;

-- @title: Thanh pho co tren 480 tai khoan
-- @why: HAVING loc SAU khi nhom (khac WHERE loc truoc khi nhom).
SELECT b.city, count(a.account_id) AS n_acc
FROM branch b
JOIN account a ON a.branch_id = b.branch_id
GROUP BY b.city
HAVING count(a.account_id) > 480
ORDER BY n_acc DESC;
