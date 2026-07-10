# SHOWCASE — SQL operation coverage

> Tu dong sinh boi `src/run_showcase.py` tren `bank.duckdb`. Moi muc = cau hoi -> SQL -> ket qua -> ly do.

## Truy van co ban (SELECT/WHERE/ORDER/DISTINCT)

### 10 giao dich gan nhat
*SELECT cot cu the + ORDER BY nhieu khoa + LIMIT (khong SELECT *).*

```sql
SELECT txn_id, account_id, txn_date, amount, txn_type
FROM txn
ORDER BY txn_date DESC, txn_id DESC
LIMIT 10;
```

| txn_id | account_id | txn_date | amount | txn_type |
| --- | --- | --- | --- | --- |
| 58644 | 3936 | 2025-06-01 | -28.86 | FEE |
| 58418 | 3920 | 2025-06-01 | 1,531.39 | DEPOSIT |
| 58165 | 3900 | 2025-06-01 | -240.88 | WITHDRAWAL |
| 58015 | 3889 | 2025-06-01 | 143.29 | INTEREST |
| 56583 | 3800 | 2025-06-01 | -1,438.52 | WITHDRAWAL |
| 55369 | 3719 | 2025-06-01 | -13.38 | FEE |
| 54509 | 3660 | 2025-06-01 | 76.21 | INTEREST |
| 54303 | 3648 | 2025-06-01 | -28.41 | FEE |
| 54097 | 3637 | 2025-06-01 | 1,662.54 | DEPOSIT |
| 53471 | 3595 | 2025-06-01 | 894.90 | DEPOSIT |

### Cac loai giao dich co trong he thong
*DISTINCT de lay tap gia tri duy nhat.*

```sql
SELECT DISTINCT txn_type
FROM txn
ORDER BY txn_type;
```

| txn_type |
| --- |
| DEPOSIT |
| FEE |
| INTEREST |
| TRANSFER |
| WITHDRAWAL |

### Khach WEALTH o Hanoi
*WHERE nhieu dieu kien (AND) + loc bang gia tri.*

```sql
SELECT customer_id, full_name, city, segment
FROM customer
WHERE segment = 'WEALTH' AND city = 'Hanoi'
ORDER BY customer_id
LIMIT 10;
```

| customer_id | full_name | city | segment |
| --- | --- | --- | --- |
| 26 | KH 0026 | Hanoi | WEALTH |
| 93 | KH 0093 | Hanoi | WEALTH |
| 107 | KH 0107 | Hanoi | WEALTH |
| 141 | KH 0141 | Hanoi | WEALTH |
| 214 | KH 0214 | Hanoi | WEALTH |
| 273 | KH 0273 | Hanoi | WEALTH |
| 380 | KH 0380 | Hanoi | WEALTH |
| 440 | KH 0440 | Hanoi | WEALTH |
| 518 | KH 0518 | Hanoi | WEALTH |
| 540 | KH 0540 | Hanoi | WEALTH |

## JOIN (INNER/LEFT/RIGHT/FULL/SELF/CROSS)

### INNER JOIN — tai khoan + chu + chi nhanh
*Noi 3 bang qua khoa ngoai, chi lay hang khop ca 3.*

```sql
SELECT a.account_id, c.full_name, b.city, a.account_type
FROM account a
JOIN customer c ON a.customer_id = c.customer_id
JOIN branch   b ON a.branch_id  = b.branch_id
ORDER BY a.account_id
LIMIT 10;
```

| account_id | full_name | city | account_type |
| --- | --- | --- | --- |
| 1 | KH 0001 | Hai Phong | CHECKING |
| 2 | KH 0001 | Da Nang | CARD |
| 3 | KH 0002 | HCMC | CHECKING |
| 4 | KH 0003 | Nha Trang | CHECKING |
| 5 | KH 0004 | Hai Phong | SAVINGS |
| 6 | KH 0004 | Hai Phong | CARD |
| 7 | KH 0005 | Hai Phong | SAVINGS |
| 8 | KH 0005 | Vinh | CHECKING |
| 9 | KH 0006 | HCMC | CHECKING |
| 10 | KH 0006 | Hue | LOAN |

