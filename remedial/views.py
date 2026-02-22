"""
Views for Remedial Code System.
"""

import logging
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.decorators.http import require_http_methods
from django.utils import timezone

from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated

from .models import RemedialSession, RemedialCode, RemedialAttendance, RemedialsAlert
from .serializers import RemedialSessionSerializer, RemedialCodeSerializer, RemedialAttendanceSerializer, RemedialsAlertSerializer

logger = logging.getLogger('campus_system')


# ==================== DRF API Views ====================

class RemedialSessionViewSet(viewsets.ModelViewSet):
    """ViewSet for managing remedial sessions."""
    
    serializer_class = RemedialSessionSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        """Get sessions based on user role."""
        user = self.request.user
        if user.is_faculty():
            return RemedialSession.objects.filter(faculty=user)
        return RemedialSession.objects.all()
    
    def perform_create(self, serializer):
        """Create session and generate codes."""
        session = serializer.save(faculty=self.request.user)
        self._generate_remedial_codes(session)
    
    def _generate_remedial_codes(self, session, count=30):
        """Generate unique codes for a session."""
        for _ in range(count):
            expires_at = timezone.make_aware(
                timezone.datetime.combine(
                    session.session_date,
                    session.end_time
                )
            )
            RemedialCode.objects.create(
                session=session,
                expires_at=expires_at
            )

    @action(detail=True, methods=['get'])
    def session_codes(self, request, pk=None):
        """Get redemption codes for a session."""
        session = self.get_object()
        codes = RemedialCode.objects.filter(session=session)
        serializer = RemedialCodeSerializer(codes, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['post'])
    def mark_attendance(self, request, pk=None):
        """Mark attendance using remedial code."""
        session = self.get_object()
        code = request.data.get('code')
        
        try:
            remedial_code = RemedialCode.objects.get(session=session, code=code)
            
            if not remedial_code.is_valid():
                return Response(
                    {'error': 'Code is invalid or expired'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            if remedial_code.redeemed:
                return Response(
                    {'error': 'Code already redeemed'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            # Create attendance record
            attendance, created = RemedialAttendance.objects.update_or_create(
                session=session,
                student=request.user,
                defaults={
                    'status': 'PRESENT',
                    'remedial_code': remedial_code
                }
            )
            
            # Mark code as redeemed
            remedial_code.redeemed = True
            remedial_code.redeemed_by = request.user
            remedial_code.redeemed_at = timezone.now()
            remedial_code.save()
            
            logger.info(f"Remedial attendance marked: {request.user.email} - {session.course_code}")
            return Response(
                {'message': 'Attendance marked successfully'},
                status=status.HTTP_200_OK
            )
        except RemedialCode.DoesNotExist:
            return Response(
                {'error': 'Invalid code'},
                status=status.HTTP_404_NOT_FOUND
            )


class RemedialAttendanceViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for viewing remedial attendance records."""
    
    serializer_class = RemedialAttendanceSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        """Get attendance based on user role."""
        user = self.request.user
        if user.is_student():
            return RemedialAttendance.objects.filter(student=user)
        elif user.is_faculty():
            return RemedialAttendance.objects.filter(session__faculty=user)
        return RemedialAttendance.objects.none()


# ==================== Web Interface Views ====================

@login_required(login_url='users-web:login')
@require_http_methods(["GET", "POST"])
def create_remedial_session(request):
    """Create a new remedial session (Faculty only)."""
    if not request.user.is_faculty() and not request.user.is_admin():
        messages.error(request, 'Only faculty can create remedial sessions.')
        return redirect('home:index')
    
    if request.method == 'POST':
        session = RemedialSession.objects.create(
            faculty=request.user,
            course_name=request.POST.get('course_name'),
            course_code=request.POST.get('course_code'),
            session_date=request.POST.get('session_date'),
            start_time=request.POST.get('start_time'),
            end_time=request.POST.get('end_time'),
            classroom=request.POST.get('classroom'),
            max_capacity=int(request.POST.get('max_capacity', 50)),
            description=request.POST.get('description', '')
        )
        
        # Generate codes
        expires_at = timezone.make_aware(
            timezone.datetime.combine(
                session.session_date,
                session.end_time
            )
        )
        for _ in range(30):
            RemedialCode.objects.create(
                session=session,
                expires_at=expires_at
            )
        
        logger.info(f"Remedial session created: {session.id}")
        messages.success(request, 'Remedial session created and codes generated!')
        return redirect('remedial-web:session-detail', session_id=session.id)
    
    context = {'page_title': 'Create Remedial Session'}
    return render(request, 'remedial/create_session.html', context)


@login_required(login_url='users-web:login')
@require_http_methods(["GET"])
def session_detail(request, session_id):
    """View remedial session details."""
    session = get_object_or_404(RemedialSession, id=session_id)
    
    # Check permissions
    if not request.user.is_faculty() or session.faculty != request.user:
        messages.error(request, 'Access denied.')
        return redirect('home')
    
    codes = RemedialCode.objects.filter(session=session)
    attendance = RemedialAttendance.objects.filter(session=session)
    
    context = {
        'page_title': f'Session: {session.course_code}',
        'session': session,
        'codes': codes,
        'attendance': attendance,
        'stats': {
            'total_codes': codes.count(),
            'redeemed_codes': codes.filter(redeemed=True).count(),
            'attendance_count': attendance.filter(status='PRESENT').count(),
        }
    }
    
    return render(request, 'remedial/session_detail.html', context)


@login_required(login_url='users-web:login')
@require_http_methods(["GET", "POST"])
def redeem_code(request):
    """Student page to redeem remedial code and mark attendance."""
    if not request.user.is_student():
        messages.error(request, 'Only students can redeem codes.')
        return redirect('home:index')
    
    if request.method == 'POST':
        code = request.POST.get('code', '').strip().upper()
        
        try:
            remedial_code = RemedialCode.objects.get(code=code)
            session = remedial_code.session
            
            if not remedial_code.is_valid():
                messages.error(request, 'Code is invalid or expired.')
                return redirect('remedial-web:redeem-code')
            
            if remedial_code.redeemed:
                messages.error(request, 'Code already redeemed.')
                return redirect('remedial-web:redeem-code')
            
            # Mark attendance
            attendance, created = RemedialAttendance.objects.update_or_create(
                session=session,
                student=request.user,
                defaults={
                    'status': 'PRESENT',
                    'remedial_code': remedial_code
                }
            )
            
            # Mark code as redeemed
            remedial_code.redeemed = True
            remedial_code.redeemed_by = request.user
            remedial_code.redeemed_at = timezone.now()
            remedial_code.save()
            
            logger.info(f"Code redeemed: {request.user.email} - {code}")
            messages.success(request, 'Attendance marked! Thank you for attending.')
            return redirect('remedial-web:my-attendance')
        
        except RemedialCode.DoesNotExist:
            messages.error(request, 'Invalid code. Please check and try again.')
    
    context = {'page_title': 'Redeem Remedial Code'}
    return render(request, 'remedial/redeem_code.html', context)


@login_required(login_url='users-web:login')
@require_http_methods(["GET"])
def my_remedial_attendance(request):
    """View student's remedial attendance history."""
    if not request.user.is_student():
        messages.error(request, 'Only students can view this.')
        return redirect('home')
    
    attendance_records = RemedialAttendance.objects.filter(
        student=request.user
    ).select_related('session')
    
    context = {
        'page_title': 'My Remedial Attendance',
        'attendance': attendance_records,
    }
    
    return render(request, 'remedial/student_attendance.html', context)
