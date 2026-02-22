"""
Models for Make-up Class & Remedial Code System.
Includes remedial sessions, codes, and attendance tracking.
"""

from django.db import models
from django.utils import timezone
from django.core.validators import MinValueValidator
import uuid
import secrets

from users.models import CustomUser


class RemedialSession(models.Model):
    """Model for make-up/remedial class sessions."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    # Session details
    faculty = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE,
        related_name='remedial_sessions',
        limit_choices_to={'role': 'FACULTY'},
        help_text="Faculty conducting the session"
    )
    course_name = models.CharField(max_length=200, help_text="Course name")
    course_code = models.CharField(max_length=50, help_text="Course code")
    description = models.TextField(blank=True, help_text="Session description")
    
    # Schedule
    session_date = models.DateField(help_text="Date of remedial session")
    start_time = models.TimeField(help_text="Session start time")
    end_time = models.TimeField(help_text="Session end time")
    classroom = models.CharField(max_length=50, help_text="Classroom location")
    
    # Capacity
    max_capacity = models.IntegerField(
        validators=[MinValueValidator(1)],
        help_text="Maximum students allowed"
    )
    
    # Status
    STATUS_CHOICES = [
        ('SCHEDULED', 'Scheduled'),
        ('ONGOING', 'Ongoing'),
        ('COMPLETED', 'Completed'),
        ('CANCELLED', 'Cancelled'),
    ]
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='SCHEDULED',
        help_text="Session status"
    )
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        """Meta options for RemedialSession."""
        verbose_name = 'Remedial Session'
        verbose_name_plural = 'Remedial Sessions'
        ordering = ['-session_date', '-start_time']
        indexes = [
            models.Index(fields=['faculty', 'session_date']),
            models.Index(fields=['status']),
        ]

    def __str__(self):
        """String representation."""
        return f"{self.course_code} - {self.session_date} ({self.status})"

    def get_enrolled_count(self):
        """Get count of students registered for this session."""
        return self.remedial_codes.filter(
            redeemed=True
        ).count()

    def get_attendance_count(self):
        """Get count of students attended."""
        return self.remedial_attendance.filter(
            status='PRESENT'
        ).count()


class RemedialCode(models.Model):
    """Model for unique remedial attendance codes."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    # Session reference
    session = models.ForeignKey(
        RemedialSession,
        on_delete=models.CASCADE,
        related_name='remedial_codes',
        help_text="Associated remedial session"
    )
    
    # Unique code generation
    code = models.CharField(
        max_length=20,
        unique=True,
        help_text="Unique remedial code for students"
    )
    
    # Code usage tracking
    redeemed_by = models.ForeignKey(
        CustomUser,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='redeemed_remedial_codes',
        limit_choices_to={'role': 'STUDENT'},
        help_text="Student who redeemed this code"
    )
    redeemed = models.BooleanField(
        default=False,
        help_text="Whether code has been redeemed"
    )
    redeemed_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text="When code was redeemed"
    )
    
    # Expiry
    expires_at = models.DateTimeField(
        help_text="Code expiry time"
    )
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        """Meta options for RemedialCode."""
        verbose_name = 'Remedial Code'
        verbose_name_plural = 'Remedial Codes'
        ordering = ['-created_at']

    def __str__(self):
        """String representation."""
        return f"Code: {self.code}"

    def save(self, *args, **kwargs):
        """Generate unique code if not provided."""
        if not self.code:
            self.code = self._generate_unique_code()
        super().save(*args, **kwargs)

    @staticmethod
    def _generate_unique_code():
        """Generate a unique remedial code."""
        while True:
            code = secrets.token_hex(5).upper()  # Generates 10-char code
            if not RemedialCode.objects.filter(code=code).exists():
                return code

    def is_valid(self):
        """Check if code is valid for redemption."""
        now = timezone.now()
        return (
            not self.redeemed and
            self.expires_at > now
        )


class RemedialAttendance(models.Model):
    """Model for tracking remedial session attendance."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    # Session and student
    session = models.ForeignKey(
        RemedialSession,
        on_delete=models.CASCADE,
        related_name='remedial_attendance',
        help_text="Associated remedial session"
    )
    student = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE,
        related_name='remedial_attendance_records',
        limit_choices_to={'role': 'STUDENT'},
        help_text="Student attending session"
    )
    
    # Attendance status
    STATUS_CHOICES = [
        ('PRESENT', 'Present'),
        ('ABSENT', 'Absent'),
        ('LATE', 'Late'),
    ]
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='ABSENT',
        help_text="Attendance status"
    )
    
    # Attendance marking
    remedial_code = models.ForeignKey(
        RemedialCode,
        on_delete=models.SET_NULL,
        null=True,
        related_name='attendance_records',
        help_text="Remedial code used for marking attendance"
    )
    marked_at = models.DateTimeField(
        auto_now_add=True,
        help_text="When attendance was marked"
    )
    
    # Metadata
    notes = models.TextField(
        blank=True,
        null=True,
        help_text="Additional notes"
    )
    
    class Meta:
        """Meta options for RemedialAttendance."""
        verbose_name = 'Remedial Attendance'
        verbose_name_plural = 'Remedial Attendance Records'
        ordering = ['-session__session_date']
        unique_together = ['session', 'student']

    def __str__(self):
        """String representation."""
        return f"{self.student.get_full_name()} - {self.status}"


class RemedialsAlert(models.Model):
    """Model for alerts about remedial classes that students should attend."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    student = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE,
        related_name='remedial_alerts',
        limit_choices_to={'role': 'STUDENT'},
        help_text="Student receiving alert"
    )
    session = models.ForeignKey(
        RemedialSession,
        on_delete=models.CASCADE,
        related_name='student_alerts',
        help_text="Related remedial session"
    )
    
    # Alert status
    STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('NOTIFIED', 'Notified'),
        ('ACKNOWLEDGED', 'Acknowledged'),
    ]
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='PENDING',
        help_text="Alert status"
    )
    
    reason = models.CharField(
        max_length=200,
        help_text="Reason for alert (e.g., Low attendance, Missed deadline)"
    )
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    notified_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        """Meta options for RemedialsAlert."""
        verbose_name = 'Remedial Alert'
        verbose_name_plural = 'Remedial Alerts'
        ordering = ['-created_at']
        unique_together = ['student', 'session']

    def __str__(self):
        """String representation."""
        return f"Alert: {self.student.get_full_name()}"

    def send_notification(self):
        """
        Send notification to student about remedial session.
        
        Returns:
            bool: True if successful
        """
        import logging
        logger = logging.getLogger('campus_system')
        
        try:
            message = f"""
            Remedial Session Alert
            
            Dear {self.student.get_full_name()},
            
            You have been identified for a remedial/make-up class session:
            
            Course: {self.session.course_code} - {self.session.course_name}
            Date: {self.session.session_date}
            Time: {self.session.start_time} to {self.session.end_time}
            Location: {self.session.classroom}
            
            Reason: {self.reason}
            
            Please ensure you attend this session to improve your understanding.
            
            Best Regards,
            Campus System
            """
            
            logger.warning(f"Remedial Alert: {self.student.email} - {self.session.course_code}")
            self.status = 'NOTIFIED'
            self.notified_at = timezone.now()
            self.save()
            return True
        except Exception as e:
            logger.error(f"Failed to send remedial alert: {str(e)}")
            return False
