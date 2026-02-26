import cv2
import face_recognition
import numpy as np
from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse, HttpResponse
from django.contrib import messages
from django.utils import timezone
from .models import Person, AttendanceRecord
from datetime import date
import base64


def get_cached_encodings():
    """Cache face encodings in memory for better performance."""
    persons = Person.objects.all()
    encodings = []
    names = []
    ids = []
    
    for person in persons:
        encoding = np.frombuffer(person.face_encoding, dtype=np.float64)
        encodings.append(encoding)
        names.append(person.full_name)
        ids.append(person.id)
    
    return encodings, names, ids


def dashboard(request):
    """Main dashboard view."""
    total_persons = Person.objects.count()
    today_attendance = AttendanceRecord.objects.filter(date=date.today()).count()
    recent_attendance = AttendanceRecord.objects.select_related('person').order_by('-timestamp')[:10]
    
    context = {
        'total_persons': total_persons,
        'today_attendance': today_attendance,
        'recent_attendance': recent_attendance,
    }
    return render(request, 'attendance/dashboard.html', context)


def register_face(request):
    """View for face registration."""
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        image_data = request.POST.get('image_data')
        
        if not name:
            return JsonResponse({'success': False, 'error': 'Name is required'})
        
        if not image_data:
            return JsonResponse({'success': False, 'error': 'No image captured'})
        
        try:
            # Decode base64 image
            if ',' in image_data:
                image_data = image_data.split(',')[1]
            
            image_bytes = base64.b64decode(image_data)
            nparr = np.frombuffer(image_bytes, np.uint8)
            frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
            
            if frame is None:
                return JsonResponse({'success': False, 'error': 'Failed to decode image'})
            
            # Resize frame for faster processing (25% size)
            small_frame = cv2.resize(frame, (0, 0), fx=0.25, fy=0.25)
            
            # Convert BGR to RGB
            rgb_small_frame = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)
            
            # Detect face locations
            face_locations = face_recognition.face_locations(rgb_small_frame)
            
            if len(face_locations) == 0:
                return JsonResponse({'success': False, 'error': 'No face detected. Please position your face in the camera.'})
            
            if len(face_locations) > 1:
                return JsonResponse({'success': False, 'error': 'Multiple faces detected. Please ensure only one face is visible.'})
            
            # Get face encoding
            face_encodings = face_recognition.face_encodings(rgb_small_frame, face_locations)
            
            if len(face_encodings) == 0:
                return JsonResponse({'success': False, 'error': 'Could not encode face. Please try again.'})
            
            # Get the encoding and convert to bytes for storage
            face_encoding = face_encodings[0]
            encoding_bytes = face_encoding.tobytes()
            
            # Check if this face is already registered
            all_encodings, all_names, all_ids = get_cached_encodings()
            
            if all_encodings:
                matches = face_recognition.compare_faces(all_encodings, face_encoding, tolerance=0.5)
                if True in matches:
                    match_index = matches.index(True)
                    matched_name = all_names[match_index]
                    return JsonResponse({
                        'success': False, 
                        'error': f'This face is already registered as {matched_name}'
                    })
            
            # Save to database
            person = Person.objects.create(
                full_name=name,
                face_encoding=encoding_bytes
            )
            
            return JsonResponse({
                'success': True,
                'message': f'Successfully registered {name}!'
            })
            
        except Exception as e:
            return JsonResponse({'success': False, 'error': f'Error: {str(e)}'})
    
    return render(request, 'attendance/register.html')


def start_attendance(request):
    """View for starting attendance recognition."""
    if request.method == 'POST':
        image_data = request.POST.get('image_data')
        
        if not image_data:
            return JsonResponse({'success': False, 'error': 'No image captured'})
        
        try:
            # Decode base64 image
            if ',' in image_data:
                image_data = image_data.split(',')[1]
            
            image_bytes = base64.b64decode(image_data)
            nparr = np.frombuffer(image_bytes, np.uint8)
            frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
            
            if frame is None:
                return JsonResponse({'success': False, 'error': 'Failed to decode image'})
            
            # Resize frame for faster processing (25% size)
            small_frame = cv2.resize(frame, (0, 0), fx=0.25, fy=0.25)
            
            # Convert BGR to RGB
            rgb_small_frame = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)
            
            # Detect face locations
            face_locations = face_recognition.face_locations(rgb_small_frame)
            
            if len(face_locations) == 0:
                return JsonResponse({'success': False, 'error': 'No face detected', 'unknown': True})
            
            # Get face encodings
            face_encodings = face_recognition.face_encodings(rgb_small_frame, face_locations)
            
            if len(face_encodings) == 0:
                return JsonResponse({'success': False, 'error': 'Could not encode face', 'unknown': True})
            
            # Get all stored encodings
            all_encodings, all_names, all_ids = get_cached_encodings()
            
            if not all_encodings:
                return JsonResponse({'success': False, 'error': 'No registered users found', 'unknown': True})
            
            results = []
            today = date.today()
            
            for face_encoding in face_encodings:
                matches = face_recognition.compare_faces(all_encodings, face_encoding, tolerance=0.5)
                face_distances = face_recognition.face_distance(all_encodings, face_encoding)
                
                if len(face_distances) > 0:
                    best_match_index = np.argmin(face_distances)
                    
                    if matches[best_match_index]:
                        person_id = all_ids[best_match_index]
                        name = all_names[best_match_index]
                        
                        # Check if already marked attendance today
                        already_marked = AttendanceRecord.objects.filter(
                            person_id=person_id,
                            date=today
                        ).exists()
                        
                        if not already_marked:
                            # Create attendance record
                            AttendanceRecord.objects.create(person_id=person_id)
                            results.append({
                                'name': name,
                                'status': 'marked',
                                'message': f'Attendance marked for {name}'
                            })
                        else:
                            results.append({
                                'name': name,
                                'status': 'already_marked',
                                'message': f'{name} already marked today'
                            })
                    else:
                        results.append({
                            'name': 'Unknown',
                            'status': 'unknown',
                            'message': 'Unknown person detected'
                        })
                else:
                    results.append({
                        'name': 'Unknown',
                        'status': 'unknown',
                        'message': 'Unknown person detected'
                    })
            
            return JsonResponse({
                'success': True,
                'results': results
            })
            
        except Exception as e:
            return JsonResponse({'success': False, 'error': f'Error: {str(e)}'})
    
    # Get today's attendance for display
    today_records = AttendanceRecord.objects.filter(
        date=date.today()
    ).select_related('person').order_by('-timestamp')
    
    context = {
        'today_records': today_records,
    }
    return render(request, 'attendance/attendance.html', context)


def attendance_log(request):
    """View for attendance log."""
    records = AttendanceRecord.objects.select_related('person').order_by('-timestamp')[:100]
    
    context = {
        'records': records,
    }
    return render(request, 'attendance/log.html', context)


def delete_person(request, person_id):
    """Delete a registered person."""
    person = get_object_or_404(Person, id=person_id)
    name = person.full_name
    person.delete()
    messages.success(request, f'Successfully deleted {name}')
    return redirect('dashboard')