"""
Attendance app configuration for smart attendance management.
"""

from django.apps import AppConfig


class AttendanceConfig(AppConfig):
    """Configuration for Attendance app."""
    
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'attendance'
    verbose_name = 'Smart Attendance System'
