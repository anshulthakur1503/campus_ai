"""
URL configuration for Remedial app.
"""

from django.urls import path
from rest_framework.routers import DefaultRouter
from .views import (
    RemedialSessionViewSet, RemedialAttendanceViewSet,
    create_remedial_session, session_detail, redeem_code, my_remedial_attendance
)

app_name = 'remedial'

# API Router
router = DefaultRouter()
router.register(r'sessions', RemedialSessionViewSet, basename='session')
router.register(r'attendance', RemedialAttendanceViewSet, basename='attendance')

# API URLs
api_urlpatterns = router.urls

# Web interface URLs
web_urlpatterns = [
    path('create-session/', create_remedial_session, name='create-session'),
    path('session/<uuid:session_id>/', session_detail, name='session-detail'),
    path('redeem-code/', redeem_code, name='redeem-code'),
    path('my-attendance/', my_remedial_attendance, name='my-attendance'),
]

urlpatterns = api_urlpatterns + web_urlpatterns
