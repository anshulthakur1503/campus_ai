"""
Custom User model for Smart Campus Management System.
Supports role-based authentication (Admin, Faculty, Student).
"""

from django.db import models
from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin, BaseUserManager
from django.core.validators import EmailValidator
from django.utils import timezone
import uuid


class CustomUserManager(BaseUserManager):
    """Custom user manager for handling user creation."""

    def create_user(self, email, password=None, **extra_fields):
        """
        Create and save a regular user.
        
        Args:
            email: User's email address
            password: User's password
            **extra_fields: Additional user fields
            
        Returns:
            CustomUser instance
        """
        if not email:
            raise ValueError("Email is required")

        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        """
        Create and save a superuser.
        
        Args:
            email: User's email address
            password: User's password
            **extra_fields: Additional user fields
            
        Returns:
            CustomUser instance
        """
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("role", "ADMIN")

        if extra_fields.get("is_staff") is not True:
            raise ValueError("Superuser must have is_staff=True.")
        if extra_fields.get("is_superuser") is not True:
            raise ValueError("Superuser must have is_superuser=True.")

        return self.create_user(email, password, **extra_fields)


class CustomUser(AbstractBaseUser, PermissionsMixin):
    """
    Custom user model extending Django's AbstractBaseUser.
    Supports multiple roles: Admin, Faculty, Student
    """

    # Role choices
    ROLE_CHOICES = [
        ('ADMIN', 'Administrator'),
        ('FACULTY', 'Faculty'),
        ('STUDENT', 'Student'),
    ]

    # Primary fields
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    email = models.EmailField(
        unique=True,
        validators=[EmailValidator()],
        help_text="User's unique email address"
    )
    first_name = models.CharField(max_length=150)
    last_name = models.CharField(max_length=150)
    
    # Role and status
    role = models.CharField(
        max_length=10,
        choices=ROLE_CHOICES,
        default='STUDENT',
        help_text="User's role in the system"
    )
    is_active = models.BooleanField(
        default=True,
        help_text="Designates whether this user account should be considered active"
    )
    is_staff = models.BooleanField(
        default=False,
        help_text="Designates whether the user can log into this admin site"
    )
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    last_login = models.DateTimeField(null=True, blank=True)
    
    # Additional fields for students
    registration_number = models.CharField(
        max_length=20,
        unique=True,
        null=True,
        blank=True,
        help_text="Student registration/admission number"
    )
    semester = models.IntegerField(
        null=True,
        blank=True,
        choices=[(i, f"Semester {i}") for i in range(1, 9)],
        help_text="Current semester (for students)"
    )
    branch = models.CharField(
        max_length=100,
        null=True,
        blank=True,
        help_text="Branch/Department (for students)"
    )
    
    # Additional fields for faculty
    employee_id = models.CharField(
        max_length=20,
        unique=True,
        null=True,
        blank=True,
        help_text="Faculty employee ID"
    )
    department = models.CharField(
        max_length=100,
        null=True,
        blank=True,
        help_text="Department (for faculty)"
    )
    specialization = models.CharField(
        max_length=200,
        null=True,
        blank=True,
        help_text="Specialization area (for faculty)"
    )
    
    # Profile
    phone_number = models.CharField(max_length=15, null=True, blank=True)
    profile_picture = models.ImageField(
        upload_to='profile_pictures/',
        null=True,
        blank=True,
        help_text="User profile picture"
    )
    
    # Custom manager
    objects = CustomUserManager()
    
    # Authentication field
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['first_name', 'last_name']

    class Meta:
        """Meta options for CustomUser."""
        verbose_name = 'User'
        verbose_name_plural = 'Users'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['email']),
            models.Index(fields=['role']),
            models.Index(fields=['registration_number']),
            models.Index(fields=['employee_id']),
        ]

    def __str__(self):
        """String representation of user."""
        return f"{self.get_full_name()} ({self.get_role_display()})"

    def get_full_name(self):
        """
        Return the user's full name.
        
        Returns:
            str: User's full name
        """
        return f"{self.first_name} {self.last_name}".strip()

    def is_admin(self):
        """Check if user is administrator."""
        return self.role == 'ADMIN'

    def is_faculty(self):
        """Check if user is faculty."""
        return self.role == 'FACULTY'

    def is_student(self):
        """Check if user is student."""
        return self.role == 'STUDENT'

    def save(self, *args, **kwargs):
        """Override save to update last_login."""
        super().save(*args, **kwargs)
