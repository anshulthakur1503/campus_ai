"""
API URL configuration - centralizes all API v1 endpoints.
"""

from django.urls import path
from users.views import (
    UserRegistrationView, UserLoginView, UserLogoutView, 
    UserProfileView
)

# Wrap ViewSet methods as APIViews
from rest_framework.views import APIView
from rest_framework.response import Response
from users.views import UserViewSet

# Create wrapper views for API
class RegisterView(APIView):
    def post(self, request):
        viewset = UserViewSet()
        viewset.action = 'register'
        viewset.request = request
        viewset.format_kwarg = None
        return viewset.register(request)

class LoginView(APIView):
    def post(self, request):
        viewset = UserViewSet()
        viewset.action = 'login'
        viewset.request = request
        viewset.format_kwarg = None
        return viewset.login(request)

class ProfileView(APIView):
    def get(self, request):
        viewset = UserViewSet()
        viewset.action = 'profile'
        viewset.request = request
        viewset.format_kwarg = None
        return viewset.profile(request)
    
    def put(self, request):
        viewset = UserViewSet()
        viewset.action = 'update_profile'
        viewset.request = request
        viewset.format_kwarg = None
        return viewset.update_profile(request)

class LogoutView(APIView):
    def post(self, request):
        viewset = UserViewSet()
        viewset.action = 'logout'
        viewset.request = request
        viewset.format_kwarg = None
        return viewset.logout(request)

class ChangePasswordView(APIView):
    def post(self, request):
        viewset = UserViewSet()
        viewset.action = 'change_password'
        viewset.request = request
        viewset.format_kwarg = None
        return viewset.change_password(request)

urlpatterns = [
    # Authentication endpoints
    path('auth/register/', RegisterView.as_view(), name='api-auth-register'),
    path('auth/login/', LoginView.as_view(), name='api-auth-login'),
    path('auth/logout/', LogoutView.as_view(), name='api-auth-logout'),
    path('auth/profile/', ProfileView.as_view(), name='api-auth-profile'),
    path('auth/change-password/', ChangePasswordView.as_view(), name='api-auth-change-password'),
]
