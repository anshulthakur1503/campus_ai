"""
Admin interface configuration for Attendance app.
"""

from django.contrib import admin
from django.utils.html import format_html
from .models import AttendanceSession, Attendance, FaceEncoding, AttendanceAlert


@admin.register(AttendanceSession)
class AttendanceSessionAdmin(admin.ModelAdmin):
    """Admin interface for Attendance Sessions."""
    
    list_display = ['course_code', 'faculty_name', 'session_date', 'start_time', 'status']
    list_filter = ['status', 'session_date', 'faculty']
    search_fields = ['course_name', 'course_code', 'faculty__email']
    readonly_fields = ['id', 'created_at', 'updated_at']
    
    fieldsets = (
        ('Session Information', {
            'fields': ('id', 'faculty', 'course_name', 'course_code', 'classroom')
        }),
        ('Timing', {
            'fields': ('session_date', 'start_time', 'end_time')
        }),
        ('Status', {
            'fields': ('status',)
        }),
        ('Metadata', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def faculty_name(self, obj):
        """Display faculty name."""
        return obj.faculty.get_full_name()
    faculty_name.short_description = 'Faculty'


@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    """Admin interface for Attendance Records."""
    
    list_display = ['student_name', 'session_info', 'status', 'marked_at', 'face_recognized']
    list_filter = ['status', 'marked_at', 'face_recognized', 'session__course_code']
    search_fields = ['student__email', 'student__first_name', 'student__last_name']
    readonly_fields = ['id', 'marked_at', 'session', 'student']
    
    fieldsets = (
        ('Attendance Information', {
            'fields': ('id', 'session', 'student', 'status')
        }),
        ('Marking Details', {
            'fields': ('marked_at', 'marked_by', 'face_recognized', 'notes')
        }),
    )

    def student_name(self, obj):
        """Display student name."""
        return obj.student.get_full_name()
    student_name.short_description = 'Student'

    def session_info(self, obj):
        """Display session information."""
        return f"{obj.session.course_code} - {obj.session.session_date}"
    session_info.short_description = 'Session'


@admin.register(FaceEncoding)
class FaceEncodingAdmin(admin.ModelAdmin):
    """Admin interface for Face Encodings."""
    
    list_display = ['student_name', 'is_active', 'created_at', 'face_image_preview']
    list_filter = ['is_active', 'created_at']
    search_fields = ['student__email', 'student__first_name', 'student__last_name']
    readonly_fields = ['id', 'created_at', 'updated_at', 'face_image_preview']
    
    fieldsets = (
        ('Face Encoding Information', {
            'fields': ('id', 'student', 'is_active')
        }),
        ('Face Data', {
            'fields': ('face_image', 'face_image_preview',)
        }),
        ('Metadata', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    def student_name(self, obj):
        """Display student name."""
        return obj.student.get_full_name()
    student_name.short_description = 'Student'

    def face_image_preview(self, obj):
        """Display face image preview."""
        if obj.face_image:
            return format_html('<img src="{}" width="100" height="100" />', obj.face_image.url)
        return "-"
    face_image_preview.short_description = 'Face Image Preview'


@admin.register(AttendanceAlert)
class AttendanceAlertAdmin(admin.ModelAdmin):
    """Admin interface for Attendance Alerts."""
    
    list_display = ['student_name', 'course_name', 'alert_type', 'status', 'alert_badge']
    list_filter = ['alert_type', 'status', 'created_at']
    search_fields = ['student__email', 'student__first_name', 'student__last_name', 'course_name']
    readonly_fields = ['id', 'created_at', 'notified_at', 'resolved_at']
    
    fieldsets = (
        ('Alert Information', {
            'fields': ('id', 'student', 'course_name')
        }),
        ('Attendance Details', {
            'fields': ('attendance_percentage', 'required_percentage', 'alert_type')
        }),
        ('Status', {
            'fields': ('status',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'notified_at', 'resolved_at'),
            'classes': ('collapse',)
        }),
    )

    def student_name(self, obj):
        """Display student name."""
        return obj.student.get_full_name()
    student_name.short_description = 'Student'

    def alert_badge(self, obj):
        """Display alert badge with color coding."""
        colors = {
            'WARNING': '#FFC107',
            'CRITICAL': '#DC3545',
            'DEBARRED': '#FF0000',
        }
        color = colors.get(obj.alert_type, '#6C757D')
        return format_html(
            '<span style="background-color: {}; padding: 5px 10px; border-radius: 5px; color: white;">{}</span>',
            color,
            obj.get_alert_type_display()
        )
    alert_badge.short_description = 'Alert Type'

    actions = ['send_notifications']

    def send_notifications(self, request, queryset):
        """Action to send notifications for selected alerts."""
        count = 0
        for alert in queryset:
            if alert.send_notification():
                count += 1
        
        self.message_user(request, f"Notifications sent to {count} students.")
    send_notifications.short_description = "Send notifications for selected alerts"
