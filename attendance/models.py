"""
Models for Smart Attendance Management System.
Includes attendance sessions, records, face recognition, and alerts.
"""

from django.db import models
from django.utils import timezone
from django.core.validators import MinValueValidator, MaxValueValidator
import uuid

from users.models import CustomUser


class AttendanceSession(models.Model):
    """
    Model representing an attendance session.
    A session is created for each class/lecture by faculty.
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    # Basic info
    faculty = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE,
        related_name='attendance_sessions',
        limit_choices_to={'role': 'FACULTY'},
        help_text="Faculty member conducting the session"
    )
    course_name = models.CharField(
        max_length=200,
        help_text="Name of the course/subject"
    )
    course_code = models.CharField(
        max_length=20,
        help_text="Course code"
    )
    classroom = models.CharField(
        max_length=50,
        help_text="Classroom number/block"
    )
    
    # Session details
    session_date = models.DateField(
        default=timezone.now,
        help_text="Date of the session"
    )
    start_time = models.TimeField(help_text="Session start time")
    end_time = models.TimeField(help_text="Session end time")
    
    # Status
    STATUS_CHOICES = [
        ('ONGOING', 'Ongoing'),
        ('COMPLETED', 'Completed'),
        ('CANCELLED', 'Cancelled'),
    ]
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='ONGOING',
        help_text="Current status of the session"
    )
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        """Meta options for AttendanceSession."""
        verbose_name = 'Attendance Session'
        verbose_name_plural = 'Attendance Sessions'
        ordering = ['-session_date', '-start_time']
        indexes = [
            models.Index(fields=['faculty', 'session_date']),
            models.Index(fields=['status']),
        ]

    def __str__(self):
        """String representation."""
        return f"{self.course_name} - {self.session_date} ({self.status})"

    def get_attendance_percentage(self):
        """
        Calculate attendance percentage for this session.
        
        Returns:
            float: Percentage of students present
        """
        total = self.attendance_records.count()
        if total == 0:
            return 0
        
        present = self.attendance_records.filter(status='PRESENT').count()
        return (present / total) * 100 if total > 0 else 0


class Attendance(models.Model):
    """
    Model representing individual student attendance records.
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    # Relations
    session = models.ForeignKey(
        AttendanceSession,
        on_delete=models.CASCADE,
        related_name='attendance_records',
        help_text="Associated attendance session"
    )
    student = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE,
        related_name='attendance_records',
        limit_choices_to={'role': 'STUDENT'},
        help_text="Student for whom attendance is recorded"
    )
    
    # Attendance status
    STATUS_CHOICES = [
        ('PRESENT', 'Present'),
        ('ABSENT', 'Absent'),
        ('LATE', 'Late'),
        ('EXCUSED', 'Excused'),
    ]
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='ABSENT',
        help_text="Attendance status"
    )
    
    # Timing details
    marked_at = models.DateTimeField(
        auto_now_add=True,
        help_text="When attendance was marked"
    )
    marked_by = models.ForeignKey(
        CustomUser,
        on_delete=models.SET_NULL,
        null=True,
        related_name='marked_attendances',
        limit_choices_to={'role': 'FACULTY'},
        help_text="Faculty member who marked attendance"
    )
    
    # Metadata
    notes = models.TextField(
        blank=True,
        null=True,
        help_text="Additional notes about attendance"
    )
    
    # Face recognition
    face_recognized = models.BooleanField(
        default=False,
        help_text="Whether attendance was marked via face recognition"
    )
    
    class Meta:
        """Meta options for Attendance."""
        verbose_name = 'Attendance Record'
        verbose_name_plural = 'Attendance Records'
        ordering = ['-marked_at']
        unique_together = ['session', 'student']
        indexes = [
            models.Index(fields=['session', 'student']),
            models.Index(fields=['status']),
        ]

    def __str__(self):
        """String representation."""
        return f"{self.student.get_full_name()} - {self.status}"


class FaceEncoding(models.Model):
    """
    Model to store face encodings for face recognition.
    Uses OpenCV placeholder implementation.
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    student = models.OneToOneField(
        CustomUser,
        on_delete=models.CASCADE,
        related_name='face_encoding',
        limit_choices_to={'role': 'STUDENT'},
        help_text="Student whose face is encoded"
    )
    
    # Face encoding data (stored as JSON string)
    encoding_data = models.BinaryField(
        help_text="Face encoding data (serialized numpy array)"
    )
    
    # Image reference
    face_image = models.ImageField(
        upload_to='face_recognition/',
        help_text="Reference face image"
    )
    
    # Metadata
    is_active = models.BooleanField(
        default=True,
        help_text="Whether this encoding is active for recognition"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        """Meta options for FaceEncoding."""
        verbose_name = 'Face Encoding'
        verbose_name_plural = 'Face Encodings'

    def __str__(self):
        """String representation."""
        return f"Face Encoding: {self.student.get_full_name()}"


class AttendanceAlert(models.Model):
    """
    Model to store alerts for students with low attendance.
    Generates automated notifications.
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    student = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE,
        related_name='attendance_alerts',
        limit_choices_to={'role': 'STUDENT'},
        help_text="Student with low attendance"
    )
    
    course_name = models.CharField(
        max_length=200,
        help_text="Course in which student has low attendance"
    )
    
    # Alert details
    ALERT_TYPE_CHOICES = [
        ('WARNING', 'Warning'),
        ('CRITICAL', 'Critical'),
        ('DEBARRED', 'Debarred from Exams'),
    ]
    alert_type = models.CharField(
        max_length=20,
        choices=ALERT_TYPE_CHOICES,
        default='WARNING',
        help_text="Type of attendance alert"
    )
    
    attendance_percentage = models.FloatField(
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        help_text="Current attendance percentage"
    )
    
    required_percentage = models.FloatField(
        default=75.0,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        help_text="Required minimum attendance percentage"
    )
    
    # Status
    IS_RESOLVED_CHOICES = [
        ('UNRESOLVED', 'Unresolved'),
        ('RESOLVED', 'Resolved'),
        ('APPEALED', 'Appeal Pending'),
    ]
    status = models.CharField(
        max_length=20,
        choices=IS_RESOLVED_CHOICES,
        default='UNRESOLVED',
        help_text="Status of the alert"
    )
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    notified_at = models.DateTimeField(null=True, blank=True)
    resolved_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        """Meta options for AttendanceAlert."""
        verbose_name = 'Attendance Alert'
        verbose_name_plural = 'Attendance Alerts'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['student', 'status']),
        ]

    def __str__(self):
        """String representation."""
        return f"Alert: {self.student.get_full_name()} - {self.course_name}"

    def send_notification(self):
        """
        Send notification to student about low attendance.
        Simulates email/SMS notification.
        
        Returns:
            bool: True if notification was sent successfully
        """
        import logging
        logger = logging.getLogger('campus_system')
        
        try:
            message = f"""
            Attendance Alert Notification
            
            Dear {self.student.get_full_name()},
            
            Your attendance in {self.course_name} is {self.attendance_percentage:.1f}%
            Required minimum attendance: {self.required_percentage:.1f}%
            
            Alert Type: {self.get_alert_type_display()}
            
            Please contact your faculty to improve your attendance.
            
            Regards,
            Campus System
            """
            
            logger.warning(f"Attendance Alert: {self.student.email} - {self.course_name} ({self.attendance_percentage}%)")
            self.notified_at = timezone.now()
            self.save()
            return True
        except Exception as e:
            logger.error(f"Failed to send attendance alert: {str(e)}")
            return False
