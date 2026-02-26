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
    path('register/', views.register, name='register'),
    path('attendance/', views.attendance, name='attendance'),
    path('log/', views.log, name='log'),
    path('api/capture-face/', views.capture_face, name='capture_face'),
    path('api/recognize-face/', views.recognize_face, name='recognize_face'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)