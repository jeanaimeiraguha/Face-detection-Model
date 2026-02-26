"""
URL configuration for config project.
"""
from django.contrib import admin
from django.urls import path
from django.conf import settings
from django.conf.urls.static import static
from attendance import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.dashboard, name='dashboard'),
    path('register/', views.register_face, name='register_face'),
    path('start-attendance/', views.start_attendance, name='start_attendance'),
    path('attendance-log/', views.attendance_log, name='attendance_log'),
    path('delete-person/<int:person_id>/', views.delete_person, name='delete_person'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)