"""
Views for user authentication and profile management.
Includes both API (DRF) views and web interface views.
"""

import logging
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_protect
from django.http import JsonResponse
from django.contrib import messages
from django.views import View

from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.authtoken.models import Token

from .models import CustomUser
from .serializers import (
    UserRegistrationSerializer, UserLoginSerializer, 
    UserProfileSerializer, UserUpdateSerializer, ChangePasswordSerializer
)
from .forms import (
    UserRegistrationForm, UserLoginForm, UserProfileForm, ChangePasswordForm
)

logger = logging.getLogger(__name__)


# ==================== DRF API Views ====================

class UserViewSet(viewsets.ViewSet):
    """
    ViewSet for user registration, login, and profile management.
    
    API Endpoints:
    - POST /api/v1/auth/register/ - Register new user
    - POST /api/v1/auth/login/ - Login user and get token
    - GET /api/v1/auth/profile/ - Get user profile
    - PUT /api/v1/auth/profile/ - Update user profile
    - POST /api/v1/auth/logout/ - Logout user
    - POST /api/v1/auth/change-password/ - Change user password
    """

    def get_permissions(self):
        """
        Determine permissions based on action.
        
        Returns:
            list: Permission classes for the action
        """
        if self.action in ['register', 'login']:
            permission_classes = [AllowAny]
        else:
            permission_classes = [IsAuthenticated]
        return [permission() for permission in permission_classes]

    def register(self, request):
        """
        Register a new user.
        
        Request body:
            - email: User email address
            - first_name: First name
            - last_name: Last name
            - password: Password (min 8 chars)
            - password_confirm: Password confirmation
            - role: User role (ADMIN/FACULTY/STUDENT)
            - phone_number: Optional phone number
            
        Returns:
            Response with created user data or errors
        """
        serializer = UserRegistrationSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            logger.info(f"New user registered: {user.email}")
            
            return Response(
                {
                    'message': 'User registered successfully',
                    'user': UserProfileSerializer(user).data
                },
                status=status.HTTP_201_CREATED
            )
        
        logger.warning(f"Registration failed: {serializer.errors}")
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def login(self, request):
        """
        Login user and return authentication token.
        
        Request body:
            - email: User email address
            - password: User password
            
        Returns:
            Response with token and user data
        """
        serializer = UserLoginSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.validated_data['user']
            token, created = Token.objects.get_or_create(user=user)
            logger.info(f"User logged in: {user.email}")
            
            return Response(
                {
                    'message': 'Login successful',
                    'token': token.key,
                    'user': UserProfileSerializer(user).data
                },
                status=status.HTTP_200_OK
            )
        
        return Response(serializer.errors, status=status.HTTP_401_UNAUTHORIZED)

    def profile(self, request):
        """
        Get authenticated user's profile.
        
        Returns:
            Response with user profile data
        """
        serializer = UserProfileSerializer(request.user)
        return Response(serializer.data)

    def update_profile(self, request):
        """
        Update authenticated user's profile.
        
        Request body:
            - first_name: Optional first name
            - last_name: Optional last name
            - phone_number: Optional phone number
            - profile_picture: Optional profile picture
            
        Returns:
            Response with updated user data
        """
        serializer = UserUpdateSerializer(
            request.user,
            data=request.data,
            partial=True
        )
        if serializer.is_valid():
            user = serializer.save()
            logger.info(f"User profile updated: {user.email}")
            return Response(
                {
                    'message': 'Profile updated successfully',
                    'user': UserProfileSerializer(user).data
                },
                status=status.HTTP_200_OK
            )
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def logout(self, request):
        """
        Logout user by deleting their authentication token.
        
        Returns:
            Response with success message
        """
        try:
            request.user.auth_token.delete()
            logger.info(f"User logged out: {request.user.email}")
            return Response(
                {'message': 'Logged out successfully'},
                status=status.HTTP_200_OK
            )
        except Exception as e:
            logger.error(f"Logout error: {str(e)}")
            return Response(
                {'error': 'Logout failed'},
                status=status.HTTP_400_BAD_REQUEST
            )

    def change_password(self, request):
        """
        Change authenticated user's password.
        
        Request body:
            - old_password: Current password
            - new_password: New password (min 8 chars)
            - new_password_confirm: New password confirmation
            
        Returns:
            Response with success message or errors
        """
        serializer = ChangePasswordSerializer(
            data=request.data,
            context={'request': request}
        )
        if serializer.is_valid():
            user = request.user
            user.set_password(serializer.validated_data['new_password'])
            user.save()
            logger.info(f"Password changed: {user.email}")
            return Response(
                {'message': 'Password changed successfully'},
                status=status.HTTP_200_OK
            )
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# ==================== Web Interface Views ====================

