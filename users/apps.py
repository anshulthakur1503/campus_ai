"""
Users app configuration for custom authentication.
"""

from django.apps import AppConfig


class UsersConfig(AppConfig):
    """Configuration for Users app."""
    
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'users'
    verbose_name = 'User Management'
    
    def ready(self):
        """Import signals when app is ready."""
        import users.signals  # noqa
