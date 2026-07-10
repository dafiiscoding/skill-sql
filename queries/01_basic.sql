-- @title: 10 giao dich gan nhat
-- @why: SELECT cot cu the + ORDER BY nhieu khoa + LIMIT (khong SELECT *).
SELECT txn_id, account_id, txn_date, amount, txn_type
FROM txn
ORDER BY txn_date DESC, txn_id DESC
LIMIT 10;

-- @title: Cac loai giao dich co trong he thong
-- @why: DISTINCT de lay tap gia tri duy nhat.
SELECT DISTINCT txn_type
FROM txn
ORDER BY txn_type;

-- @title: Khach WEALTH o Hanoi
-- @why: WHERE nhieu dieu kien (AND) + loc bang gia tri.
SELECT customer_id, full_name, city, segment
FROM customer
WHERE segment = 'WEALTH' AND city = 'Hanoi'
ORDER BY customer_id
LIMIT 10;
