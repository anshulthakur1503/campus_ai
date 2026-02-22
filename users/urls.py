"""
URL configuration for Users app.
Includes both API and web interface endpoints.
"""

from django.urls import path
from .views import (
    UserRegistrationView, UserLoginView, 
    UserLogoutView, UserProfileView
)

app_name = 'users'

# Web interface URLs
urlpatterns = [
    path('register/', UserRegistrationView.as_view(), name='register'),
    path('login/', UserLoginView.as_view(), name='login'),
    path('logout/', UserLogoutView.as_view(), name='logout'),
    path('profile/', UserProfileView.as_view(), name='profile'),
]
