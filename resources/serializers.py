"""
Serializers for Campus Resources module.
"""

from rest_framework import serializers
from .models import Block, Classroom, Course, Timetable, ResourceUtilization, FacultyWorkload


class BlockSerializer(serializers.ModelSerializer):
    """Serializer for Blocks."""
    
    utilization_percentage = serializers.SerializerMethodField()

    class Meta:
        model = Block
        fields = ['id', 'name', 'total_classrooms', 'floors', 'utilization_percentage']

    def get_utilization_percentage(self, obj):
        """Get block utilization."""
        return round(obj.get_utilization_percentage(), 2)


class ClassroomSerializer(serializers.ModelSerializer):
    """Serializer for Classrooms."""
    
    block_name = serializers.CharField(source='block.name', read_only=True)
    utilization_percentage = serializers.SerializerMethodField()

    class Meta:
        model = Classroom
        fields = [
            'id', 'block', 'block_name', 'room_number', 'floor', 'capacity',
            'has_projector', 'has_whiteboard', 'has_ac', 'has_wifi',
            'is_available', 'utilization_percentage'
        ]

    def get_utilization_percentage(self, obj):
        """Get classroom utilization."""
        return round(obj.get_utilization_percentage(), 2)


class CourseSerializer(serializers.ModelSerializer):
    """Serializer for Courses."""
    
    faculty_name = serializers.CharField(source='faculty.get_full_name', read_only=True)
    enrolled_count = serializers.SerializerMethodField()

    class Meta:
        model = Course
        fields = [
            'id', 'name', 'code', 'description', 'credits', 'semester',
            'faculty', 'faculty_name', 'enrolled_count'
        ]

    def get_enrolled_count(self, obj):
        """Get number of enrolled students."""
        return obj.enrolled_students.count()


class TimetableSerializer(serializers.ModelSerializer):
    """Serializer for Timetable entries."""
    
    course_code = serializers.CharField(source='course.code', read_only=True)
    classroom_info = serializers.CharField(source='classroom.__str__', read_only=True)

    class Meta:
        model = Timetable
        fields = [
            'id', 'course', 'course_code', 'classroom', 'classroom_info',
            'faculty', 'date', 'start_time', 'end_time', 'is_scheduled', 'is_cancelled'
        ]


class ResourceUtilizationSerializer(serializers.ModelSerializer):
    """Serializer for Resource Utilization."""

    class Meta:
        model = ResourceUtilization
        fields = [
            'id', 'date', 'block', 'total_capacity', 'current_occupancy',
            'utilization_percentage', 'peak_hour_start', 'peak_hour_end', 'peak_occupancy'
        ]


class FacultyWorkloadSerializer(serializers.ModelSerializer):
    """Serializer for Faculty Workload."""
    
    faculty_name = serializers.CharField(source='faculty.get_full_name', read_only=True)

    class Meta:
        model = FacultyWorkload
        fields = [
            'id', 'faculty', 'faculty_name', 'courses_teaching', 'total_hours',
            'total_students', 'workload_percentage', 'status', 'date'
        ]
