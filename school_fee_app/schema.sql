CREATE DATABASE IF NOT EXISTS school_fee_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE school_fee_db;


CREATE TABLE students (
id INT AUTO_INCREMENT PRIMARY KEY,
roll_no VARCHAR(30) UNIQUE NOT NULL,
name VARCHAR(120) NOT NULL,
email VARCHAR(120) UNIQUE NOT NULL,
password_hash VARCHAR(128) NOT NULL,
standard VARCHAR(10),
section VARCHAR(5),
parent_phone VARCHAR(20),
created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);


CREATE TABLE fee_transactions (
id INT AUTO_INCREMENT PRIMARY KEY,
student_id INT NOT NULL,
amount DOUBLE NOT NULL,
currency VARCHAR(10) DEFAULT 'INR',
stripe_session_id VARCHAR(200),
status VARCHAR(30) DEFAULT 'pending',
created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
FOREIGN KEY (student_id) REFERENCES students(id)
);