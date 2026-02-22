"""
Serializers for User authentication and management.
"""

from rest_framework import serializers
from django.contrib.auth import authenticate
from .models import CustomUser


class UserRegistrationSerializer(serializers.ModelSerializer):
    """
    Serializer for user registration.
    Handles user account creation with validation.
    """

    password = serializers.CharField(
        write_only=True,
        required=True,
        style={'input_type': 'password'},
        min_length=8,
        help_text="Password must be at least 8 characters"
    )
    password_confirm = serializers.CharField(
        write_only=True,
        required=True,
        style={'input_type': 'password'},
        help_text="Confirm password for verification"
    )

    class Meta:
        model = CustomUser
        fields = [
            'email', 'first_name', 'last_name', 'password', 
            'password_confirm', 'role', 'phone_number'
        ]
        extra_kwargs = {
            'password': {'write_only': True},
        }

    def validate(self, attrs):
        """
        Validate and ensure passwords match.
        
        Args:
            attrs: Serializer attributes
            
        Returns:
            dict: Validated attributes
            
        Raises:
            serializers.ValidationError: If validation fails
        """
        if attrs['password'] != attrs.pop('password_confirm'):
            raise serializers.ValidationError(
                {"password": "Password fields didn't match."}
            )
        
        if CustomUser.objects.filter(email=attrs['email'].lower()).exists():
            raise serializers.ValidationError(
                {"email": "This email is already registered."}
            )
        
        return attrs

    def create(self, validated_data):
        """
        Create new user instance.
        
        Args:
            validated_data: Validated data
            
        Returns:
            CustomUser: Created user instance
        """
        user = CustomUser.objects.create_user(**validated_data)
        return user


class UserLoginSerializer(serializers.Serializer):
    """
    Serializer for user login.
    Authenticates user based on email and password.
    """

    email = serializers.EmailField()
    password = serializers.CharField(write_only=True, style={'input_type': 'password'})
    
    def validate(self, attrs):
        """
        Authenticate user credentials.
        
        Args:
            attrs: Serializer attributes
            
        Returns:
            dict: Validated attributes with user
            
        Raises:
            serializers.ValidationError: If authentication fails
        """
        email = attrs.get('email')
        password = attrs.get('password')

        if email and password:
            try:
                user = CustomUser.objects.get(email=email)
                if user.check_password(password) and user.is_active:
                    attrs['user'] = user
                    return attrs
            except CustomUser.DoesNotExist:
                pass

        raise serializers.ValidationError(
            "Unable to log in with provided credentials."
        )


class UserProfileSerializer(serializers.ModelSerializer):
    """
    Serializer for user profile information.
    Read-only serializer for displaying user details.
    """

    full_name = serializers.CharField(source='get_full_name', read_only=True)
    role_display = serializers.CharField(source='get_role_display', read_only=True)

    class Meta:
        model = CustomUser
        fields = [
            'id', 'email', 'first_name', 'last_name', 'full_name', 'role', 
            'role_display', 'phone_number', 'profile_picture', 'created_at',
            'registration_number', 'semester', 'branch', 'employee_id',
            'department', 'specialization'
        ]
        read_only_fields = [
            'id', 'created_at', 'full_name', 'role_display'
        ]


class UserUpdateSerializer(serializers.ModelSerializer):
    """
    Serializer for updating user profile information.
    Allows users to update their profile data.
    """

    class Meta:
        model = CustomUser
        fields = [
            'first_name', 'last_name', 'phone_number', 'profile_picture'
        ]

    def update(self, instance, validated_data):
        """
        Update user instance with validated data.
        
        Args:
            instance: CustomUser instance
            validated_data: Validated data to update
            
        Returns:
            CustomUser: Updated user instance
        """
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        return instance


class ChangePasswordSerializer(serializers.Serializer):
    """
    Serializer for changing user password.
    """

    old_password = serializers.CharField(write_only=True, style={'input_type': 'password'})
    new_password = serializers.CharField(write_only=True, style={'input_type': 'password'}, min_length=8)
    new_password_confirm = serializers.CharField(write_only=True, style={'input_type': 'password'})

    def validate(self, attrs):
        """Validate old password and new password match."""
        if attrs['new_password'] != attrs.pop('new_password_confirm'):
            raise serializers.ValidationError(
                {"new_password": "New password fields didn't match."}
            )
        return attrs

    def validate_old_password(self, value):
        """Validate that old password is correct."""
        user = self.context['request'].user
        if not user.check_password(value):
            raise serializers.ValidationError(
                "Your old password was entered incorrectly. Please try again."
            )
        return value
