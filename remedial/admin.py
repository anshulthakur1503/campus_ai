"""
Admin interface for Remedial Code System.
"""

from django.contrib import admin
from django.utils.html import format_html
from .models import RemedialSession, RemedialCode, RemedialAttendance, RemedialsAlert


@admin.register(RemedialSession)
class RemedialSessionAdmin(admin.ModelAdmin):
    """Admin for Remedial Sessions."""
    
    list_display = ['course_code', 'faculty_name', 'session_date', 'status', 'enrolled', 'attended']
    list_filter = ['status', 'session_date']
    search_fields = ['course_code', 'course_name', 'faculty__email']
    readonly_fields = ['id', 'created_at', 'updated_at']
    
    def faculty_name(self, obj):
        """Display faculty name."""
        return obj.faculty.get_full_name()
    faculty_name.short_description = 'Faculty'

    def enrolled(self, obj):
        """Display enrolled count."""
        return obj.get_enrolled_count()
    enrolled.short_description = 'Enrolled'

    def attended(self, obj):
        """Display attendance count."""
        return obj.get_attendance_count()
    attended.short_description = 'Attended'


@admin.register(RemedialCode)
class RemedialCodeAdmin(admin.ModelAdmin):
    """Admin for Remedial Codes."""
    
    list_display = ['code_short', 'session_info', 'redeemed_status', 'redeemed_by_name', 'expires']
    list_filter = ['redeemed', 'created_at']
    search_fields = ['code', 'session__course_code']
    readonly_fields = ['id', 'code', 'created_at']
    
    def code_short(self, obj):
        """Display code."""
        return obj.code
    code_short.short_description = 'Code'

    def session_info(self, obj):
        """Display session info."""
        return f"{obj.session.course_code} - {obj.session.session_date}"
    session_info.short_description = 'Session'

    def redeemed_status(self, obj):
        """Display redemption status."""
        if obj.redeemed:
            return format_html('<span style="color: green;">✓ Redeemed</span>')
        return format_html('<span style="color: orange;">○ Pending</span>')
    redeemed_status.short_description = 'Status'

    def redeemed_by_name(self, obj):
        """Display redeemed by student."""
        return obj.redeemed_by.get_full_name() if obj.redeemed_by else '-'
    redeemed_by_name.short_description = 'Redeemed By'

    def expires(self, obj):
        """Display expiry time."""
        from django.utils import timezone
        if obj.expires_at < timezone.now():
            return format_html('<span style="color: red;">Expired</span>')
        return obj.expires_at.strftime('%H:%M on %Y-%m-%d')
    expires.short_description = 'Expires'


@admin.register(RemedialAttendance)
class RemedialAttendanceAdmin(admin.ModelAdmin):
    """Admin for Remedial Attendance."""
    
    list_display = ['student_name', 'session_info', 'status', 'marked_at']
    list_filter = ['status', 'marked_at', 'session__course_code']
    search_fields = ['student__email', 'student__first_name']
    readonly_fields = ['id', 'marked_at']
    
    def student_name(self, obj):
        """Display student name."""
        return obj.student.get_full_name()
    student_name.short_description = 'Student'

    def session_info(self, obj):
        """Display session info."""
        return f"{obj.session.course_code} - {obj.session.session_date}"
    session_info.short_description = 'Session'


@admin.register(RemedialsAlert)
class RemedialsAlertAdmin(admin.ModelAdmin):
    """Admin for Remedial Alerts."""
    
    list_display = ['student_name', 'session_info', 'reason', 'status_badge', 'created_at']
    list_filter = ['status', 'created_at']
    search_fields = ['student__email', 'session__course_code']
    readonly_fields = ['id', 'created_at', 'notified_at']
    
    def student_name(self, obj):
        """Display student name."""
        return obj.student.get_full_name()
    student_name.short_description = 'Student'

    def session_info(self, obj):
        """Display session info."""
        return str(obj.session)
    session_info.short_description = 'Session'

    def status_badge(self, obj):
        """Display status badge."""
        colors = {
            'PENDING': 'orange',
            'NOTIFIED': 'blue',
            'ACKNOWLEDGED': 'green',
        }
        color = colors.get(obj.status, 'gray')
        return format_html(
            '<span style="background-color: {}; padding: 5px 10px; border-radius: 5px; color: white;">{}</span>',
            color, obj.get_status_display()
        )
    status_badge.short_description = 'Status'

    actions = ['send_notifications']

    def send_notifications(self, request, queryset):
        """Send notifications for selected alerts."""
        count = 0
        for alert in queryset:
            if alert.send_notification():
                count += 1
        
        self.message_user(request, f"Notifications sent to {count} students.")
    send_notifications.short_description = "Send notifications for selected alerts"
