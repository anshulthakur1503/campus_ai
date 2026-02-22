"""
Views for home and dashboard.
"""

import logging
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_http_methods

logger = logging.getLogger(__name__)


def home_view(request):
    """
    Home page view showing system overview.
    
    Args:
        request: HTTP request
        
    Returns:
        Rendered home template
    """
    context = {
        'page_title': 'Smart Campus Management System',
        'is_authenticated': request.user.is_authenticated,
    }
    
    if request.user.is_authenticated:
        context['user_role'] = dict(request.user._meta.get_field('role').choices).get(request.user.role, 'User')
    
    return render(request, 'home/index.html', context)


@login_required(login_url='users-web:login')
@require_http_methods(["GET"])
def dashboard_view(request):
    """
    Dashboard view showing role-based information.
    
    Args:
        request: HTTP request
        
    Returns:
        Rendered dashboard template
    """
    from django.utils import timezone
    from django.db.models import Sum, Count, Q
    from datetime import timedelta
    
    context = {
        'page_title': 'Dashboard',
        'user': request.user,
        'user_role': dict(request.user._meta.get_field('role').choices).get(request.user.role),
    }
    
    # Student-specific data
    if request.user.is_student():
        try:
            from attendance.models import Attendance, AttendanceSession
            from food_order.models import Order
            from remedial.models import RemediationSession
            
            # Attendance percentage
            total_classes = AttendanceSession.objects.filter(
                start_time__year=timezone.now().year
            ).count()
            attended_classes = Attendance.objects.filter(
                student=request.user,
                status='PRESENT',
                session__start_time__year=timezone.now().year
            ).count()
            
            attendance_percent = 0
            if total_classes > 0:
                attendance_percent = int((attended_classes / total_classes) * 100)
            
            # Pending orders
            pending_orders = Order.objects.filter(
                student=request.user,
                status__in=['PLACED', 'CONFIRMED', 'PREPARING']
            ).count()
            
            # Classes this week
            today = timezone.now().date()
            week_start = today - timedelta(days=today.weekday())
            week_end = week_start + timedelta(days=6)
            
            classes_this_week = AttendanceSession.objects.filter(
                start_time__date__range=[week_start, week_end]
            ).count()
            
            # Remedial alerts
            remedial_alerts = RemediationSession.objects.filter(
                students=request.user,
                completed=False
            ).count()
            
            context.update({
                'student_attendance_percent': attendance_percent,
                'pending_orders_count': pending_orders,
                'classes_this_week': classes_this_week,
                'remedial_alerts': remedial_alerts,
                'total_classes_attended': attended_classes,
                'total_classes': total_classes,
            })
        except Exception as e:
            logger.error(f"Error loading student dashboard data: {e}")
    
    # Faculty-specific data
    if request.user.is_faculty():
        try:
            from attendance.models import AttendanceSession, Attendance
            
            # Today's sessions
            today = timezone.now().date()
            todays_sessions = AttendanceSession.objects.filter(
                start_time__date=today,
                faculty=request.user
            ).count()
            
            # Get all sessions for this faculty
            all_sessions = AttendanceSession.objects.filter(faculty=request.user)
            
            # Unique students taught
            active_students = Attendance.objects.filter(
                session__faculty=request.user,
                status='PRESENT'
            ).values('student').distinct().count()
            
            # Total attendance rates
            total_attendance_records = Attendance.objects.filter(
                session__faculty=request.user
            ).count()
            present_count = Attendance.objects.filter(
                session__faculty=request.user,
                status='PRESENT'
            ).count()
            
            avg_attendance = 0
            if total_attendance_records > 0:
                avg_attendance = int((present_count / total_attendance_records) * 100)
            
            context.update({
                'todays_sessions': todays_sessions,
                'active_students': active_students,
                'total_sessions': all_sessions.count(),
                'avg_attendance_rate': avg_attendance,
            })
        except Exception as e:
            logger.error(f"Error loading faculty dashboard data: {e}")
    
    # Admin data
    if request.user.is_admin():
        try:
            from users.models import CustomUser
            from attendance.models import Attendance, AttendanceSession
            from food_order.models import Order, MenuItem
            
            total_users = CustomUser.objects.count()
            total_students = CustomUser.objects.filter(role='STUDENT').count()
            total_faculty = CustomUser.objects.filter(role='FACULTY').count()
            total_sessions = AttendanceSession.objects.count()
            total_menu_items = MenuItem.objects.count()
            
            # Today's orders
            today = timezone.now().date()
            todays_orders = Order.objects.filter(
                order_date__date=today
            ).count()
            
            context.update({
                'total_users': total_users,
                'total_students': total_students,
                'total_faculty': total_faculty,
                'total_sessions': total_sessions,
                'menu_items': total_menu_items,
                'todays_orders': todays_orders,
            })
        except Exception as e:
            logger.error(f"Error loading admin dashboard data: {e}")
    
    return render(request, 'home/dashboard.html', context)
