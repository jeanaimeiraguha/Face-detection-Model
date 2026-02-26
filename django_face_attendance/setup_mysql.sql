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
-- Tables will be created by Django migrations
-- But here are the expected table structures:
-- ============================================

-- 4. Person Table (stores registered users and their face encodings)
-- This table is created by Django migration
/*
CREATE TABLE IF NOT EXISTS attendance_person (
    id INT AUTO_INCREMENT PRIMARY KEY,
    full_name VARCHAR(100) NOT NULL,
    face_encoding LONGBLOB NOT NULL,  -- Stores 128-dimensional face encoding as bytes
    registered_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_full_name (full_name),
    INDEX idx_registered_at (registered_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
*/

-- 5. AttendanceRecord Table (stores daily attendance records)
-- This table is created by Django migration
/*
CREATE TABLE IF NOT EXISTS attendance_attendancerecord (
    id INT AUTO_INCREMENT PRIMARY KEY,
    person_id INT NOT NULL,
    timestamp DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    date DATE NOT NULL DEFAULT (CURRENT_DATE),
    CONSTRAINT fk_person 
        FOREIGN KEY (person_id) 
        REFERENCES attendance_person(id) 
        ON DELETE CASCADE,
    CONSTRAINT unique_attendance_per_day 
        UNIQUE (person_id, date),
    INDEX idx_date (date),
    INDEX idx_timestamp (timestamp),
    INDEX idx_person_date (person_id, date)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
*/

-- ============================================
-- Useful Queries for the Application
-- ============================================

-- 6. Query: Get all registered persons
-- SELECT id, full_name, registered_at FROM attendance_person ORDER BY registered_at DESC;

-- 7. Query: Get today's attendance
-- SELECT p.full_name, a.timestamp, a.date 
-- FROM attendance_attendancerecord a
-- JOIN attendance_person p ON a.person_id = p.id
-- WHERE a.date = CURDATE()
-- ORDER BY a.timestamp DESC;

-- 8. Query: Get attendance count by date
-- SELECT date, COUNT(*) as count 
-- FROM attendance_attendancerecord 
-- GROUP BY date 
-- ORDER BY date DESC;

-- 9. Query: Get attendance history for a specific person
-- SELECT p.full_name, a.date, a.timestamp 
-- FROM attendance_attendancerecord a
-- JOIN attendance_person p ON a.person_id = p.id
-- WHERE p.id = 1
-- ORDER BY a.date DESC;

-- 10. Query: Check if person already marked attendance today
-- SELECT COUNT(*) FROM attendance_attendancerecord 
-- WHERE person_id = 1 AND date = CURDATE();

-- 11. Query: Get total registered users count
-- SELECT COUNT(*) as total_users FROM attendance_person;

-- 12. Query: Get attendance statistics
-- SELECT 
--     COUNT(DISTINCT person_id) as unique_attendees,
--     COUNT(*) as total_records,
--     MIN(date) as first_attendance,
--     MAX(date) as last_attendance
-- FROM attendance_attendancerecord;

-- ============================================
-- Success Message
-- ============================================
SELECT 'Database face_attendance_db created successfully!' AS message;
SELECT 'Run "python manage.py migrate" to create tables.' AS next_step;