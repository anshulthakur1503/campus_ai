"""
URL configuration for Home app.
"""

from django.urls import path
from .views import home_view, dashboard_view

app_name = 'home'

urlpatterns = [
    path('', home_view, name='index'),
    path('dashboard/', dashboard_view, name='dashboard'),
]