class UserRegistrationView(View):
    """
    View for user registration via web interface.
    """

    def dispatch(self, request, *args, **kwargs):
        """Handle GET and POST requests."""
        if request.method == 'GET':
            return self.get(request)
        elif request.method == 'POST':
            return self.post(request)
        return super().dispatch(request, *args, **kwargs)

    def get(self, request):
        """Display registration form."""
        if request.user.is_authenticated:
            return redirect('home:index')
        
        form = UserRegistrationForm()
        return render(request, 'auth/register.html', {'form': form})

    def post(self, request):
        """Handle user registration."""
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            logger.info(f"User registered: {user.email}")
            messages.success(request, 'Registration successful! Please log in.')
            return redirect('users-web:login')
        
        return render(request, 'auth/register.html', {'form': form})


class UserLoginView(View):
    """
    View for user login via web interface.
    """

    def dispatch(self, request, *args, **kwargs):
        """Handle GET and POST requests."""
        if request.method == 'GET':
            return self.get(request)
        elif request.method == 'POST':
            return self.post(request)
        return super().dispatch(request, *args, **kwargs)

    def get(self, request):
        """Display login form."""
        if request.user.is_authenticated:
            return redirect('home:index')
        
        form = UserLoginForm()
        return render(request, 'auth/login.html', {'form': form})

    def post(self, request):
        """Handle user login."""
        form = UserLoginForm(request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            logger.info(f"User logged in: {user.email}")
            messages.success(request, f'Welcome back, {user.first_name}!')
            
            # Redirect based on role
            if user.is_admin():
                return redirect('admin:index')
            elif user.is_faculty():
                return redirect('attendance-web:faculty-dashboard')
            else:
                return redirect('home:index')
        
        return render(request, 'auth/login.html', {'form': form})


class UserLogoutView(LoginRequiredMixin, View):
    """
    View for user logout.
    """
    login_url = 'users-web:login'
    redirect_field_name = 'next'

    def get(self, request):
        """Handle user logout."""
        user_email = request.user.email if hasattr(request.user, 'email') else 'Unknown'
        logger.info(f"User logged out: {user_email}")
        logout(request)
        messages.success(request, 'You have been logged out successfully.')
        return redirect('home:index')



class UserProfileView(LoginRequiredMixin, View):
    """
    View for displaying and updating user profile.
    """
    login_url = 'users-web:login'
    redirect_field_name = 'next'

    def get(self, request):
        """Display user profile."""
        form = UserProfileForm(instance=request.user)
        pwd_form = ChangePasswordForm(user=request.user)
        return render(request, 'auth/profile.html', {
            'form': form,
            'pwd_form': pwd_form
        })

    def post(self, request):
        """Handle profile update."""
        if 'update_profile' in request.POST:
            form = UserProfileForm(request.POST, request.FILES, instance=request.user)
            if form.is_valid():
                form.save()
                logger.info(f"Profile updated: {request.user.email}")
                messages.success(request, 'Profile updated successfully!')
                return redirect('users-web:profile')
        
        elif 'change_password' in request.POST:
            pwd_form = ChangePasswordForm(request.user, request.POST)
            if pwd_form.is_valid():
                request.user.set_password(pwd_form.cleaned_data['new_password'])
                request.user.save()
                logger.info(f"Password changed: {request.user.email}")
                messages.success(request, 'Password changed successfully!')
                return redirect('users-web:login')
        
        return redirect('users-web:profile')
