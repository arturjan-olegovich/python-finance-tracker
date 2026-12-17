CREATE DATABASE IF NOT EXISTS personal_finance
CHARACTER SET utf8mb4
COLLATE utf8mb4_unicode_ci;

USE personal_finance;


CREATE TABLE users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    login VARCHAR(100) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    last_name VARCHAR(100) NOT NULL,
    first_name VARCHAR(100) NOT NULL,
    middle_name VARCHAR(100),
    is_admin BOOLEAN NOT NULL DEFAULT FALSE
) ENGINE=InnoDB;


CREATE TABLE account_types (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL UNIQUE,
    description TEXT
) ENGINE=InnoDB;


CREATE TABLE currencies (
    id INT AUTO_INCREMENT PRIMARY KEY,
    code CHAR(3) NOT NULL UNIQUE,
    name VARCHAR(100) NOT NULL,
    symbol VARCHAR(10) NOT NULL
) ENGINE=InnoDB;


CREATE TABLE category_types (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL UNIQUE
) ENGINE=InnoDB;


CREATE TABLE transaction_types (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL UNIQUE
) ENGINE=InnoDB;


CREATE TABLE accounts (
    id INT AUTO_INCREMENT PRIMARY KEY,
    account_type_id INT NOT NULL,
    currency_id INT NOT NULL,
    user_id INT NOT NULL,
    name VARCHAR(255) NOT NULL,
    initial_balance DECIMAL(14, 2) NOT NULL DEFAULT 0,

    FOREIGN KEY (account_type_id) REFERENCES account_types(id),
    FOREIGN KEY (currency_id) REFERENCES currencies(id),
    FOREIGN KEY (user_id) REFERENCES users(id)
) ENGINE=InnoDB;


CREATE TABLE categories (
    id INT AUTO_INCREMENT PRIMARY KEY,
    category_type_id INT NOT NULL,
    parent_category_id INT,
    user_id INT NOT NULL,
    name VARCHAR(255) NOT NULL,

    FOREIGN KEY (category_type_id) REFERENCES category_types(id),
    FOREIGN KEY (parent_category_id) REFERENCES categories(id),
    FOREIGN KEY (user_id) REFERENCES users(id)
) ENGINE=InnoDB;


CREATE TABLE tags (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    name VARCHAR(100) NOT NULL,

    FOREIGN KEY (user_id) REFERENCES users(id),
    UNIQUE (user_id, name)
) ENGINE=InnoDB;


CREATE TABLE transactions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    account_id INT NOT NULL,
    to_account_id INT,
    category_id INT,
    user_id INT NOT NULL,
    transaction_type_id INT NOT NULL,
    `date` DATETIME NOT NULL,
    amount DECIMAL(14, 2) NOT NULL,
    comment TEXT,

    FOREIGN KEY (account_id) REFERENCES accounts(id),
    FOREIGN KEY (to_account_id) REFERENCES accounts(id),
    FOREIGN KEY (category_id) REFERENCES categories(id),
    FOREIGN KEY (user_id) REFERENCES users(id),
    FOREIGN KEY (transaction_type_id) REFERENCES transaction_types(id),

    CHECK (amount > 0),
    CHECK (to_account_id IS NULL OR account_id <> to_account_id),

    INDEX idx_transactions_user_date (user_id, `date`)
) ENGINE=InnoDB;


CREATE TABLE transaction_tags (
    transaction_id INT NOT NULL,
    tag_id INT NOT NULL,

    PRIMARY KEY (transaction_id, tag_id),

    FOREIGN KEY (transaction_id) REFERENCES transactions(id)
        ON DELETE CASCADE,

    FOREIGN KEY (tag_id) REFERENCES tags(id)
        ON DELETE CASCADE
) ENGINE=InnoDB;


CREATE TABLE budgets (
    id INT AUTO_INCREMENT PRIMARY KEY,
    category_id INT NOT NULL,
    user_id INT NOT NULL,
    currency_id INT NOT NULL,
    period_start DATE NOT NULL,
    period_end DATE NOT NULL,
    amount_limit DECIMAL(14, 2) NOT NULL,

    FOREIGN KEY (category_id) REFERENCES categories(id),
    FOREIGN KEY (user_id) REFERENCES users(id),
    FOREIGN KEY (currency_id) REFERENCES currencies(id),

    CHECK (amount_limit > 0),
    CHECK (period_start <= period_end),

    UNIQUE (user_id, category_id, currency_id, period_start)
) ENGINE=InnoDB;
