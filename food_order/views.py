"""
Views for Food Stall Pre-Order System.
"""

import logging
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.decorators.http import require_http_methods
from django.db.models import Q, Count, Sum
from django.utils import timezone

from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated

from .models import MenuItem, BreakTimeSlot, Order, OrderItem, DemandTracker
from .serializers import MenuItemSerializer, BreakTimeSlotSerializer, OrderSerializer, DemandTrackerSerializer
from .forms import OrderCreationForm, MenuFilterForm

logger = logging.getLogger('campus_system')


# ==================== DRF API Views ====================

class MenuItemViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for menu items."""
    
    queryset = MenuItem.objects.filter(available=True)
    serializer_class = MenuItemSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ['category', 'vegetarian']


class BreakTimeSlotViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for break time slots."""
    
    queryset = BreakTimeSlot.objects.filter(is_active=True)
    serializer_class = BreakTimeSlotSerializer
    permission_classes = [IsAuthenticated]


class OrderViewSet(viewsets.ModelViewSet):
    """ViewSet for managing orders."""
    
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        """Get orders based on user role."""
        user = self.request.user
        if user.is_student():
            return Order.objects.filter(student=user)
        return Order.objects.none()
    
    def perform_create(self, serializer):
        """Create new order for student."""
        serializer.save(student=self.request.user)

    @action(detail=False, methods=['get'])
    def my_orders(self, request):
        """Get current student's orders."""
        orders = Order.objects.filter(student=request.user).order_by('-order_date')
        serializer = self.get_serializer(orders, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['post'])
    def cancel_order(self, request, pk=None):
        """Cancel an order."""
        order = self.get_object()
        
        if order.student != request.user:
            return Response(
                {'error': 'Cannot cancel order'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        if order.status not in ['PLACED', 'CONFIRMED']:
            return Response(
                {'error': 'Order cannot be cancelled in current status'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        order.status = 'CANCELLED'
        order.save()
        logger.info(f"Order cancelled: {order.id}")
        
        return Response(
            {'message': 'Order cancelled successfully'},
            status=status.HTTP_200_OK
        )


class DemandTrackerViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for demand tracking analytics."""
    
    queryset = DemandTracker.objects.all().order_by('-date')
    serializer_class = DemandTrackerSerializer
    permission_classes = [IsAuthenticated]
    
    @action(detail=False, methods=['get'])
    def peak_hours(self, request):
        """Get peak hours analysis."""
        today = timezone.now().date()
        today_demands = DemandTracker.objects.filter(date=today)
        
        peak_slots = today_demands.filter(
            peak_demand_percentage__gte=70
        ).order_by('-peak_demand_percentage')
        
        serializer = DemandTrackerSerializer(peak_slots, many=True)
        return Response(serializer.data)


# ==================== Web Interface Views ====================

@login_required(login_url='users-web:login')
@require_http_methods(["GET"])
def menu_view(request):
    """Display food menu."""
    if not request.user.is_student() and not request.user.is_admin():
        messages.error(request, 'Only students can view the menu.')
        return redirect('home:index')
    
    form = MenuFilterForm(request.GET)
    items = MenuItem.objects.filter(available=True)
    
    if form.is_valid():
        if form.cleaned_data.get('search'):
            items = items.filter(
                Q(name__icontains=form.cleaned_data['search']) |
                Q(description__icontains=form.cleaned_data['search'])
            )
        
        if form.cleaned_data.get('category'):
            items = items.filter(category=form.cleaned_data['category'])
        
        if form.cleaned_data.get('vegetarian_only'):
            items = items.filter(vegetarian=True)
    
    context = {
        'page_title': 'Food Menu',
        'items': items,
        'form': form,
    }
    
    return render(request, 'food_order/menu.html', context)


@login_required(login_url='users-web:login')
@require_http_methods(["GET", "POST"])
def place_order(request):
    """Place a food order."""
    if not request.user.is_student() and not request.user.is_admin():
        messages.error(request, 'Only students can place orders.')
        return redirect('home:index')
    
    if request.method == 'POST':
        form = OrderCreationForm(request.POST)
        if form.is_valid():
            order = Order.objects.create(
                student=request.user,
                slot=form.cleaned_data['slot'],
                payment_method=form.cleaned_data['payment_method'],
                special_instructions=form.cleaned_data['special_instructions'],
                status='PLACED'
            )
            
            logger.info(f"Order created: {order.id}")
            messages.success(request, 'Order placed successfully!')
            return redirect('food-web:order-detail', order_id=order.id)
    else:
        form = OrderCreationForm()
    
    context = {
        'page_title': 'Place Order',
        'form': form,
    }
    
    return render(request, 'food_order/place_order.html', context)


@login_required(login_url='users-web:login')
@require_http_methods(["GET"])
def order_detail(request, order_id):
    """View order details."""
    order = get_object_or_404(Order, id=order_id, student=request.user)
    
    context = {
        'page_title': 'Order Details',
        'order': order,
    }
    
    return render(request, 'food_order/order_detail.html', context)


@login_required(login_url='users-web:login')
@require_http_methods(["GET"])
def order_history(request):
    """View order history."""
    if not request.user.is_student():
        messages.error(request, 'Only students can view orders.')
        return redirect('home:index')
    
    orders = Order.objects.filter(student=request.user).order_by('-order_date')
    
    # Statistics
    stats = {
        'total_orders': orders.count(),
        'completed_orders': orders.filter(status='COMPLETED').count(),
        'pending_orders': orders.filter(status__in=['PLACED', 'CONFIRMED', 'PREPARING']).count(),
        'total_spent': orders.filter(status='COMPLETED').aggregate(Sum('total_amount'))['total_amount__sum'] or 0,
    }
    
    context = {
        'page_title': 'Order History',
        'orders': orders,
        'stats': stats,
    }
    
    return render(request, 'food_order/order_history.html', context)


@login_required(login_url='users-web:login')
@require_http_methods(["GET"])
def demand_analytics(request):
    """View demand analytics for peak hours."""
    # Get today's demand data
    today = timezone.now().date()
    today_demands = DemandTracker.objects.filter(date=today)
    
    context = {
        'page_title': 'Demand Analytics',
        'demands': today_demands,
    }
    
    return render(request, 'food_order/demand_analytics.html', context)
