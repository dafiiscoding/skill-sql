-- @title: Tao VIEW tong hop tai khoan roi truy van
-- @why: VIEW dong goi logic dung lai; query view nhu mot bang.
CREATE OR REPLACE VIEW v_account_summary AS
SELECT a.account_id, a.account_type,
       count(t.txn_id) AS n_txn,
       round(coalesce(sum(t.amount), 0), 2) AS net
FROM account a
LEFT JOIN txn t ON t.account_id = a.account_id
GROUP BY a.account_id, a.account_type;

SELECT * FROM v_account_summary ORDER BY net DESC LIMIT 10;

-- @title: Transaction — INSERT roi ROLLBACK, du lieu khong doi
-- @why: BEGIN/ROLLBACK dam bao tinh nguyen tu; sau rollback so dong tro lai nhu cu.
BEGIN TRANSACTION;
INSERT INTO txn VALUES (999999999, 1, DATE '2025-06-01', 123.45, 'DEPOSIT', 'TEST', 'ONLINE');
ROLLBACK;
SELECT count(*) AS so_dong_sau_rollback FROM txn;
