-- @title: Tai khoan co tong tien gui tren muc trung binh
-- @why: Scalar subquery — tra ve 1 gia tri dung trong HAVING.
SELECT account_id, round(sum(amount), 2) AS deposits
FROM txn
WHERE txn_type = 'DEPOSIT'
GROUP BY account_id
HAVING sum(amount) > (SELECT avg(amount) FROM txn WHERE txn_type = 'DEPOSIT')
ORDER BY deposits DESC
LIMIT 10;

-- @title: Khach WEALTH/SME co tai khoan vay
-- @why: Subquery voi IN — loc theo tap khoa lay tu bang khac.
SELECT DISTINCT c.customer_id, c.segment
FROM customer c
WHERE c.customer_id IN (SELECT customer_id FROM account WHERE account_type = 'LOAN')
  AND c.segment IN ('WEALTH', 'SME')
ORDER BY c.customer_id
LIMIT 10;

-- @title: Khach co it nhat 1 tai khoan da dong
-- @why: EXISTS — chi can ton tai 1 hang khop, thuong nhanh hon IN.
SELECT c.customer_id, c.full_name
FROM customer c
WHERE EXISTS (SELECT 1 FROM account a
              WHERE a.customer_id = c.customer_id AND a.status = 'CLOSED')
ORDER BY c.customer_id
LIMIT 10;

-- @title: So giao dich moi tai khoan (correlated subquery)
-- @why: Correlated — subquery chay theo tung hang ngoai (tham chieu a.account_id).
SELECT a.account_id,
       (SELECT count(*) FROM txn t WHERE t.account_id = a.account_id) AS n_txn
FROM account a
ORDER BY n_txn DESC
LIMIT 10;
