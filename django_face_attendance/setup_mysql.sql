-- ============================================
-- Face Recognition Attendance System
-- Complete MySQL Database Setup
-- ============================================

-- 1. Create Database
CREATE DATABASE IF NOT EXISTS face_attendance_db 
CHARACTER SET utf8mb4 
COLLATE utf8mb4_unicode_ci;

-- 2. Use the database
USE face_attendance_db;

-- 3. Create dedicated user (optional - uncomment if needed)
-- CREATE USER IF NOT EXISTS 'faceuser'@'localhost' IDENTIFIED BY 'StrongPassword123';
-- GRANT ALL PRIVILEGES ON face_attendance_db.* TO 'faceuser'@'localhost';
-- FLUSH PRIVILEGES;

-- ============================================
-- Table Structures (Created by Django migrations)
-- ============================================

-- Person Table: Stores registered users with face encodings
CREATE TABLE IF NOT EXISTS attendance_person (
    id INT AUTO_INCREMENT PRIMARY KEY,
    full_name VARCHAR(100) NOT NULL,
    face_encoding LONGBLOB NOT NULL COMMENT 'Stores 128-dimensional face encoding as binary',
    registered_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
    INDEX idx_full_name (full_name),
    INDEX idx_registered_at (registered_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- AttendanceRecord Table: Stores daily attendance with unique constraint
CREATE TABLE IF NOT EXISTS attendance_attendancerecord (
    id INT AUTO_INCREMENT PRIMARY KEY,
    person_id INT NOT NULL,
    timestamp DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
    date DATE NOT NULL DEFAULT (CURRENT_DATE),
    CONSTRAINT fk_attendance_person 
        FOREIGN KEY (person_id) 
        REFERENCES attendance_person(id) 
        ON DELETE CASCADE,
    CONSTRAINT unique_attendance_per_day 
        UNIQUE (person_id, date),
    INDEX idx_date (date),
    INDEX idx_timestamp (timestamp),
    INDEX idx_person_date (person_id, date)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================
-- Django Internal Tables (Created automatically)
-- ============================================
CREATE TABLE IF NOT EXISTS django_migrations (
    id INT AUTO_INCREMENT PRIMARY KEY,
    app VARCHAR(255) NOT NULL,
    name VARCHAR(255) NOT NULL,
    applied DATETIME(6) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS django_content_type (
    id INT AUTO_INCREMENT PRIMARY KEY,
    app_label VARCHAR(100) NOT NULL,
    model VARCHAR(100) NOT NULL,
    UNIQUE KEY django_content_type_app_label_model (app_label, model)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS auth_permission (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    content_type_id INT NOT NULL,
    codename VARCHAR(100) NOT NULL,
    CONSTRAINT fk_permission_content_type FOREIGN KEY (content_type_id) REFERENCES django_content_type(id),
    UNIQUE KEY auth_permission_content_type_id_codename (content_type_id, codename)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS auth_group (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(150) NOT NULL UNIQUE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS auth_group_permissions (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    group_id INT NOT NULL,
    permission_id INT NOT NULL,
    CONSTRAINT fk_groupperm_group FOREIGN KEY (group_id) REFERENCES auth_group(id),
    CONSTRAINT fk_groupperm_perm FOREIGN KEY (permission_id) REFERENCES auth_permission(id),
    UNIQUE KEY auth_group_permissions_group_id_permission_id (group_id, permission_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS django_admin_log (
    id INT AUTO_INCREMENT PRIMARY KEY,
    action_time DATETIME(6) NOT NULL,
    object_id LONGTEXT,
    object_repr VARCHAR(200) NOT NULL,
    action_flag SMALLINT UNSIGNED NOT NULL,
    change_message LONGTEXT NOT NULL,
    content_type_id INT,
    user_id INT,
    CONSTRAINT fk_adminlog_content_type FOREIGN KEY (content_type_id) REFERENCES django_content_type(id),
    CONSTRAINT fk_adminlog_user FOREIGN KEY (user_id) REFERENCES auth_user(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS django_session (
    session_key VARCHAR(40) NOT NULL PRIMARY KEY,
    session_data LONGTEXT NOT NULL,
    expire_date DATETIME(6) NOT NULL,
    INDEX idx_django_session_expire_date (expire_date)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ============================================
-- Useful Queries for the Application
-- ============================================

-- Get all registered persons
SELECT id, full_name, registered_at FROM attendance_person ORDER BY registered_at DESC;

-- Get today's attendance with names
SELECT p.full_name, a.timestamp, a.date 
FROM attendance_attendancerecord a
JOIN attendance_person p ON a.person_id = p.id
WHERE a.date = CURDATE()
ORDER BY a.timestamp DESC;

-- Get attendance count by date
SELECT date, COUNT(*) as count 
FROM attendance_attendancerecord 
GROUP BY date 
ORDER BY date DESC;

-- Get attendance history for a specific person (replace 1 with person_id)
SELECT p.full_name, a.date, a.timestamp 
FROM attendance_attendancerecord a
JOIN attendance_person p ON a.person_id = p.id
WHERE p.id = 1
ORDER BY a.date DESC;

-- Check if person already marked attendance today (replace 1 with person_id)
SELECT COUNT(*) as already_marked FROM attendance_attendancerecord 
WHERE person_id = 1 AND date = CURDATE();

-- Get total registered users count
SELECT COUNT(*) as total_users FROM attendance_person;

-- Get today's attendance count
SELECT COUNT(*) as today_count FROM attendance_attendancerecord WHERE date = CURDATE();

-- Get attendance statistics
SELECT 
    COUNT(DISTINCT person_id) as unique_attendees,
    COUNT(*) as total_records,
    MIN(date) as first_attendance,
    MAX(date) as last_attendance
FROM attendance_attendancerecord;

-- Get persons who haven't marked attendance today
SELECT p.id, p.full_name 
FROM attendance_person p
WHERE NOT EXISTS (
    SELECT 1 FROM attendance_attendancerecord a 
    WHERE a.person_id = p.id AND a.date = CURDATE()
);

-- Get monthly attendance summary
SELECT 
    DATE_FORMAT(date, '%Y-%m') as month,
    COUNT(DISTINCT person_id) as unique_attendees,
    COUNT(*) as total_attendance
FROM attendance_attendancerecord
GROUP BY DATE_FORMAT(date, '%Y-%m')
ORDER BY month DESC;

-- ============================================
-- Success Message
-- ============================================
SELECT 'Database face_attendance_db created successfully!' AS message;