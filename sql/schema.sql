CREATE TABLE IF NOT EXISTS employees (
    employee_id VARCHAR(10) PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    department VARCHAR(50) NOT NULL
);

CREATE TABLE IF NOT EXISTS leave_balances (
    employee_id VARCHAR(10) PRIMARY KEY
        REFERENCES employees(employee_id),
    total_leaves INTEGER NOT NULL,
    used_leaves INTEGER NOT NULL DEFAULT 0,
    CHECK (total_leaves >= 0),
    CHECK (used_leaves >= 0),
    CHECK (used_leaves <= total_leaves)
);

CREATE TABLE IF NOT EXISTS it_assets (
    asset_id VARCHAR(10) PRIMARY KEY,
    employee_id VARCHAR(10) NOT NULL
        REFERENCES employees(employee_id),
    asset_type VARCHAR(50) NOT NULL,
    asset_name VARCHAR(100) NOT NULL
);

CREATE TABLE IF NOT EXISTS employee_accounts (
    employee_id VARCHAR(10) PRIMARY KEY
        REFERENCES employees(employee_id),

    email VARCHAR(255) UNIQUE NOT NULL,

    password_hash TEXT NOT NULL,

    is_active BOOLEAN NOT NULL DEFAULT TRUE
);