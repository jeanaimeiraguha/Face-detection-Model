@echo off
echo ============================================
echo Face Recognition Attendance System Setup
echo ============================================
echo.

echo Step 1: Creating MySQL database...
echo Please make sure MySQL is running (via XAMPP or standalone)
echo.
echo Run this command in MySQL:
echo CREATE DATABASE face_attendance_db;
echo.
pause

echo.
echo Step 2: Activating virtual environment...
call venv\Scripts\activate

echo.
echo Step 3: Installing dependencies...
pip install django mysqlclient numpy pillow opencv-python face-recognition

echo.
echo Step 4: Running migrations...
python manage.py makemigrations
python manage.py migrate

echo.
echo ============================================
echo Setup complete!
echo.
echo To start the server, run:
echo   python manage.py runserver
echo.
echo Then open http://127.0.0.1:8000 in your browser
echo ============================================
pause