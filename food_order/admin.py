"""
Admin interface for Food Order System.
"""

from django.contrib import admin
from django.utils.html import format_html
from .models import MenuItem, BreakTimeSlot, Order, OrderItem, DemandTracker


@admin.register(MenuItem)
class MenuItemAdmin(admin.ModelAdmin):
    """Admin for Menu Items."""
    
    list_display = ['name', 'category', 'price', 'available', 'veg_badge']
    list_filter = ['category', 'available', 'vegetarian']
    search_fields = ['name', 'description']
    readonly_fields = ['id', 'created_at', 'updated_at']
    
    fieldsets = (
        ('Item Information', {'fields': ('id', 'name', 'description')}),
        ('Category & Type', {'fields': ('category', 'vegetarian')}),
        ('Pricing & Availability', {'fields': ('price', 'available')}),
        ('Image', {'fields': ('image',)}),
        ('Metadata', {'fields': ('created_at', 'updated_at'), 'classes': ('collapse',)}),
    )

    def veg_badge(self, obj):
        """Display vegetarian badge."""
        if obj.vegetarian:
            return format_html('<span style="color: green;">✓ Veg</span>')
        return format_html('<span style="color: red;">✗ Non-Veg</span>')
    veg_badge.short_description = 'Vegetarian'


@admin.register(BreakTimeSlot)
class BreakTimeSlotAdmin(admin.ModelAdmin):
    """Admin for Break Time Slots."""
    
    list_display = ['name', 'start_time', 'end_time', 'max_orders', 'is_active']
    list_filter = ['is_active']
    readonly_fields = ['id']


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    """Admin for Orders."""
    
    list_display = ['order_id', 'student_name', 'slot', 'status', 'total_amount', 'payment_status']
    list_filter = ['status', 'order_date', 'payment_method', 'is_paid']
    search_fields = ['student__email', 'student__first_name']
    readonly_fields = ['id', 'created_at', 'completed_at']
    
    fieldsets = (
        ('Order Information', {'fields': ('id', 'student', 'slot', 'order_date', 'order_time')}),
        ('Order Status', {'fields': ('status', 'special_instructions')}),
        ('Payment', {'fields': ('total_amount', 'payment_method', 'is_paid')}),
        ('Metadata', {'fields': ('created_at', 'completed_at'), 'classes': ('collapse',)}),
    )

    def order_id(self, obj):
        """Display short order ID."""
        return str(obj.id)[:8]
    order_id.short_description = 'Order ID'

    def student_name(self, obj):
        """Display student name."""
        return obj.student.get_full_name()
    student_name.short_description = 'Student'

    def payment_status(self, obj):
        """Display payment status."""
        if obj.is_paid:
            return format_html('<span style="color: green;">✓ Paid</span>')
        return format_html('<span style="color: red;">✗ Unpaid</span>')
    payment_status.short_description = 'Payment'


@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    """Admin for Order Items."""
    
    list_display = ['item_name', 'quantity', 'price', 'item_total']
    readonly_fields = ['id', 'item_total']
    
    def item_name(self, obj):
        """Display item name."""
        return obj.item.name if obj.item else 'Deleted Item'
    item_name.short_description = 'Item'

    def item_total(self, obj):
        """Display total for item."""
        return f"₹{obj.get_item_total()}"
    item_total.short_description = 'Total'


@admin.register(DemandTracker)
class DemandTrackerAdmin(admin.ModelAdmin):
    """Admin for Demand Tracking."""
    
    list_display = ['date', 'slot', 'total_orders', 'unique_customers', 'peak_demand']
    list_filter = ['date', 'slot']
    readonly_fields = ['id', 'created_at']
    
    def peak_demand(self, obj):
        """Display peak demand percentage."""
        color = 'green' if obj.peak_demand_percentage < 50 else 'orange' if obj.peak_demand_percentage < 80 else 'red'
        return format_html(
            '<span style="color: {};">{:.1f}%</span>',
            color,
            obj.peak_demand_percentage
        )
    peak_demand.short_description = 'Peak Demand'
