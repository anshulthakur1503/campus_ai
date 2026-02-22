"""
Food Order app configuration for pre-ordering system.
"""

from django.apps import AppConfig


class FoodOrderConfig(AppConfig):
    """Configuration for Food Order app."""
    
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'food_order'
    verbose_name = 'Smart Food Stall Pre-Order System'
