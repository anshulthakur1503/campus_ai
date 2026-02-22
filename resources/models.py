"""
Models for Campus Resource & Parameter Estimation System.
Includes blocks, classrooms, courses, faculty, timetables, and resource tracking.
"""

from django.db import models
from django.utils import timezone
from django.core.validators import MinValueValidator, MaxValueValidator
import uuid

from users.models import CustomUser


class Block(models.Model):
    """Model representing a campus block/building."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    name = models.CharField(max_length=100, unique=True, help_text="Block name (e.g., A1, B2)")
    total_classrooms = models.IntegerField(
        validators=[MinValueValidator(0)],
        help_text="Total number of classrooms in block"
    )
    floors = models.IntegerField(
        validators=[MinValueValidator(1)],
        help_text="Number of floors"
    )
    
    class Meta:
        verbose_name = 'Block'
        verbose_name_plural = 'Blocks'
        ordering = ['name']

    def __str__(self):
        """String representation."""
        return f"Block {self.name}"

    def get_utilization_percentage(self):
        """Calculate block utilization percentage."""
        total_capacity = sum(
            c.capacity for c in self.classrooms.all()
        )
        total_occupancy = sum(
            c.get_current_occupancy() for c in self.classrooms.all()
        )
        
        if total_capacity == 0:
            return 0
        
        return (total_occupancy / total_capacity) * 100


class Classroom(models.Model):
    """Model representing a classroom."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    # Location
    block = models.ForeignKey(
        Block,
        on_delete=models.CASCADE,
        related_name='classrooms',
        help_text="Block containing classroom"
    )
    room_number = models.CharField(max_length=50, help_text="Room number/code")
    floor = models.IntegerField(
        validators=[MinValueValidator(0)],
        help_text="Floor number"
    )
    
    # Capacity and resources
    capacity = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(500)],
        help_text="Seating capacity"
    )
    has_projector = models.BooleanField(default=False)
    has_whiteboard = models.BooleanField(default=True)
    has_ac = models.BooleanField(default=False)
    has_wifi = models.BooleanField(default=False)
    
    # Status
    is_available = models.BooleanField(default=True)
    
    class Meta:
        verbose_name = 'Classroom'
        verbose_name_plural = 'Classrooms'
        unique_together = ['block', 'room_number']
        ordering = ['block', 'floor', 'room_number']

    def __str__(self):
        """String representation."""
        return f"{self.block.name}-{self.room_number}"

    def get_current_occupancy(self):
        """Get current occupancy for today."""
        from django.utils import timezone
        today = timezone.now().date()
        
        sessions = Timetable.objects.filter(
            classroom=self,
            date=today
        )
        
        total_enrolled = sum(s.course.enrolled_students.count() for s in sessions)
        return min(total_enrolled, self.capacity)

    def get_utilization_percentage(self):
        """Calculate classroom utilization percentage."""
        occupancy = self.get_current_occupancy()
        if self.capacity == 0:
            return 0
        return (occupancy / self.capacity) * 100


