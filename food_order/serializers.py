"""
Serializers for Food Stall Pre-Order System.
"""

from rest_framework import serializers
from .models import MenuItem, BreakTimeSlot, Order, OrderItem, DemandTracker


class MenuItemSerializer(serializers.ModelSerializer):
    """Serializer for Menu Items."""
    
    category_display = serializers.CharField(source='get_category_display', read_only=True)

    class Meta:
        model = MenuItem
        fields = [
            'id', 'name', 'description', 'price', 'image', 'available',
            'vegetarian', 'category', 'category_display', 'created_at'
        ]


class BreakTimeSlotSerializer(serializers.ModelSerializer):
    """Serializer for Break Time Slots."""
    
    available_capacity = serializers.SerializerMethodField()

    class Meta:
        model = BreakTimeSlot
        fields = [
            'id', 'name', 'start_time', 'end_time', 'max_orders',
            'available_capacity', 'is_active'
        ]

    def get_available_capacity(self, obj):
        """Get remaining capacity."""
        return obj.available_capacity()


class OrderItemSerializer(serializers.ModelSerializer):
    """Serializer for Order Items."""
    
    item_name = serializers.CharField(source='item.name', read_only=True)
    item_total = serializers.SerializerMethodField()

    class Meta:
        model = OrderItem
        fields = ['id', 'item', 'item_name', 'quantity', 'price', 'item_total']

    def get_item_total(self, obj):
        """Calculate total for item."""
        return float(obj.get_item_total())


class OrderSerializer(serializers.ModelSerializer):
    """Serializer for Orders."""
    
    items = OrderItemSerializer(many=True, read_only=True)
    student_name = serializers.CharField(source='student.get_full_name', read_only=True)
    slot_name = serializers.CharField(source='slot.name', read_only=True)

    class Meta:
        model = Order
        fields = [
            'id', 'student', 'student_name', 'slot', 'slot_name', 'status',
            'order_date', 'order_time', 'total_amount', 'payment_method',
            'is_paid', 'special_instructions', 'items', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']


class DemandTrackerSerializer(serializers.ModelSerializer):
    """Serializer for Demand Tracking data."""

    class Meta:
        model = DemandTracker
        fields = [
            'id', 'date', 'slot', 'total_orders', 'unique_customers',
            'total_revenue', 'peak_demand_percentage', 'created_at'
        ]
