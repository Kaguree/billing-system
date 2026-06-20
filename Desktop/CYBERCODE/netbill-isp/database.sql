-- ============================================
-- NetBill ISP Database Schema
-- Run this in MySQL (e.g. via phpMyAdmin, MySQL
-- Workbench, or the mysql command line) before
-- starting the Flask app.
-- ============================================

CREATE DATABASE IF NOT EXISTS netbill_isp;
USE netbill_isp;

-- ----------------------------
-- Users table (admin/cashier logins)
-- ----------------------------
CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL,  -- stored as a hashed password, never plain text
    role ENUM('admin', 'cashier') DEFAULT 'cashier',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ----------------------------
-- Packages table (internet plans)
-- ----------------------------
CREATE TABLE IF NOT EXISTS packages (
    id INT AUTO_INCREMENT PRIMARY KEY,
    package_name VARCHAR(100) NOT NULL,
    speed_mbps INT NOT NULL,
    price DECIMAL(10,2) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ----------------------------
-- Customers table
-- ----------------------------
CREATE TABLE IF NOT EXISTS customers (
    id INT AUTO_INCREMENT PRIMARY KEY,
    full_name VARCHAR(150) NOT NULL,
    phone VARCHAR(20) NOT NULL,
    email VARCHAR(150),
    address VARCHAR(255),
    package_id INT,
    status ENUM('active', 'expired', 'suspended') DEFAULT 'active',
    installation_date DATE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (package_id) REFERENCES packages(id) ON DELETE SET NULL
);

-- ----------------------------
-- Payments table
-- ----------------------------
CREATE TABLE IF NOT EXISTS payments (
    id INT AUTO_INCREMENT PRIMARY KEY,
    invoice_number VARCHAR(20) NOT NULL UNIQUE,
    customer_id INT NOT NULL,
    amount DECIMAL(10,2) NOT NULL,
    payment_method ENUM('Cash', 'M-Pesa', 'Bank') NOT NULL,
    payment_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (customer_id) REFERENCES customers(id) ON DELETE CASCADE
);

-- ----------------------------
-- Sample starting data (optional — delete if you want to start empty)
-- ----------------------------
INSERT INTO packages (package_name, speed_mbps, price) VALUES
('Basic', 5, 2000),
('Standard', 10, 3500),
('Premium', 20, 6000);

INSERT INTO customers (full_name, phone, email, address, package_id, status, installation_date) VALUES
('John Mwangi', '0712345678', 'john@example.com', 'Nairobi', 2, 'active', '2026-01-15'),
('Mary Wanjiku', '0723456789', 'mary@example.com', 'Nairobi', 1, 'active', '2026-02-10');

-- Default admin login (username: admin / password: admin123)
-- This password is stored hashed (SHA-256) to match app.py's hash_password()
-- function. The hash below corresponds to the plain password "admin123".
INSERT INTO users (username, password, role) VALUES
('admin', '240be518fabd2724ddb6f04eeb1da5967448d7e831c08c8fa822809f74c720a9', 'admin');