### LEFT JOIN — tai khoan KHONG co giao dich
*LEFT JOIN giu het hang ben trai; loc IS NULL de tim cai khong khop.*

```sql
SELECT a.account_id, a.account_type, count(t.txn_id) AS n_txn
FROM account a
LEFT JOIN txn t ON t.account_id = a.account_id
GROUP BY a.account_id, a.account_type
HAVING count(t.txn_id) = 0
ORDER BY a.account_id
LIMIT 10;
```

| account_id | account_type | n_txn |
| --- | --- | --- |
| 42 | CHECKING | 0 |
| 128 | CARD | 0 |
| 142 | LOAN | 0 |
| 235 | CARD | 0 |
| 242 | CHECKING | 0 |
| 264 | CARD | 0 |
| 283 | LOAN | 0 |
| 314 | CHECKING | 0 |
| 405 | CHECKING | 0 |
| 406 | CHECKING | 0 |

### RIGHT JOIN — moi chi nhanh deu hien, ke ca it tai khoan
*RIGHT JOIN giu het hang ben phai (branch) du ben trai thieu.*

```sql
SELECT b.city, count(a.account_id) AS n_acc
FROM account a
RIGHT JOIN branch b ON a.branch_id = b.branch_id
GROUP BY b.city
ORDER BY n_acc DESC;
```

| city | n_acc |
| --- | --- |
| Nha Trang | 529 |
| Da Nang | 502 |
| Hanoi | 500 |
| Hai Phong | 497 |
| HCMC | 495 |
| Can Tho | 490 |
| Vinh | 487 |
| Hue | 473 |

### FULL OUTER JOIN — thanh pho co khach vs co chi nhanh
*FULL JOIN gop ca hai phia; COALESCE de gop khoa.*

```sql
WITH cust_city AS (SELECT DISTINCT city FROM customer),
     br_city   AS (SELECT DISTINCT city FROM branch)
SELECT COALESCE(cc.city, bc.city) AS city,
       cc.city IS NOT NULL AS has_customer,
       bc.city IS NOT NULL AS has_branch
FROM cust_city cc
FULL OUTER JOIN br_city bc ON cc.city = bc.city
ORDER BY city;
```

| city | has_customer | has_branch |
| --- | --- | --- |
| Can Tho | true | true |
| Da Nang | true | true |
| HCMC | true | true |
| Hai Phong | true | true |
| Hanoi | true | true |
| Hue | true | true |
| Nha Trang | true | true |
| Vinh | true | true |

### SELF JOIN — nhan vien va quan ly truc tiep
*Join bang voi chinh no qua manager_id.*

```sql
SELECT e.employee_id, e.full_name AS nhan_vien, e.role, m.full_name AS quan_ly
FROM employee e
LEFT JOIN employee m ON e.manager_id = m.employee_id
ORDER BY e.employee_id
LIMIT 12;
```

| employee_id | nhan_vien | role | quan_ly |
| --- | --- | --- | --- |
| 1 | NV 001 | CEO | NULL |
| 2 | NV 002 | Regional Manager | NV 001 |
| 3 | NV 003 | Regional Manager | NV 001 |
| 4 | NV 004 | Regional Manager | NV 001 |
| 5 | NV 005 | Branch Manager | NV 002 |
| 6 | NV 006 | Branch Manager | NV 004 |
| 7 | NV 007 | Branch Manager | NV 004 |
| 8 | NV 008 | Branch Manager | NV 004 |
| 9 | NV 009 | Branch Manager | NV 002 |
| 10 | NV 010 | Branch Manager | NV 004 |

_(12 hang, hien 10)_

### CROSS JOIN — ma tran segment x loai tai khoan
*Tich Descartes, dung khi can sinh moi to hop.*

```sql
SELECT s.segment, t.account_type
FROM (SELECT DISTINCT segment FROM customer) s
CROSS JOIN (SELECT DISTINCT account_type FROM account) t
ORDER BY s.segment, t.account_type
LIMIT 10;
```

