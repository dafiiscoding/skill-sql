-- @title: EXPLAIN — xem ke hoach thuc thi truy van loc theo account_id
-- @why: EXPLAIN cho thay optimizer lam gi (scan/filter) — buoc dau toi uu.
EXPLAIN
SELECT count(*), round(sum(amount), 2)
FROM txn
WHERE account_id = 1500;

-- Ghi chu: phan do thoi gian truoc/sau khi tao INDEX nam trong src/run_showcase.py
-- (CREATE INDEX idx_txn_account ON txn(account_id)), de do bang dong ho that.
