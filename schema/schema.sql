-- ============================================================
-- skill-sql — schema mini-banking (DDL operation coverage)
-- CREATE TABLE + PRIMARY KEY + FOREIGN KEY + NOT NULL + CHECK
-- self-reference (employee.manager_id) cho recursive CTE.
-- ============================================================

DROP TABLE IF EXISTS txn;
DROP TABLE IF EXISTS account;
DROP TABLE IF EXISTS customer;
DROP TABLE IF EXISTS employee;
DROP TABLE IF EXISTS branch;

CREATE TABLE branch (
    branch_id    INTEGER PRIMARY KEY,
    branch_name  VARCHAR NOT NULL,
    city         VARCHAR NOT NULL,
    opened_date  DATE    NOT NULL
);

CREATE TABLE employee (
    employee_id  INTEGER PRIMARY KEY,
    full_name    VARCHAR NOT NULL,
    branch_id    INTEGER REFERENCES branch(branch_id),       -- nullable: CEO khong thuoc branch
    manager_id   INTEGER REFERENCES employee(employee_id),   -- self-ref: hierarchy
    role         VARCHAR NOT NULL,
    hire_date    DATE    NOT NULL,
    salary       DECIMAL(12,2) CHECK (salary >= 0)
);

CREATE TABLE customer (
    customer_id  INTEGER PRIMARY KEY,
    full_name    VARCHAR NOT NULL,
    city         VARCHAR NOT NULL,
    segment      VARCHAR NOT NULL,        -- RETAIL / SME / WEALTH
    signup_date  DATE    NOT NULL,
    email        VARCHAR                  -- nullable: demo xu ly NULL
);

CREATE TABLE account (
    account_id    INTEGER PRIMARY KEY,
    customer_id   INTEGER NOT NULL REFERENCES customer(customer_id),
    branch_id     INTEGER NOT NULL REFERENCES branch(branch_id),
    account_type  VARCHAR NOT NULL,       -- SAVINGS / CHECKING / LOAN / CARD
    open_date     DATE    NOT NULL,
    status        VARCHAR NOT NULL        -- ACTIVE / DORMANT / CLOSED
);

CREATE TABLE txn (
    txn_id      BIGINT  PRIMARY KEY,
    account_id  INTEGER NOT NULL REFERENCES account(account_id),
    txn_date    DATE    NOT NULL,
    amount      DECIMAL(14,2) NOT NULL,
    txn_type    VARCHAR NOT NULL,         -- DEPOSIT / WITHDRAWAL / FEE / INTEREST / TRANSFER
    category    VARCHAR,                  -- nullable
    channel     VARCHAR NOT NULL          -- ATM / ONLINE / BRANCH / POS
);