class Course(models.Model):
    """Model representing a course."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    name = models.CharField(max_length=200, help_text="Course name")
    code = models.CharField(max_length=50, unique=True, help_text="Course code")
    description = models.TextField(blank=True, help_text="Course description")
    
    # Credits and semester
    credits = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(6)],
        help_text="Course credits"
    )
    semester = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(8)],
        help_text="Semester"
    )
    
    # Faculty and students
    faculty = models.ForeignKey(
        CustomUser,
        on_delete=models.SET_NULL,
        null=True,
        related_name='courses_taught',
        limit_choices_to={'role': 'FACULTY'},
        help_text="Faculty teaching this course"
    )
    enrolled_students = models.ManyToManyField(
        CustomUser,
        blank=True,
        related_name='enrolled_courses',
        limit_choices_to={'role': 'STUDENT'},
        help_text="Enrolled students"
    )
    
    class Meta:
        verbose_name = 'Course'
        verbose_name_plural = 'Courses'
        ordering = ['code']

    def __str__(self):
        """String representation."""
        return f"{self.code}: {self.name}"


class Timetable(models.Model):
    """Model representing timetable entries."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    # Relations
    course = models.ForeignKey(
        Course,
        on_delete=models.CASCADE,
        related_name='timetable_entries',
        help_text="Associated course"
    )
    classroom = models.ForeignKey(
        Classroom,
        on_delete=models.SET_NULL,
        null=True,
        related_name='timetable_entries',
        help_text="Assigned classroom"
    )
    faculty = models.ForeignKey(
        CustomUser,
        on_delete=models.SET_NULL,
        null=True,
        related_name='timetable_entries',
        limit_choices_to={'role': 'FACULTY'},
        help_text="Faculty teaching session"
    )
    
    # Schedule
    date = models.DateField(help_text="Date of session")
    start_time = models.TimeField(help_text="Session start time")
    end_time = models.TimeField(help_text="Session end time")
    
    # Status
    is_scheduled = models.BooleanField(default=True, help_text="Is session scheduled?")
    is_cancelled = models.BooleanField(default=False, help_text="Is session cancelled?")
    
    class Meta:
        verbose_name = 'Timetable Entry'
        verbose_name_plural = 'Timetable Entries'
        ordering = ['date', 'start_time']
        indexes = [
            models.Index(fields=['date', 'classroom']),
            models.Index(fields=['faculty', 'date']),
        ]

    def __str__(self):
        """String representation."""
        return f"{self.course.code} - {self.date} ({self.start_time})"


class ResourceUtilization(models.Model):
    """Model tracking resource utilization metrics."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    # Date tracking
    date = models.DateField(
        default=timezone.now,
        help_text="Date of tracking"
    )
    
    # Block metrics
    block = models.ForeignKey(
        Block,
        on_delete=models.CASCADE,
        related_name='utilization_records',
        help_text="Associated block"
    )
    
    # Utilization metrics
    total_capacity = models.IntegerField(
        validators=[MinValueValidator(0)],
        help_text="Total capacity"
    )
    current_occupancy = models.IntegerField(
        validators=[MinValueValidator(0)],
        help_text="Current occupancy"
    )
    utilization_percentage = models.FloatField(
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        help_text="Utilization percentage"
    )
    
    # Peak hour tracking
    peak_hour_start = models.TimeField(
        null=True,
        blank=True,
        help_text="Peak hour start time"
    )
    peak_hour_end = models.TimeField(
        null=True,
        blank=True,
        help_text="Peak hour end time"
    )
    peak_occupancy = models.IntegerField(
        validators=[MinValueValidator(0)],
        default=0,
        help_text="Peak occupancy"
    )
    
    class Meta:
        verbose_name = 'Resource Utilization'
        verbose_name_plural = 'Resource Utilization Records'
        unique_together = ['date', 'block']
        ordering = ['-date']

    def __str__(self):
        """String representation."""
        return f"Utilization: {self.block.name} - {self.date}"


class FacultyWorkload(models.Model):
    """Model tracking faculty workload distribution."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    # Faculty
    faculty = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE,
        related_name='workload_records',
        limit_choices_to={'role': 'FACULTY'},
        help_text="Faculty member"
    )
    
    # Workload metrics
    courses_teaching = models.IntegerField(
        validators=[MinValueValidator(0)],
        help_text="Number of courses teaching"
    )
    total_hours = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        validators=[MinValueValidator(0)],
        help_text="Total teaching hours per week"
    )
    total_students = models.IntegerField(
        validators=[MinValueValidator(0)],
        help_text="Total students taught"
    )
    workload_percentage = models.FloatField(
        validators=[MinValueValidator(0), MaxValueValidator(200)],
        help_text="Workload percentage"
    )
    
    # Date
    date = models.DateField(
        default=timezone.now,
        help_text="Date of calculation"
    )
    
    # Status
    STATUS_CHOICES = [
        ('NORMAL', 'Normal'),
        ('OVERLOADED', 'Overloaded'),
        ('UNDERLOADED', 'Underloaded'),
    ]
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='NORMAL',
        help_text="Workload status"
    )
    
    class Meta:
        verbose_name = 'Faculty Workload'
        verbose_name_plural = 'Faculty Workload Records'
        unique_together = ['faculty', 'date']
        ordering = ['-date']

    def __str__(self):
        """String representation."""
        return f"{self.faculty.get_full_name()} - {self.date}"
