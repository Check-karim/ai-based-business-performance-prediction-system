-- ============================================================
-- BizPredict AI - Business Performance Prediction Database
-- ============================================================
-- Run this script in MySQL to set up the database:
--   mysql -u root -p < database.sql
-- ============================================================

CREATE DATABASE IF NOT EXISTS business_prediction_db
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE business_prediction_db;

-- ------------------------------------------------------------
-- Users table (admin + regular users)
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    username VARCHAR(50) NOT NULL UNIQUE,
    email VARCHAR(120) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    role ENUM('admin', 'user') NOT NULL DEFAULT 'user',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_users_role (role),
    INDEX idx_users_email (email)
) ENGINE=InnoDB;

-- ------------------------------------------------------------
-- Business metrics submitted by users
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS business_metrics (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    revenue DECIMAL(15, 2) NOT NULL,
    expenses DECIMAL(15, 2) NOT NULL,
    employees INT NOT NULL,
    marketing_spend DECIMAL(15, 2) NOT NULL,
    customer_count INT NOT NULL,
    service_unit VARCHAR(50) NOT NULL DEFAULT 'Irembo',
    month VARCHAR(20) NOT NULL,
    year INT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    INDEX idx_metrics_user (user_id),
    INDEX idx_metrics_period (year, month)
) ENGINE=InnoDB;

-- ------------------------------------------------------------
-- AI prediction results
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS predictions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    metric_id INT NOT NULL,
    predicted_revenue DECIMAL(15, 2) NOT NULL,
    predicted_profit DECIMAL(15, 2) NOT NULL,
    performance_score DECIMAL(5, 1) NOT NULL,
    confidence_score DECIMAL(5, 1) NOT NULL,
    growth_rate DECIMAL(8, 2) NOT NULL DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (metric_id) REFERENCES business_metrics(id) ON DELETE CASCADE,
    INDEX idx_predictions_user (user_id),
    INDEX idx_predictions_metric (metric_id)
) ENGINE=InnoDB;

-- ------------------------------------------------------------
-- Default admin account
-- Username: admin
-- Password: admin
-- ------------------------------------------------------------
INSERT INTO users (name, username, email, password_hash, role)
VALUES (
    'Administrator',
    'admin',
    'admin@bizpredict.ai',
    'scrypt:32768:8:1$9NpkAqEyCDzZeXDD$02c73b4980605e4eec944c8d77d88ed744033f18ea89290356904536437cafc2346f7b6e262e17c4fde70d021d4a9327846eeca7abb5dd74f5736bfb02671b0d',
    'admin'
) ON DUPLICATE KEY UPDATE username = username;

-- ------------------------------------------------------------
-- Migration for existing databases (run if upgrading):
-- ALTER TABLE users ADD COLUMN name VARCHAR(100) NOT NULL DEFAULT 'User' AFTER id;
-- UPDATE users SET name = 'Administrator' WHERE username = 'admin';
-- ALTER TABLE business_metrics ADD COLUMN service_unit VARCHAR(50) NOT NULL DEFAULT 'Irembo' AFTER customer_count;
-- ------------------------------------------------------------
