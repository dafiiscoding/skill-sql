-- @title: Khach co CA tai khoan tiet kiem va vay
-- @why: INTERSECT — giao cua hai tap khoa.
SELECT customer_id FROM account WHERE account_type = 'SAVINGS'
INTERSECT
SELECT customer_id FROM account WHERE account_type = 'LOAN'
ORDER BY customer_id
LIMIT 10;

-- @title: Khach co tiet kiem nhung KHONG vay
-- @why: EXCEPT — hieu cua hai tap (co o tap 1, khong co o tap 2).
SELECT customer_id FROM account WHERE account_type = 'SAVINGS'
EXCEPT
SELECT customer_id FROM account WHERE account_type = 'LOAN'
ORDER BY customer_id
LIMIT 10;

-- @title: Dem khach theo san pham (gop nhieu truy van)
-- @why: UNION ALL — noi nhieu ket qua co cung cau truc, giu het hang.
SELECT 'has_loan' AS product, count(*) AS n
FROM (SELECT DISTINCT customer_id FROM account WHERE account_type = 'LOAN')
UNION ALL
SELECT 'has_card', count(*)
FROM (SELECT DISTINCT customer_id FROM account WHERE account_type = 'CARD');
