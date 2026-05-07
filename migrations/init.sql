CREATE DATABASE IF NOT EXISTS farmsmart;
USE farmsmart;

CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(150) UNIQUE NOT NULL,
    password_hash VARCHAR(256) NOT NULL DEFAULT '',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS expenses (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    crop_type VARCHAR(50) NOT NULL,
    seed_cost FLOAT DEFAULT 0,
    fertilizer_cost FLOAT DEFAULT 0,
    labor_cost FLOAT DEFAULT 0,
    irrigation_cost FLOAT DEFAULT 0,
    transport_cost FLOAT DEFAULT 0,
    other_cost FLOAT DEFAULT 0,
    farm_size FLOAT NOT NULL,
    date DATE NOT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS income (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    crop_type VARCHAR(50) NOT NULL,
    amount FLOAT NOT NULL,
    quantity FLOAT NOT NULL,
    date DATE NOT NULL,
    expense_id INT DEFAULT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (expense_id) REFERENCES expenses(id) ON DELETE SET NULL
);

CREATE INDEX idx_income_expense_id ON income(expense_id);

CREATE TABLE IF NOT EXISTS predictions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    crop_type VARCHAR(50) NOT NULL,
    seed_cost FLOAT DEFAULT 0,
    fertilizer_cost FLOAT DEFAULT 0,
    labor_cost FLOAT DEFAULT 0,
    irrigation_cost FLOAT DEFAULT 0,
    transport_cost FLOAT DEFAULT 0,
    farm_size FLOAT NOT NULL,
    predicted_revenue FLOAT NOT NULL,
    predicted_profit FLOAT NOT NULL,
    model_tier VARCHAR(20) NOT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);