| segment | account_type |
| --- | --- |
| RETAIL | CARD |
| RETAIL | CHECKING |
| RETAIL | LOAN |
| RETAIL | SAVINGS |
| SME | CARD |
| SME | CHECKING |
| SME | LOAN |
| SME | SAVINGS |
| WEALTH | CARD |
| WEALTH | CHECKING |

## Aggregate & GROUP BY / HAVING

### So khach theo phan khuc
*GROUP BY + COUNT, nhom theo 1 cot.*

```sql
SELECT segment, count(*) AS n_customers
FROM customer
GROUP BY segment
ORDER BY n_customers DESC;
```

| segment | n_customers |
| --- | --- |
| RETAIL | 1208 |
| SME | 402 |
| WEALTH | 390 |

### Thong ke giao dich theo loai
*Day du ham tong hop COUNT/SUM/AVG/MIN/MAX tren 1 nhom.*

```sql
SELECT txn_type,
       count(*)              AS n,
       round(sum(amount), 2) AS total,
       round(avg(amount), 2) AS avg_amt,
       min(amount)           AS min_amt,
       max(amount)           AS max_amt
FROM txn
GROUP BY txn_type
ORDER BY n DESC;
```

| txn_type | n | total | avg_amt | min_amt | max_amt |
| --- | --- | --- | --- | --- | --- |
| WITHDRAWAL | 19695 | -29,695,737.39 | -1,507.78 | -2,999.99 | -20.04 |
| TRANSFER | 9917 | 620,506.44 | 62.57 | -3,999.52 | 3,999.71 |
| DEPOSIT | 9896 | 25,039,794.66 | 2,530.29 | 50.22 | 4,999.99 |
| INTEREST | 9882 | 995,464.06 | 100.74 | 1.01 | 199.98 |
| FEE | 9817 | -151,862.85 | -15.47 | -30.00 | -1.00 |

### Thanh pho co tren 480 tai khoan
*HAVING loc SAU khi nhom (khac WHERE loc truoc khi nhom).*

```sql
SELECT b.city, count(a.account_id) AS n_acc
FROM branch b
JOIN account a ON a.branch_id = b.branch_id
GROUP BY b.city
HAVING count(a.account_id) > 480
ORDER BY n_acc DESC;
```

| city | n_acc |
| --- | --- |
| Nha Trang | 529 |
| Da Nang | 502 |
| Hanoi | 500 |
| Hai Phong | 497 |
| HCMC | 495 |
| Can Tho | 490 |
| Vinh | 487 |

## Subquery (scalar/IN/EXISTS/correlated)

### Tai khoan co tong tien gui tren muc trung binh
*Scalar subquery — tra ve 1 gia tri dung trong HAVING.*

```sql
SELECT account_id, round(sum(amount), 2) AS deposits
FROM txn
WHERE txn_type = 'DEPOSIT'
GROUP BY account_id
HAVING sum(amount) > (SELECT avg(amount) FROM txn WHERE txn_type = 'DEPOSIT')
ORDER BY deposits DESC
LIMIT 10;
```

| account_id | deposits |
| --- | --- |
| 668 | 34,135.62 |
| 2581 | 31,238.15 |
| 2117 | 30,584.41 |
| 2669 | 28,929.84 |
| 1020 | 28,757.44 |
| 261 | 28,673.00 |
| 3676 | 28,153.60 |
| 1843 | 27,993.20 |
| 238 | 27,508.42 |
| 3788 | 27,414.90 |

### Khach WEALTH/SME co tai khoan vay
*Subquery voi IN — loc theo tap khoa lay tu bang khac.*

```sql
SELECT DISTINCT c.customer_id, c.segment
FROM customer c
WHERE c.customer_id IN (SELECT customer_id FROM account WHERE account_type = 'LOAN')
  AND c.segment IN ('WEALTH', 'SME')
ORDER BY c.customer_id
LIMIT 10;
```

| customer_id | segment |
| --- | --- |
| 7 | SME |
| 15 | SME |
| 26 | WEALTH |
| 30 | SME |
| 31 | WEALTH |
| 39 | WEALTH |
| 49 | SME |
| 67 | WEALTH |
| 73 | SME |
| 78 | SME |

