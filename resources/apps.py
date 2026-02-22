"""
Resources app configuration for campus resource management.
"""

from django.apps import AppConfig


class ResourcesConfig(AppConfig):
    """Configuration for Resources app."""
    
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'resources'
    verbose_name = 'Campus Resource & Parameter Estimation'
