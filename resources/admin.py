"""
Admin interface for Campus Resources module.
"""

from django.contrib import admin
from django.utils.html import format_html
from .models import Block, Classroom, Course, Timetable, ResourceUtilization, FacultyWorkload


@admin.register(Block)
class BlockAdmin(admin.ModelAdmin):
    """Admin for Blocks."""
    
    list_display = ['name', 'total_classrooms', 'floors', 'utilization']
    readonly_fields = ['id', 'utilization']
    
    def utilization(self, obj):
        """Display utilization percentage."""
        util = obj.get_utilization_percentage()
        color = 'green' if util < 70 else 'orange' if util < 90 else 'red'
        return format_html(
            '<span style="color: {};">{:.1f}%</span>',
            color, util
        )
    utilization.short_description = 'Utilization %'


@admin.register(Classroom)
class ClassroomAdmin(admin.ModelAdmin):
    """Admin for Classrooms."""
    
    list_display = ['room_info', 'capacity', 'facilities', 'available_status']
    list_filter = ['block', 'floor', 'is_available', 'has_projector', 'has_ac']
    search_fields = ['room_number', 'block__name']
    readonly_fields = ['id']
    
    def room_info(self, obj):
        """Display room information."""
        return f"{obj.block.name}-{obj.room_number}"
    room_info.short_description = 'Room'

    def facilities(self, obj):
        """Display facility icons."""
        icons = []
        if obj.has_projector: icons.append('📽️')
        if obj.has_whiteboard: icons.append('✍️')
        if obj.has_ac: icons.append('❄️')
        if obj.has_wifi: icons.append('📡')
        return ' '.join(icons) if icons else 'Basic'
    facilities.short_description = 'Facilities'

    def available_status(self, obj):
        """Display availability status."""
        if obj.is_available:
            return format_html('<span style="color: green;">✓ Available</span>')
        return format_html('<span style="color: red;">✗ Unavailable</span>')
    available_status.short_description = 'Status'


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    """Admin for Courses."""
    
    list_display = ['code', 'name', 'faculty_name', 'semester', 'credits', 'enrolled']
    list_filter = ['semester', 'credits']
    search_fields = ['code', 'name', 'faculty__email']
    readonly_fields = ['id']
    filter_horizontal = ['enrolled_students']
    
    def faculty_name(self, obj):
        """Display faculty name."""
        return obj.faculty.get_full_name() if obj.faculty else 'Unassigned'
    faculty_name.short_description = 'Faculty'

    def enrolled(self, obj):
        """Display enrolled count."""
        return obj.enrolled_students.count()
    enrolled.short_description = 'Enrolled Students'


@admin.register(Timetable)
class TimetableAdmin(admin.ModelAdmin):
    """Admin for Timetable entries."""
    
    list_display = ['course_code', 'date', 'time_slot', 'classroom_info', 'status']
    list_filter = ['date', 'is_cancelled', 'classroom__block']
    search_fields = ['course__code', 'classroom__room_number']
    readonly_fields = ['id']
    
    def course_code(self, obj):
        """Display course code."""
        return obj.course.code
    course_code.short_description = 'Course'

    def time_slot(self, obj):
        """Display time slot."""
        return f"{obj.start_time.strftime('%H:%M')} - {obj.end_time.strftime('%H:%M')}"
    time_slot.short_description = 'Time'

    def classroom_info(self, obj):
        """Display classroom info."""
        return str(obj.classroom) if obj.classroom else 'TBD'
    classroom_info.short_description = 'Classroom'

    def status(self, obj):
        """Display status."""
        if obj.is_cancelled:
            return format_html('<span style="color: red;">✗ Cancelled</span>')
        return format_html('<span style="color: green;">✓ Scheduled</span>')
    status.short_description = 'Status'


@admin.register(ResourceUtilization)
class ResourceUtilizationAdmin(admin.ModelAdmin):
    """Admin for Resource Utilization."""
    
    list_display = ['date', 'block', 'utilization_bar', 'peak_occupancy']
    list_filter = ['date', 'block']
    readonly_fields = ['id', 'utilization_bar']
    
    def utilization_bar(self, obj):
        """Display utilization bar."""
        util = obj.utilization_percentage
        color = 'green' if util < 70 else 'orange' if util < 90 else 'red'
        return format_html(
            '<div style="background-color: {}; width: {}px; text-align: center; color: white;">{:.0f}%</div>',
            color, util * 2, util
        )
    utilization_bar.short_description = 'Utilization'


@admin.register(FacultyWorkload)
class FacultyWorkloadAdmin(admin.ModelAdmin):
    """Admin for Faculty Workload."""
    
    list_display = ['faculty_name', 'courses_teaching', 'total_hours', 'workload_status', 'date']
    list_filter = ['status', 'date']
    search_fields = ['faculty__email', 'faculty__first_name']
    readonly_fields = ['id', 'workload_status']
    
    def faculty_name(self, obj):
        """Display faculty name."""
        return obj.faculty.get_full_name()
    faculty_name.short_description = 'Faculty'

    def workload_status(self, obj):
        """Display workload status with color."""
        colors = {
            'NORMAL': 'green',
            'OVERLOADED': 'red',
            'UNDERLOADED': 'blue',
        }
        color = colors.get(obj.status, 'gray')
        return format_html(
            '<span style="color: {}; font-weight: bold;">{} ({}%)</span>',
            color, obj.get_status_display(), obj.workload_percentage
        )
    workload_status.short_description = 'Status'
