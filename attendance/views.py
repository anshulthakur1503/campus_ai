"""
Views for Smart Attendance System.
Includes API views (DRF) and Web interface views.
"""

import logging
import csv
from io import StringIO

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.decorators.http import require_http_methods
from django.utils import timezone
from django.db.models import Q, Count, F
from django.http import JsonResponse, HttpResponse

from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated

from .models import AttendanceSession, Attendance, FaceEncoding, AttendanceAlert
from .serializers import AttendanceSessionSerializer, AttendanceSerializer, FaceEncodingSerializer, AttendanceAlertSerializer
from .forms import AttendanceSessionForm, AttendanceMarkForm, BulkAttendanceForm, AttendanceFilterForm
from users.models import CustomUser

logger = logging.getLogger('campus_system')


# ==================== DRF API Views ====================

class AttendanceSessionViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing attendance sessions.
    Allows faculty to create sessions and track attendance.
    """
    
    serializer_class = AttendanceSessionSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        """Get sessions based on user role."""
        user = self.request.user
        if user.is_faculty():
            return AttendanceSession.objects.filter(faculty=user)
        return AttendanceSession.objects.none()
    
    def perform_create(self, serializer):
        """Create a new attendance session."""
        serializer.save(faculty=self.request.user)

    @action(detail=True, methods=['post'])
    def mark_attendance(self, request, pk=None):
        """Mark attendance for students in a session."""
        session = self.get_object()
        
        if session.faculty != request.user:
            return Response(
                {'error': 'Only session creator can mark attendance'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        student_id = request.data.get('student_id')
        attendance_status = request.data.get('status', 'PRESENT')
        
        try:
            student = CustomUser.objects.get(id=student_id, role='STUDENT')
            attendance, created = Attendance.objects.update_or_create(
                session=session,
                student=student,
                defaults={
                    'status': attendance_status,
                    'marked_by': request.user
                }
            )
            
            logger.info(f"Attendance marked: {student.email} - {attendance_status}")
            return Response(
                AttendanceSerializer(attendance).data,
                status=status.HTTP_201_CREATED if created else status.HTTP_200_OK
            )
        except CustomUser.DoesNotExist:
            return Response(
                {'error': 'Student not found'},
                status=status.HTTP_404_NOT_FOUND
            )


class AttendanceViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet for viewing attendance records.
    Students can view their own records, faculty can view their sessions' records.
    """
    
    serializer_class = AttendanceSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        """Get attendance records based on user role."""
        user = self.request.user
        if user.is_student():
            return Attendance.objects.filter(student=user)
        elif user.is_faculty():
            return Attendance.objects.filter(session__faculty=user)
        return Attendance.objects.none()

    @action(detail=False, methods=['get'])
    def my_attendance(self, request):
        """Get current user's attendance records with statistics."""
        user = request.user
        if not user.is_student():
            return Response(
                {'error': 'Only students can view attendance'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        records = Attendance.objects.filter(student=user)
        total = records.count()
        present = records.filter(status='PRESENT').count()
        absence_percentage = ((total - present) / total * 100) if total > 0 else 0
        
        return Response({
            'total_sessions': total,
            'present': present,
            'absent': records.filter(status='ABSENT').count(),
            'late': records.filter(status='LATE').count(),
            'excused': records.filter(status='EXCUSED').count(),
            'attendance_percentage': round((present / total * 100), 2) if total > 0 else 0,
            'records': AttendanceSerializer(records[:10], many=True).data
        })


class AttendanceAlertViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet for viewing attendance alerts.
    """
    
    serializer_class = AttendanceAlertSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        """Get alerts based on user role."""
        user = self.request.user
        if user.is_student():
            return AttendanceAlert.objects.filter(student=user)
        return AttendanceAlert.objects.none()


# ==================== Web Interface Views ====================

@login_required(login_url='users-web:login')
@require_http_methods(["GET"])
def faculty_dashboard(request):
    """
    Faculty dashboard showing attendance overview.
    
    Args:
        request: HTTP request
        
    Returns:
        Rendered faculty dashboard
    """
    if not request.user.is_faculty():
        messages.error(request, 'Access denied. Only faculty can access this page.')
        return redirect('home')
    
    sessions = AttendanceSession.objects.filter(faculty=request.user).order_by('-session_date')
    
    # Calculate statistics
    stats = {
        'total_sessions': sessions.count(),
        'ongoing_sessions': sessions.filter(status='ONGOING').count(),
        'completed_sessions': sessions.filter(status='COMPLETED').count(),
        'today_sessions': sessions.filter(session_date=timezone.now().date()),
    }
    
    context = {
        'page_title': 'Faculty Dashboard',
        'sessions': sessions[:10],
        'stats': stats,
    }
    
    return render(request, 'attendance/faculty_dashboard.html', context)


@login_required(login_url='users-web:login')
@require_http_methods(["GET", "POST"])
def create_attendance_session(request):
    """Create a new attendance session."""
    if not request.user.is_faculty():
        messages.error(request, 'Only faculty can create attendance sessions.')
        return redirect('home:index')
    
    if request.method == 'POST':
        form = AttendanceSessionForm(request.POST)
        if form.is_valid():
            session = form.save(commit=False)
            session.faculty = request.user
            session.save()
            logger.info(f"Attendance session created: {session.id}")
            messages.success(request, 'Attendance session created successfully!')
            return redirect('attendance-web:mark-attendance', session_id=session.id)
    else:
        form = AttendanceSessionForm()
    
    context = {
        'page_title': 'Create Attendance Session',
        'form': form,
    }
    
    return render(request, 'attendance/create_session.html', context)


@login_required(login_url='users-web:login')
@require_http_methods(["GET", "POST"])
def mark_attendance(request, session_id):
    """Mark attendance for a session."""
    session = get_object_or_404(AttendanceSession, id=session_id)
    
    if not request.user.is_faculty() or session.faculty != request.user:
        messages.error(request, 'Access denied.')
        return redirect('home')
    
    if request.method == 'POST':
        students = CustomUser.objects.filter(role='STUDENT')
        for student in students:
            status_value = request.POST.get(f'status_{student.id}', 'ABSENT')
            Attendance.objects.update_or_create(
                session=session,
                student=student,
                defaults={
                    'status': status_value,
                    'marked_by': request.user
                }
            )
        
        session.status = 'COMPLETED'
        session.save()
        logger.info(f"Attendance marked for session: {session.id}")
        messages.success(request, 'Attendance marked successfully!')
        return redirect('attendance-web:faculty-dashboard')
    
    students = CustomUser.objects.filter(role='STUDENT')
    existing_attendance = Attendance.objects.filter(session=session).values('student_id', 'status')
    attendance_dict = {str(att['student_id']): att['status'] for att in existing_attendance}
    
    context = {
        'page_title': 'Mark Attendance',
        'session': session,
        'students': students,
        'attendance_dict': attendance_dict,
    }
    
    return render(request, 'attendance/mark_attendance.html', context)


@login_required(login_url='users-web:login')
@require_http_methods(["GET"])
def student_attendance_view(request):
    """View student's attendance history."""
    if not request.user.is_student():
        messages.error(request, 'Only students can access this page.')
        return redirect('home:index')
    
    attendance_records = Attendance.objects.filter(student=request.user).select_related('session')
    
    # Statistics
    total = attendance_records.count()
    present = attendance_records.filter(status='PRESENT').count()
    absent = attendance_records.filter(status='ABSENT').count()
    
    attendance_percentage = (present / total * 100) if total > 0 else 0
    
    context = {
        'page_title': 'My Attendance',
        'records': attendance_records,
        'stats': {
            'total': total,
            'present': present,
            'absent': absent,
            'late': attendance_records.filter(status='LATE').count(),
            'excused': attendance_records.filter(status='EXCUSED').count(),
            'attendance_percentage': round(attendance_percentage, 2),
        }
    }
    
    return render(request, 'attendance/student_attendance.html', context)


@login_required(login_url='users-web:login')
@require_http_methods(["GET"])
def attendance_analytics(request):
    """View attendance analytics and charts."""
    if not request.user.is_faculty():
        messages.error(request, 'Only faculty can access analytics.')
        return redirect('home:index')
    
    sessions = AttendanceSession.objects.filter(faculty=request.user)
    
    # Prepare data for charts
    course_stats = {}
    for session in sessions:
        course = session.course_code
        if course not in course_stats:
            course_stats[course] = {
                'total': 0,
                'present': 0,
                'absent': 0,
            }
        
        records = session.attendance_records.all()
        course_stats[course]['total'] += records.count()
        course_stats[course]['present'] += records.filter(status='PRESENT').count()
        course_stats[course]['absent'] += records.filter(status='ABSENT').count()
    
    context = {
        'page_title': 'Attendance Analytics',
        'course_stats': course_stats,
        'sessions_count': sessions.count(),
    }
    
    return render(request, 'attendance/analytics.html', context)
