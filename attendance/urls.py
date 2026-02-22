"""
URL configuration for Attendance app.
Includes both API and web interface endpoints.
"""

from django.urls import path
from rest_framework.routers import DefaultRouter
from .views import (
    AttendanceSessionViewSet, AttendanceViewSet, AttendanceAlertViewSet,
    faculty_dashboard, create_attendance_session, mark_attendance,
    student_attendance_view, attendance_analytics
)

app_name = 'attendance'

# API Router
router = DefaultRouter()
router.register(r'sessions', AttendanceSessionViewSet, basename='session')
router.register(r'records', AttendanceViewSet, basename='attendance')
router.register(r'alerts', AttendanceAlertViewSet, basename='alert')

# API URLs
api_urlpatterns = router.urls

# Web interface URLs
web_urlpatterns = [
    path('faculty-dashboard/', faculty_dashboard, name='faculty-dashboard'),
    path('create-session/', create_attendance_session, name='create-session'),
    path('mark-attendance/<uuid:session_id>/', mark_attendance, name='mark-attendance'),
    path('my-attendance/', student_attendance_view, name='student-attendance'),
    path('analytics/', attendance_analytics, name='analytics'),
]

# Combine both urlpatterns
urlpatterns = api_urlpatterns + web_urlpatterns
