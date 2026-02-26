import cv2
import numpy as np
from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.utils import timezone
from django.db import IntegrityError
from .models import Person, AttendanceRecord
import base64
import io
from PIL import Image

# Try to import face_recognition, fall back to OpenCV only if not available
try:
    import face_recognition
    FACE_RECOGNITION_AVAILABLE = True
except ImportError:
    FACE_RECOGNITION_AVAILABLE = False
    print("WARNING: face_recognition not installed. Using OpenCV face detection only.")


def dashboard(request):
    """Main dashboard view"""
    total_persons = Person.objects.count()
    today = timezone.now().date()
    today_attendance = AttendanceRecord.objects.filter(date=today).count()
    recent_attendance = AttendanceRecord.objects.select_related('person').order_by('-timestamp')[:10]
    
    context = {
        'total_persons': total_persons,
        'today_attendance': today_attendance,
        'recent_attendance': recent_attendance,
        'face_recognition_available': FACE_RECOGNITION_AVAILABLE,
    }
    return render(request, 'attendance/dashboard.html', context)


def register(request):
    """Face registration view"""
    return render(request, 'attendance/register.html', {'face_recognition_available': FACE_RECOGNITION_AVAILABLE})


def attendance(request):
    """Attendance marking view"""
    persons = Person.objects.all()
    return render(request, 'attendance/attendance.html', {
        'persons': persons,
        'face_recognition_available': FACE_RECOGNITION_AVAILABLE
    })


def log(request):
    """Attendance log view"""
    records = AttendanceRecord.objects.select_related('person').order_by('-timestamp')[:50]
    return render(request, 'attendance/log.html', {'records': records})


@csrf_exempt
def capture_face(request):
    """Capture and encode face from webcam image"""
    if request.method != 'POST':
        return JsonResponse({'success': False, 'error': 'POST method required'})
    
    try:
        data = request.POST.get('image') or request.POST.get('image_data')
        name = request.POST.get('name', '').strip()
        
        if not name:
            return JsonResponse({'success': False, 'error': 'Name is required'})
        
        if not data:
            return JsonResponse({'success': False, 'error': 'No image data provided'})
        
        # Decode base64 image
        if ',' in data:
            data = data.split(',')[1]
        
        img_data = base64.b64decode(data)
        image = Image.open(io.BytesIO(img_data))
        image = image.convert('RGB')
        
        # Convert to numpy array
        img_array = np.array(image)
        
        if FACE_RECOGNITION_AVAILABLE:
            # Use face_recognition library
            face_encodings = face_recognition.face_encodings(img_array)
            
            if len(face_encodings) == 0:
                return JsonResponse({'success': False, 'error': 'No face detected. Please try again.'})
            
            if len(face_encodings) > 1:
                return JsonResponse({'success': False, 'error': 'Multiple faces detected. Please ensure only one face is visible.'})
            
            # Get the first face encoding
            encoding = face_encodings[0]
            encoding_bytes = encoding.tobytes()
        else:
            # Use OpenCV face detection
            gray = cv2.cvtColor(img_array, cv2.COLOR_RGB2GRAY)
            face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
            faces = face_cascade.detectMultiScale(gray, 1.3, 5)
            
            if len(faces) == 0:
                return JsonResponse({'success': False, 'error': 'No face detected. Please try again.'})
            
            if len(faces) > 1:
                return JsonResponse({'success': False, 'error': 'Multiple faces detected. Please ensure only one face is visible.'})
            
            # Generate a simple encoding from face region
            x, y, w, h = faces[0]
            face_region = gray[y:y+h, x:x+w]
            face_resized = cv2.resize(face_region, (128, 128))
            encoding_bytes = face_resized.tobytes()
        
        # Save to database
        person = Person(full_name=name, face_encoding=encoding_bytes)
        person.save()
        
        return JsonResponse({
            'success': True,
            'message': f'{name} registered successfully!',
            'person_id': person.id
        })
        
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)})


@csrf_exempt
def recognize_face(request):
    """Recognize face and mark attendance"""
    if request.method != 'POST':
        return JsonResponse({'success': False, 'error': 'POST method required'})
    
    try:
        data = request.POST.get('image')
        
        if not data:
            return JsonResponse({'success': False, 'error': 'No image data provided'})
        
        # Decode base64 image
        if ',' in data:
            data = data.split(',')[1]
        
        img_data = base64.b64decode(data)
        image = Image.open(io.BytesIO(img_data))
        image = image.convert('RGB')
        
        # Convert to numpy array
        img_array = np.array(image)
        
        # Resize for faster processing
        small_frame = cv2.resize(img_array, (0, 0), fx=0.25, fy=0.25)
        
        if FACE_RECOGNITION_AVAILABLE:
            # Use face_recognition library
            face_encodings = face_recognition.face_encodings(small_frame)
            
            if len(face_encodings) == 0:
                return JsonResponse({'success': False, 'error': 'No face detected', 'name': 'Unknown'})
            
            # Get all stored encodings
            persons = Person.objects.all()
            known_encodings = []
            known_names = []
            known_ids = []
            
            for person in persons:
                encoding = np.frombuffer(person.face_encoding, dtype=np.float64)
                known_encodings.append(encoding)
                known_names.append(person.full_name)
                known_ids.append(person.id)
            
            if not known_encodings:
                return JsonResponse({'success': False, 'error': 'No registered users', 'name': 'Unknown'})
            
            # Compare faces
            for face_encoding in face_encodings:
                matches = face_recognition.compare_faces(known_encodings, face_encoding, tolerance=0.5)
                face_distances = face_recognition.face_distance(known_encodings, face_encoding)
                
                if len(face_distances) > 0:
                    best_match_index = np.argmin(face_distances)
                    
                    if matches[best_match_index]:
                        name = known_names[best_match_index]
                        person_id = known_ids[best_match_index]
                        
                        # Mark attendance
                        try:
                            record = AttendanceRecord(person_id=person_id)
                            record.save()
                            return JsonResponse({
                                'success': True,
                                'name': name,
                                'message': f'Attendance marked for {name}'
                            })
                        except IntegrityError:
                            return JsonResponse({
                                'success': True,
                                'name': name,
                                'message': f'{name} already marked attendance today'
                            })
            
            return JsonResponse({'success': False, 'error': 'Face not recognized', 'name': 'Unknown'})
        
        else:
            # Use OpenCV face detection (simplified - just detects face, doesn't recognize)
            gray = cv2.cvtColor(small_frame, cv2.COLOR_RGB2GRAY)
            face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
            faces = face_cascade.detectMultiScale(gray, 1.3, 5)
            
            if len(faces) == 0:
                return JsonResponse({'success': False, 'error': 'No face detected', 'name': 'Unknown'})
            
            # For demo purposes without face_recognition, return first registered person
            person = Person.objects.first()
            if person:
                try:
                    record = AttendanceRecord(person=person)
                    record.save()
                    return JsonResponse({
                        'success': True,
                        'name': person.full_name,
                        'message': f'Attendance marked for {person.full_name} (Demo mode - install face_recognition for full functionality)'
                    })
                except IntegrityError:
                    return JsonResponse({
                        'success': True,
                        'name': person.full_name,
                        'message': f'{person.full_name} already marked attendance today'
                    })
            
            return JsonResponse({'success': False, 'error': 'No registered users', 'name': 'Unknown'})
        
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e), 'name': 'Unknown'})