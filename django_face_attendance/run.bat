@echo off
echo ============================================
echo Starting Face Recognition Attendance System
echo ============================================
echo.

echo Activating virtual environment...
call venv\Scripts\activate

echo.
echo Starting Django development server...
echo.
echo Open http://127.0.0.1:8000 in your browser
echo.
python manage.py runserver