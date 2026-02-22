"""
Remedial app configuration for makeup classes and remedial codes.
"""

from django.apps import AppConfig


class RemedialConfig(AppConfig):
    """Configuration for Remedial app."""
    
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'remedial'
    verbose_name = 'Make-up Class & Remedial Code System'
