"""
Serializers for Remedial Code System.
"""

from rest_framework import serializers
from .models import RemedialSession, RemedialCode, RemedialAttendance, RemedialsAlert


class RemedialSessionSerializer(serializers.ModelSerializer):
    """Serializer for Remedial Sessions."""
    
    faculty_name = serializers.CharField(source='faculty.get_full_name', read_only=True)
    enrolled_count = serializers.SerializerMethodField()
    attendance_count = serializers.SerializerMethodField()

    class Meta:
        model = RemedialSession
        fields = [
            'id', 'faculty', 'faculty_name', 'course_name', 'course_code',
            'description', 'session_date', 'start_time', 'end_time', 'classroom',
            'max_capacity', 'status', 'enrolled_count', 'attendance_count', 'created_at'
        ]

    def get_enrolled_count(self, obj):
        """Get count of enrolled students."""
        return obj.get_enrolled_count()

    def get_attendance_count(self, obj):
        """Get count of attended students."""
        return obj.get_attendance_count()


class RemedialCodeSerializer(serializers.ModelSerializer):
    """Serializer for Remedial Codes."""
    
    redeemed_by_name = serializers.CharField(source='redeemed_by.get_full_name', read_only=True)
    is_valid = serializers.SerializerMethodField()

    class Meta:
        model = RemedialCode
        fields = [
            'id', 'session', 'code', 'redeemed', 'redeemed_by', 'redeemed_by_name',
            'redeemed_at', 'expires_at', 'is_valid', 'created_at'
        ]
        read_only_fields = ['code', 'created_at']

    def get_is_valid(self, obj):
        """Check if code is valid."""
        return obj.is_valid()


class RemedialAttendanceSerializer(serializers.ModelSerializer):
    """Serializer for Remedial Attendance."""
    
    student_name = serializers.CharField(source='student.get_full_name', read_only=True)
    session_info = serializers.CharField(source='session.__str__', read_only=True)

    class Meta:
        model = RemedialAttendance
        fields = [
            'id', 'session', 'session_info', 'student', 'student_name', 'status',
            'remedial_code', 'marked_at', 'notes'
        ]
        read_only_fields = ['id', 'marked_at']


class RemedialsAlertSerializer(serializers.ModelSerializer):
    """Serializer for Remedial Alerts."""
    
    student_name = serializers.CharField(source='student.get_full_name', read_only=True)
    session_info = serializers.CharField(source='session.__str__', read_only=True)

    class Meta:
        model = RemedialsAlert
        fields = [
            'id', 'student', 'student_name', 'session', 'session_info', 'status',
            'reason', 'created_at', 'notified_at'
        ]