### Khach co it nhat 1 tai khoan da dong
*EXISTS — chi can ton tai 1 hang khop, thuong nhanh hon IN.*

```sql
SELECT c.customer_id, c.full_name
FROM customer c
WHERE EXISTS (SELECT 1 FROM account a
              WHERE a.customer_id = c.customer_id AND a.status = 'CLOSED')
ORDER BY c.customer_id
LIMIT 10;
```

| customer_id | full_name |
| --- | --- |
| 1 | KH 0001 |
| 13 | KH 0013 |
| 16 | KH 0016 |
| 17 | KH 0017 |
| 19 | KH 0019 |
| 22 | KH 0022 |
| 29 | KH 0029 |
| 31 | KH 0031 |
| 34 | KH 0034 |
| 38 | KH 0038 |

### So giao dich moi tai khoan (correlated subquery)
*Correlated — subquery chay theo tung hang ngoai (tham chieu a.account_id).*

```sql
SELECT a.account_id,
       (SELECT count(*) FROM txn t WHERE t.account_id = a.account_id) AS n_txn
FROM account a
ORDER BY n_txn DESC
LIMIT 10;
```

| account_id | n_txn |
| --- | --- |
| 65 | 30 |
| 181 | 30 |
| 169 | 30 |
| 33 | 30 |
| 331 | 30 |
| 152 | 30 |
| 366 | 30 |
| 82 | 30 |
| 231 | 30 |
| 422 | 30 |

## CTE & Recursive CTE

### Tien gui theo thang (CTE)
*WITH tach buoc tinh trung gian cho de doc, dung lai duoc.*

```sql
WITH monthly AS (
    SELECT date_trunc('month', txn_date) AS mth, sum(amount) AS total
    FROM txn
    WHERE txn_type = 'DEPOSIT'
    GROUP BY 1
)
SELECT mth, round(total, 2) AS total
FROM monthly
ORDER BY mth DESC
LIMIT 6;
```

| mth | total |
| --- | --- |
| 2025-06-01 00:00:00 | 51,085.37 |
| 2025-05-01 00:00:00 | 1,550,616.65 |
| 2025-04-01 00:00:00 | 1,467,375.53 |
| 2025-03-01 00:00:00 | 1,442,615.06 |
| 2025-02-01 00:00:00 | 1,393,203.61 |
| 2025-01-01 00:00:00 | 1,409,013.85 |

### Cay to chuc tu CEO (RECURSIVE CTE)
*WITH RECURSIVE duyet quan he cha-con (manager_id), tinh cap bac + duong dan.*

```sql
WITH RECURSIVE chain AS (
    SELECT employee_id, full_name, manager_id, role, 1 AS lvl, full_name AS path
    FROM employee
    WHERE manager_id IS NULL
    UNION ALL
    SELECT e.employee_id, e.full_name, e.manager_id, e.role,
           c.lvl + 1, c.path || ' > ' || e.full_name
    FROM employee e
    JOIN chain c ON e.manager_id = c.employee_id
)
SELECT employee_id, lvl, role, path
FROM chain
ORDER BY lvl, employee_id
LIMIT 15;
```

| employee_id | lvl | role | path |
| --- | --- | --- | --- |
| 1 | 1 | CEO | NV 001 |
| 2 | 2 | Regional Manager | NV 001 > NV 002 |
| 3 | 2 | Regional Manager | NV 001 > NV 003 |
| 4 | 2 | Regional Manager | NV 001 > NV 004 |
| 5 | 3 | Branch Manager | NV 001 > NV 002 > NV 005 |
| 6 | 3 | Branch Manager | NV 001 > NV 004 > NV 006 |
| 7 | 3 | Branch Manager | NV 001 > NV 004 > NV 007 |
| 8 | 3 | Branch Manager | NV 001 > NV 004 > NV 008 |
| 9 | 3 | Branch Manager | NV 001 > NV 002 > NV 009 |
| 10 | 3 | Branch Manager | NV 001 > NV 004 > NV 010 |

_(15 hang, hien 10)_

## Window functions

