# Face Recognition Attendance System

A complete face recognition attendance system built with Django and MySQL.

## Features

- Face registration with webcam
- Real-time face recognition attendance
- MySQL database storage
- Professional dashboard UI
- Attendance log with unique daily records

## Requirements

- Python 3.8+
- MySQL Server (XAMPP recommended for local development)
- Webcam

## Installation

### 1. MySQL Setup

Start MySQL server (via XAMPP or standalone), then create the database:

```sql
CREATE DATABASE face_attendance_db;
```

Or with a dedicated user:

```sql
CREATE DATABASE face_attendance_db;
CREATE USER 'faceuser'@'localhost' IDENTIFIED BY 'StrongPassword123';
GRANT ALL PRIVILEGES ON face_attendance_db.* TO 'faceuser'@'localhost';
FLUSH PRIVILEGES;
```

### 2. Python Environment

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Database Migration

```bash
python manage.py makemigrations
python manage.py migrate
```

### 4. Run Server

```bash
python manage.py runserver
```

Visit http://127.0.0.1:8000 in your browser.

## Usage

1. **Register Faces**: Go to "Register Face" and add users with their name and face capture
2. **Take Attendance**: Go to "Start Attendance" to mark attendance via face recognition
3. **View Logs**: Check attendance history in "Attendance Log"

## Configuration

Database settings are in `config/settings.py`. Default configuration:

```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': 'face_attendance_db',
        'USER': 'root',
        'PASSWORD': '',
        'HOST': 'localhost',
        'PORT': '3306',
    }
}
```

## Tech Stack

- **Backend**: Django 4.0+
- **Database**: MySQL
- **Face Recognition**: face-recognition library (dlib-based)
- **Image Processing**: OpenCV, Pillow
- **Frontend**: HTML5, CSS3, JavaScript (vanilla)