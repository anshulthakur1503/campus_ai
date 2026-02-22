"""
URL configuration for Resources app.
"""

from django.urls import path
from rest_framework.routers import DefaultRouter
from .views import (
    BlockViewSet, ClassroomViewSet, CourseViewSet, TimetableViewSet,
    ResourceUtilizationViewSet, FacultyWorkloadViewSet,
    resource_dashboard, block_view, faculty_workload_view, utilization_analytics
)

app_name = 'resources'

# API Router
router = DefaultRouter()
router.register(r'blocks', BlockViewSet, basename='block')
router.register(r'classrooms', ClassroomViewSet, basename='classroom')
router.register(r'courses', CourseViewSet, basename='course')
router.register(r'timetable', TimetableViewSet, basename='timetable')
router.register(r'utilization', ResourceUtilizationViewSet, basename='utilization')
router.register(r'workload', FacultyWorkloadViewSet, basename='workload')

# API URLs
api_urlpatterns = router.urls

# Web interface URLs
web_urlpatterns = [
    path('dashboard/', resource_dashboard, name='dashboard'),
    path('block/<uuid:block_id>/', block_view, name='block-detail'),
    path('faculty-workload/', faculty_workload_view, name='faculty-workload'),
    path('analytics/', utilization_analytics, name='analytics'),
]

urlpatterns = api_urlpatterns + web_urlpatterns