### Top 3 khach theo gia tri rong, trong tung phan khuc
*RANK() OVER (PARTITION BY ...) + QUALIFY de loc theo hang window.*

```sql
WITH cust_total AS (
    SELECT c.customer_id, c.segment, round(sum(t.amount), 2) AS net
    FROM customer c
    JOIN account a ON a.customer_id = c.customer_id
    JOIN txn t     ON t.account_id  = a.account_id
    GROUP BY c.customer_id, c.segment
)
SELECT segment, customer_id, net,
       RANK() OVER (PARTITION BY segment ORDER BY net DESC) AS rnk
FROM cust_total
QUALIFY rnk <= 3
ORDER BY segment, rnk;
```

| segment | customer_id | net | rnk |
| --- | --- | --- | --- |
| RETAIL | 626 | 40,507.56 | 1 |
| RETAIL | 1289 | 31,917.05 | 2 |
| RETAIL | 1006 | 31,459.73 | 3 |
| SME | 735 | 39,199.93 | 1 |
| SME | 587 | 25,444.23 | 2 |
| SME | 1108 | 23,833.80 | 3 |
| WEALTH | 1570 | 27,361.47 | 1 |
| WEALTH | 591 | 23,533.83 | 2 |
| WEALTH | 1899 | 22,470.77 | 3 |

### Tien gui theo thang: luy ke + trung binh truot + thay doi MoM
*Window khong PARTITION: running total (SUM OVER), moving average (ROWS BETWEEN), LAG.*

```sql
WITH m AS (
    SELECT date_trunc('month', txn_date) AS mth, sum(amount) AS total
    FROM txn WHERE txn_type = 'DEPOSIT' GROUP BY 1
)
SELECT mth,
       round(total, 2) AS total,
       round(sum(total) OVER (ORDER BY mth), 2) AS running_total,
       round(avg(total) OVER (ORDER BY mth ROWS BETWEEN 2 PRECEDING AND CURRENT ROW), 2) AS ma3,
       round(total - LAG(total) OVER (ORDER BY mth), 2) AS mom_change
FROM m
ORDER BY mth DESC
LIMIT 8;
```

| mth | total | running_total | ma3 | mom_change |
| --- | --- | --- | --- | --- |
| 2025-06-01 00:00:00 | 51,085.37 | 25,039,794.66 | 1,023,025.85 | -1,499,531.28 |
| 2025-05-01 00:00:00 | 1,550,616.65 | 24,988,709.29 | 1,486,869.08 | 83,241.12 |
| 2025-04-01 00:00:00 | 1,467,375.53 | 23,438,092.64 | 1,434,398.07 | 24,760.47 |
| 2025-03-01 00:00:00 | 1,442,615.06 | 21,970,717.11 | 1,414,944.17 | 49,411.45 |
| 2025-02-01 00:00:00 | 1,393,203.61 | 20,528,102.05 | 1,437,875.84 | -15,810.24 |
| 2025-01-01 00:00:00 | 1,409,013.85 | 19,134,898.44 | 1,433,658.73 | -102,396.20 |
| 2024-12-01 00:00:00 | 1,511,410.05 | 17,725,884.59 | 1,366,532.03 | 130,857.75 |
| 2024-11-01 00:00:00 | 1,380,552.30 | 16,214,474.54 | 1,213,367.06 | 172,918.56 |

### Chia tai khoan thanh tu phan vi theo so giao dich
*NTILE(4) chia nhom deu; ROW_NUMBER danh so duy nhat.*

```sql
WITH a AS (SELECT account_id, count(*) AS n FROM txn GROUP BY 1)
SELECT account_id, n,
       NTILE(4)     OVER (ORDER BY n)      AS quartile,
       ROW_NUMBER() OVER (ORDER BY n DESC) AS rn
FROM a
ORDER BY n DESC
LIMIT 10;
```

| account_id | n | quartile | rn |
| --- | --- | --- | --- |
| 797 | 30 | 4 | 1 |
| 873 | 30 | 4 | 2 |
| 521 | 30 | 4 | 3 |
| 494 | 30 | 4 | 4 |
| 1295 | 30 | 4 | 5 |
| 3694 | 30 | 4 | 6 |
| 1292 | 30 | 4 | 7 |
| 484 | 30 | 4 | 8 |
| 2094 | 30 | 4 | 9 |
| 1352 | 30 | 4 | 10 |

