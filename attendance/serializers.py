"""
Serializers for Smart Attendance System.
"""

from rest_framework import serializers
from .models import AttendanceSession, Attendance, FaceEncoding, AttendanceAlert
from users.serializers import UserProfileSerializer


class AttendanceSessionSerializer(serializers.ModelSerializer):
    """Serializer for Attendance Session."""
    
    faculty_name = serializers.CharField(source='faculty.get_full_name', read_only=True)
    attendance_percentage = serializers.SerializerMethodField()
    total_students = serializers.SerializerMethodField()
    present_students = serializers.SerializerMethodField()

    class Meta:
        model = AttendanceSession
        fields = [
            'id', 'faculty', 'faculty_name', 'course_name', 'course_code',
            'classroom', 'session_date', 'start_time', 'end_time', 'status',
            'attendance_percentage', 'total_students', 'present_students',
            'created_at'
        ]
        read_only_fields = ['id', 'created_at']

    def get_attendance_percentage(self, obj):
        """Get attendance percentage for the session."""
        return round(obj.get_attendance_percentage(), 2)

    def get_total_students(self, obj):
        """Get total students in session."""
        return obj.attendance_records.count()

    def get_present_students(self, obj):
        """Get number of students present."""
        return obj.attendance_records.filter(status='PRESENT').count()


class AttendanceSerializer(serializers.ModelSerializer):
    """Serializer for Individual Attendance Records."""
    
    student_name = serializers.CharField(source='student.get_full_name', read_only=True)
    student_reg_no = serializers.CharField(source='student.registration_number', read_only=True)
    marked_by_name = serializers.CharField(source='marked_by.get_full_name', read_only=True)

    class Meta:
        model = Attendance
        fields = [
            'id', 'session', 'student', 'student_name', 'student_reg_no', 'status',
            'marked_at', 'marked_by', 'marked_by_name', 'face_recognized', 'notes'
        ]
        read_only_fields = ['id', 'marked_at']


class FaceEncodingSerializer(serializers.ModelSerializer):
    """Serializer for Face Encoding."""
    
    student_info = UserProfileSerializer(source='student', read_only=True)

    class Meta:
        model = FaceEncoding
        fields = [
            'id', 'student', 'student_info', 'face_image',
            'is_active', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at', 'encoding_data']


class AttendanceAlertSerializer(serializers.ModelSerializer):
    """Serializer for Attendance Alerts."""
    
    student_name = serializers.CharField(source='student.get_full_name', read_only=True)
    student_email = serializers.CharField(source='student.email', read_only=True)

    class Meta:
        model = AttendanceAlert
        fields = [
            'id', 'student', 'student_name', 'student_email', 'course_name',
            'alert_type', 'attendance_percentage', 'required_percentage', 'status',
            'created_at', 'notified_at', 'resolved_at'
        ]
        read_only_fields = ['id', 'created_at', 'notified_at', 'resolved_at']
