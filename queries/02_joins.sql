-- @title: INNER JOIN — tai khoan + chu + chi nhanh
-- @why: Noi 3 bang qua khoa ngoai, chi lay hang khop ca 3.
SELECT a.account_id, c.full_name, b.city, a.account_type
FROM account a
JOIN customer c ON a.customer_id = c.customer_id
JOIN branch   b ON a.branch_id  = b.branch_id
ORDER BY a.account_id
LIMIT 10;

-- @title: LEFT JOIN — tai khoan KHONG co giao dich
-- @why: LEFT JOIN giu het hang ben trai; loc IS NULL de tim cai khong khop.
SELECT a.account_id, a.account_type, count(t.txn_id) AS n_txn
FROM account a
LEFT JOIN txn t ON t.account_id = a.account_id
GROUP BY a.account_id, a.account_type
HAVING count(t.txn_id) = 0
ORDER BY a.account_id
LIMIT 10;

-- @title: RIGHT JOIN — moi chi nhanh deu hien, ke ca it tai khoan
-- @why: RIGHT JOIN giu het hang ben phai (branch) du ben trai thieu.
SELECT b.city, count(a.account_id) AS n_acc
FROM account a
RIGHT JOIN branch b ON a.branch_id = b.branch_id
GROUP BY b.city
ORDER BY n_acc DESC;

-- @title: FULL OUTER JOIN — thanh pho co khach vs co chi nhanh
-- @why: FULL JOIN gop ca hai phia; COALESCE de gop khoa.
WITH cust_city AS (SELECT DISTINCT city FROM customer),
     br_city   AS (SELECT DISTINCT city FROM branch)
SELECT COALESCE(cc.city, bc.city) AS city,
       cc.city IS NOT NULL AS has_customer,
       bc.city IS NOT NULL AS has_branch
FROM cust_city cc
FULL OUTER JOIN br_city bc ON cc.city = bc.city
ORDER BY city;

-- @title: SELF JOIN — nhan vien va quan ly truc tiep
-- @why: Join bang voi chinh no qua manager_id.
SELECT e.employee_id, e.full_name AS nhan_vien, e.role, m.full_name AS quan_ly
FROM employee e
LEFT JOIN employee m ON e.manager_id = m.employee_id
ORDER BY e.employee_id
LIMIT 12;

-- @title: CROSS JOIN — ma tran segment x loai tai khoan
-- @why: Tich Descartes, dung khi can sinh moi to hop.
SELECT s.segment, t.account_type
FROM (SELECT DISTINCT segment FROM customer) s
CROSS JOIN (SELECT DISTINCT account_type FROM account) t
ORDER BY s.segment, t.account_type
LIMIT 10;