## Set operations (UNION/INTERSECT/EXCEPT)

### Khach co CA tai khoan tiet kiem va vay
*INTERSECT — giao cua hai tap khoa.*

```sql
SELECT customer_id FROM account WHERE account_type = 'SAVINGS'
INTERSECT
SELECT customer_id FROM account WHERE account_type = 'LOAN'
ORDER BY customer_id
LIMIT 10;
```

| customer_id |
| --- |
| 22 |
| 29 |
| 40 |
| 80 |
| 97 |
| 102 |
| 110 |
| 112 |
| 119 |
| 121 |

### Khach co tiet kiem nhung KHONG vay
*EXCEPT — hieu cua hai tap (co o tap 1, khong co o tap 2).*

```sql
SELECT customer_id FROM account WHERE account_type = 'SAVINGS'
EXCEPT
SELECT customer_id FROM account WHERE account_type = 'LOAN'
ORDER BY customer_id
LIMIT 10;
```

| customer_id |
| --- |
| 4 |
| 5 |
| 12 |
| 13 |
| 21 |
| 27 |
| 32 |
| 41 |
| 44 |
| 47 |

### Dem khach theo san pham (gop nhieu truy van)
*UNION ALL — noi nhieu ket qua co cung cau truc, giu het hang.*

```sql
SELECT 'has_loan' AS product, count(*) AS n
FROM (SELECT DISTINCT customer_id FROM account WHERE account_type = 'LOAN')
UNION ALL
SELECT 'has_card', count(*)
FROM (SELECT DISTINCT customer_id FROM account WHERE account_type = 'CARD');
```

| product | n |
| --- | --- |
| has_loan | 667 |
| has_card | 701 |

## NULL handling & CASE

### Hien email, thay NULL bang nhan
*COALESCE thay NULL; "IS NULL" tra ve co/khong thieu.*

```sql
SELECT customer_id,
       COALESCE(email, '(khong co email)') AS email,
       email IS NULL AS missing
FROM customer
ORDER BY missing DESC, customer_id
LIMIT 10;
```

| customer_id | email | missing |
| --- | --- | --- |
| 3 | (khong co email) | true |
| 10 | (khong co email) | true |
| 13 | (khong co email) | true |
| 27 | (khong co email) | true |
| 29 | (khong co email) | true |
| 40 | (khong co email) | true |
| 48 | (khong co email) | true |
| 50 | (khong co email) | true |
| 63 | (khong co email) | true |
| 67 | (khong co email) | true |

### Phan loai giao dich theo huong va do lon
*CASE WHEN tao nhom phai sinh (vao/ra, nho/vua/lon).*

```sql
SELECT CASE WHEN amount < 0 THEN 'OUT' ELSE 'IN' END AS direction,
       CASE WHEN abs(amount) < 100  THEN 'small'
            WHEN abs(amount) < 1000 THEN 'mid'
            ELSE 'large' END AS size_bucket,
       count(*) AS n
FROM txn
GROUP BY 1, 2
ORDER BY 1, 2;
```

| direction | size_bucket | n |
| --- | --- | --- |
| IN | large | 11910 |
| IN | mid | 7873 |
| IN | small | 5070 |
| OUT | large | 16808 |
| OUT | mid | 7084 |
| OUT | small | 10462 |

### Ty le giao dich thieu category
*count(*) dem het, count(cot) bo qua NULL -> do duoc % thieu.*

```sql
SELECT count(*) AS total,
       count(category) AS non_null_cat,
       count(*) - count(category) AS null_cat,
       round(100.0 * (count(*) - count(category)) / count(*), 1) AS pct_null
FROM txn;
```

| total | non_null_cat | null_cat | pct_null |
| --- | --- | --- | --- |
| 59207 | 49380 | 9827 | 16.60 |

## Ham chuoi & ngay

### Xu ly chuoi: viet tat + tach domain email
*upper/left + split_part — thao tac chuoi co ban.*

