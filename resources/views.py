"""
Views for Campus Resources module.
"""

from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.decorators.http import require_http_methods
from django.db.models import Sum, Avg

from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated

from .models import Block, Classroom, Course, Timetable, ResourceUtilization, FacultyWorkload
from .serializers import (
    BlockSerializer, ClassroomSerializer, CourseSerializer, TimetableSerializer,
    ResourceUtilizationSerializer, FacultyWorkloadSerializer
)


# ==================== DRF API Views ====================

class BlockViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for Blocks."""
    queryset = Block.objects.all()
    serializer_class = BlockSerializer
    permission_classes = [IsAuthenticated]


class ClassroomViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for Classrooms."""
    queryset = Classroom.objects.all()
    serializer_class = ClassroomSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ['block']


class CourseViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for Courses."""
    queryset = Course.objects.all()
    serializer_class = CourseSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ['semester', 'faculty']


class TimetableViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for Timetable entries."""
    queryset = Timetable.objects.all()
    serializer_class = TimetableSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ['date', 'classroom', 'faculty']


class ResourceUtilizationViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for Resource Utilization data."""
    queryset = ResourceUtilization.objects.all().order_by('-date')
    serializer_class = ResourceUtilizationSerializer
    permission_classes = [IsAuthenticated]


class FacultyWorkloadViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for Faculty Workload data."""
    queryset = FacultyWorkload.objects.all().order_by('-date')
    serializer_class = FacultyWorkloadSerializer
    permission_classes = [IsAuthenticated]


# ==================== Web Interface Views ====================

@login_required(login_url='users-web:login')
@require_http_methods(["GET"])
def resource_dashboard(request):
    """View resource dashboard with analytics."""
    
    # Get all data
    blocks = Block.objects.all()
    classrooms = Classroom.objects.all()
    courses = Course.objects.all()
    
    # Calculate statistics
    total_capacity = sum(c.capacity for c in classrooms)
    total_occupancy = sum(c.get_current_occupancy() for c in classrooms)
    utilization_percentage = (total_occupancy / total_capacity * 100) if total_capacity > 0 else 0
    
    context = {
        'page_title': 'Resource Dashboard',
        'blocks': blocks,
        'classrooms': classrooms,
        'courses': courses,
        'stats': {
            'total_blocks': blocks.count(),
            'total_classrooms': classrooms.count(),
            'total_courses': courses.count(),
            'total_capacity': total_capacity,
            'total_occupancy': total_occupancy,
            'utilization_percentage': round(utilization_percentage, 2),
        }
    }
    
    return render(request, 'resources/dashboard.html', context)


@login_required(login_url='users-web:login')
@require_http_methods(["GET"])
def block_view(request, block_id):
    """View block details with classroom information."""
    from .models import Block
    block = Block.objects.get(id=block_id)
    classrooms = block.classrooms.all()
    
    context = {
        'page_title': f'Block {block.name}',
        'block': block,
        'classrooms': classrooms,
        'utilization': round(block.get_utilization_percentage(), 2),
    }
    
    return render(request, 'resources/block_detail.html', context)


@login_required(login_url='users-web:login')
@require_http_methods(["GET"])
def faculty_workload_view(request):
    """View faculty workload distribution."""
    if not request.user.is_admin():
        messages.error(request, 'Only admins can view faculty workload.')
        return redirect('home:index')
    
    workload_records = FacultyWorkload.objects.all().select_related('faculty').order_by('-date')
    
    context = {
        'page_title': 'Faculty Workload Analysis',
        'workloads': workload_records,
    }
    
    return render(request, 'resources/faculty_workload.html', context)


@login_required(login_url='users-web:login')
@require_http_methods(["GET"])  
def utilization_analytics(request):
    """View resource utilization analytics."""
    utilization_data = ResourceUtilization.objects.all().order_by('-date')[:30]
    
    context = {
        'page_title': 'Utilization Analytics',
        'utilizations': utilization_data,
    }
    
    return render(request, 'resources/analytics.html', context)
