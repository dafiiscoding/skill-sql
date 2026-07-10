-- @title: Hien email, thay NULL bang nhan
-- @why: COALESCE thay NULL; "IS NULL" tra ve co/khong thieu.
SELECT customer_id,
       COALESCE(email, '(khong co email)') AS email,
       email IS NULL AS missing
FROM customer
ORDER BY missing DESC, customer_id
LIMIT 10;

-- @title: Phan loai giao dich theo huong va do lon
-- @why: CASE WHEN tao nhom phai sinh (vao/ra, nho/vua/lon).
SELECT CASE WHEN amount < 0 THEN 'OUT' ELSE 'IN' END AS direction,
       CASE WHEN abs(amount) < 100  THEN 'small'
            WHEN abs(amount) < 1000 THEN 'mid'
            ELSE 'large' END AS size_bucket,
       count(*) AS n
FROM txn
GROUP BY 1, 2
ORDER BY 1, 2;

-- @title: Ty le giao dich thieu category
-- @why: count(*) dem het, count(cot) bo qua NULL -> do duoc % thieu.
SELECT count(*) AS total,
       count(category) AS non_null_cat,
       count(*) - count(category) AS null_cat,
       round(100.0 * (count(*) - count(category)) / count(*), 1) AS pct_null
FROM txn;