```sql
SELECT customer_id,
       upper(left(full_name, 2))      AS initials,
       email,
       split_part(email, '@', 2)      AS domain
FROM customer
WHERE email IS NOT NULL
ORDER BY customer_id
LIMIT 10;
```

| customer_id | initials | email | domain |
| --- | --- | --- | --- |
| 1 | KH | cust1@mail.com | mail.com |
| 2 | KH | cust2@mail.com | mail.com |
| 4 | KH | cust4@mail.com | mail.com |
| 5 | KH | cust5@mail.com | mail.com |
| 6 | KH | cust6@mail.com | mail.com |
| 7 | KH | cust7@mail.com | mail.com |
| 8 | KH | cust8@mail.com | mail.com |
| 9 | KH | cust9@mail.com | mail.com |
| 11 | KH | cust11@mail.com | mail.com |
| 12 | KH | cust12@mail.com | mail.com |

### Boc tach ngay giao dich
*extract(year/month), dayname — lam viec voi DATE.*

```sql
SELECT txn_id, txn_date,
       extract(year  FROM txn_date) AS yr,
       extract(month FROM txn_date) AS mo,
       dayname(txn_date)            AS dow
FROM txn
ORDER BY txn_date DESC
LIMIT 10;
```

| txn_id | txn_date | yr | mo | dow |
| --- | --- | --- | --- | --- |
| 3 | 2025-06-01 | 2025 | 6 | Sunday |
| 449 | 2025-06-01 | 2025 | 6 | Sunday |
| 585 | 2025-06-01 | 2025 | 6 | Sunday |
| 1284 | 2025-06-01 | 2025 | 6 | Sunday |
| 1451 | 2025-06-01 | 2025 | 6 | Sunday |
| 1775 | 2025-06-01 | 2025 | 6 | Sunday |
| 2406 | 2025-06-01 | 2025 | 6 | Sunday |
| 2849 | 2025-06-01 | 2025 | 6 | Sunday |
| 3026 | 2025-06-01 | 2025 | 6 | Sunday |
| 3126 | 2025-06-01 | 2025 | 6 | Sunday |

### Tuoi tai khoan (so ngay) tinh den moc 2025-06-01
*date_diff — chenh lech giua hai moc thoi gian.*

```sql
SELECT account_id, open_date,
       date_diff('day', open_date, DATE '2025-06-01') AS age_days
FROM account
ORDER BY age_days DESC
LIMIT 10;
```

| account_id | open_date | age_days |
| --- | --- | --- |
| 130 | 2018-01-24 | 2685 |
| 51 | 2018-02-23 | 2655 |
| 3958 | 2018-03-10 | 2640 |
| 1031 | 2018-04-03 | 2616 |
| 214 | 2018-04-27 | 2592 |
| 2164 | 2018-06-16 | 2542 |
| 515 | 2018-06-24 | 2534 |
| 701 | 2018-06-24 | 2534 |
| 1790 | 2018-07-18 | 2510 |
| 883 | 2018-08-08 | 2489 |

## VIEW & Transaction

### Tao VIEW tong hop tai khoan roi truy van
*VIEW dong goi logic dung lai; query view nhu mot bang.*

```sql
CREATE OR REPLACE VIEW v_account_summary AS
SELECT a.account_id, a.account_type,
       count(t.txn_id) AS n_txn,
       round(coalesce(sum(t.amount), 0), 2) AS net
FROM account a
LEFT JOIN txn t ON t.account_id = a.account_id
GROUP BY a.account_id, a.account_type;

SELECT * FROM v_account_summary ORDER BY net DESC LIMIT 10;
```

| account_id | account_type | n_txn | net |
| --- | --- | --- | --- |
| 668 | CHECKING | 14 | 33,058.09 |
| 2495 | CHECKING | 26 | 28,662.66 |
| 2508 | CHECKING | 25 | 27,993.06 |
| 3788 | LOAN | 30 | 25,198.07 |
| 261 | SAVINGS | 25 | 24,970.55 |
| 1095 | CARD | 18 | 24,332.25 |
| 2672 | SAVINGS | 15 | 24,014.77 |
| 2134 | CHECKING | 20 | 23,851.82 |
| 541 | CHECKING | 20 | 23,289.79 |
| 1520 | CHECKING | 19 | 23,204.39 |

