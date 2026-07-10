-- @title: PIVOT — tong tien theo loai giao dich x nam
-- @why: PIVOT xoay gia tri cot (txn_type) thanh nhieu cot, tong hop theo nam.
PIVOT (SELECT extract(year FROM txn_date) AS yr, txn_type, amount FROM txn)
ON txn_type
USING round(sum(amount), 2)
GROUP BY yr
ORDER BY yr;
