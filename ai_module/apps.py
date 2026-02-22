"""
AI Module app configuration for AI/ML integration.
"""

from django.apps import AppConfig


class AiModuleConfig(AppConfig):
    """Configuration for AI Module app."""
    
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'ai_module'
    verbose_name = 'AI & ML Integration'