### Transaction — INSERT roi ROLLBACK, du lieu khong doi
*BEGIN/ROLLBACK dam bao tinh nguyen tu; sau rollback so dong tro lai nhu cu.*

```sql
BEGIN TRANSACTION;
INSERT INTO txn VALUES (999999999, 1, DATE '2025-06-01', 123.45, 'DEPOSIT', 'TEST', 'ONLINE');
ROLLBACK;
SELECT count(*) AS so_dong_sau_rollback FROM txn;
```

| so_dong_sau_rollback |
| --- |
| 59207 |

## PIVOT

### PIVOT — tong tien theo loai giao dich x nam
*PIVOT xoay gia tri cot (txn_type) thanh nhieu cot, tong hop theo nam.*

```sql
PIVOT (SELECT extract(year FROM txn_date) AS yr, txn_type, amount FROM txn)
ON txn_type
USING round(sum(amount), 2)
GROUP BY yr
ORDER BY yr;
```

| yr | DEPOSIT | FEE | INTEREST | TRANSFER | WITHDRAWAL |
| --- | --- | --- | --- | --- | --- |
| 2018 | 16,820.02 | -48.33 | 736.15 | -4,043.98 | -19,028.89 |
| 2019 | 92,823.01 | -706.00 | 2,890.52 | -6,114.07 | -123,057.64 |
| 2020 | 308,514.95 | -1,925.32 | 11,959.08 | 19,980.40 | -417,608.69 |
| 2021 | 857,420.19 | -5,285.20 | 29,965.76 | 8,609.57 | -1,001,522.94 |
| 2022 | 1,831,269.06 | -10,727.17 | 66,340.91 | 135,280.52 | -2,059,452.04 |
| 2023 | 4,010,047.54 | -24,194.60 | 157,215.57 | 117,178.04 | -4,744,824.73 |
| 2024 | 10,608,989.82 | -62,985.95 | 426,804.38 | -9,928.00 | -12,394,223.36 |
| 2025 | 7,313,910.07 | -45,990.28 | 299,551.69 | 359,543.96 | -8,936,019.10 |

## Optimization (EXPLAIN + index)

### EXPLAIN — xem ke hoach thuc thi truy van loc theo account_id
*EXPLAIN cho thay optimizer lam gi (scan/filter) — buoc dau toi uu.*

```sql
EXPLAIN
SELECT count(*), round(sum(amount), 2)
FROM txn
WHERE account_id = 1500;
```

```
┌───────────────────────────┐
│         PROJECTION        │
│    ────────────────────   │
│        count_star()       │
│   round(sum(amount), 2)   │
│                           │
│           ~1 row          │
└─────────────┬─────────────┘
┌─────────────┴─────────────┐
│    UNGROUPED_AGGREGATE    │
│    ────────────────────   │
│        Aggregates:        │
│        count_star()       │
│    sum_no_overflow(#0)    │
└─────────────┬─────────────┘
┌─────────────┴─────────────┐
│         PROJECTION        │
│    ────────────────────   │
│           amount          │
│                           │
│          ~40 rows         │
└─────────────┬─────────────┘
┌─────────────┴─────────────┐
│          SEQ_SCAN         │
│    ────────────────────   │
│    Table: bank.main.txn   │
│   Type: Sequential Scan   │
│    Projections: amount    │
│                           │
│          Filters:         │
│      account_id=1500      │
│                           │
│          ~40 rows         │
└───────────────────────────┘

```

### Do thoi gian: truoc vs sau khi tao index
*CREATE INDEX idx_txn_account ON txn(account_id), trung binh 300 lan chay.*

| truong hop | thoi gian (ms) |
| --- | --- |
| khong index | 4.89 |
| co index | 4.85 |

_Ghi chu: tren 59k dong, chenh lech nho; muc dich la minh hoa EXPLAIN + cach do thoi gian that, khong phai ket qua benchmark lon._
