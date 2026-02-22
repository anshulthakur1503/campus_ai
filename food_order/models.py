"""
Models for Smart Food Stall Pre-Order System.
Includes menu items, orders, demand tracking, and analytics.
"""

from django.db import models
from django.utils import timezone
from django.core.validators import MinValueValidator, MaxValueValidator
import uuid

from users.models import CustomUser


class MenuItem(models.Model):
    """
    Model representing a food menu item.
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    # Basic info
    name = models.CharField(max_length=200, help_text="Name of the food item")
    description = models.TextField(blank=True, null=True, help_text="Item description")
    image = models.ImageField(
        upload_to='food_items/',
        blank=True,
        null=True,
        help_text="Food item image"
    )
    
    # Pricing and availability
    price = models.DecimalField(
        max_digits=6,
        decimal_places=2,
        validators=[MinValueValidator(0)],
        help_text="Price in INR"
    )
    available = models.BooleanField(
        default=True,
        help_text="Whether item is currently available"
    )
    vegetarian = models.BooleanField(
        default=True,
        help_text="Is this a vegetarian item?"
    )
    
    # Category
    CATEGORY_CHOICES = [
        ('BREAKFAST', 'Breakfast'),
        ('LUNCH', 'Lunch'),
        ('SNACKS', 'Snacks'),
        ('BEVERAGES', 'Beverages'),
        ('DESSERTS', 'Desserts'),
    ]
    category = models.CharField(
        max_length=20,
        choices=CATEGORY_CHOICES,
        help_text="Food category"
    )
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        """Meta options for MenuItem."""
        verbose_name = 'Menu Item'
        verbose_name_plural = 'Menu Items'
        ordering = ['category', 'name']
        indexes = [
            models.Index(fields=['category', 'available']),
        ]

    def __str__(self):
        """String representation."""
        return f"{self.name} (₹{self.price})"


class BreakTimeSlot(models.Model):
    """
    Model representing available break time slots for ordering.
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    name = models.CharField(max_length=50, help_text="Slot name (e.g., Morning Break, Lunch)")
    start_time = models.TimeField(help_text="Slot start time")
    end_time = models.TimeField(help_text="Slot end time")
    
    # Capacity and status
    max_orders = models.IntegerField(
        default=100,
        validators=[MinValueValidator(1)],
        help_text="Maximum orders for this slot"
    )
    is_active = models.BooleanField(
        default=True,
        help_text="Whether this slot is active"
    )
    
    class Meta:
        """Meta options for BreakTimeSlot."""
        verbose_name = 'Break Time Slot'
        verbose_name_plural = 'Break Time Slots'
        ordering = ['start_time']
        unique_together = ['start_time', 'end_time']

    def __str__(self):
        """String representation."""
        return f"{self.name} ({self.start_time} - {self.end_time})"

    def available_capacity(self):
        """
        Get remaining capacity for this slot today.
        
        Returns:
            int: Available slots
        """
        from django.utils import timezone
        today = timezone.now().date()
        
        current_orders = Order.objects.filter(
            slot=self,
            order_date=today,
            status__in=['PLACED', 'CONFIRMED']
        ).count()
        
        return max(0, self.max_orders - current_orders)


class Order(models.Model):
    """
    Model representing a food pre-order.
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    # Relations
    student = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE,
        related_name='food_orders',
        limit_choices_to={'role': 'STUDENT'},
        help_text="Student who placed the order"
    )
    slot = models.ForeignKey(
        BreakTimeSlot,
        on_delete=models.SET_NULL,
        null=True,
        related_name='orders',
        help_text="Break time slot for delivery"
    )
    
    # Order details
    STATUS_CHOICES = [
        ('PLACED', 'Placed'),
        ('CONFIRMED', 'Confirmed'),
        ('PREPARING', 'Preparing'),
        ('READY', 'Ready for Pickup'),
        ('COMPLETED', 'Completed'),
        ('CANCELLED', 'Cancelled'),
    ]
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='PLACED',
        help_text="Current order status"
    )
    
    # Timing
    order_date = models.DateField(
        default=timezone.now,
        help_text="Date of order"
    )
    order_time = models.TimeField(
        auto_now_add=True,
        help_text="Time when order was placed"
    )
    
    # Pricing
    total_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0)],
        default=0,
        help_text="Total order amount"
    )
    
    PAYMENT_CHOICES = [
        ('CASH', 'Cash'),
        ('CARD', 'Card'),
        ('WALLET', 'Digital Wallet'),
    ]
    payment_method = models.CharField(
        max_length=20,
        choices=PAYMENT_CHOICES,
        default='CASH',
        help_text="Payment method"
    )
    
    is_paid = models.BooleanField(
        default=False,
        help_text="Whether order has been paid"
    )
    
    # Notes
    special_instructions = models.TextField(
        blank=True,
        null=True,
        help_text="Special instructions (e.g., no onions, extra spice)"
    )
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        """Meta options for Order."""
        verbose_name = 'Food Order'
        verbose_name_plural = 'Food Orders'
        ordering = ['-order_date', '-order_time']
        indexes = [
            models.Index(fields=['student', 'order_date']),
            models.Index(fields=['status']),
            models.Index(fields=['slot', 'order_date']),
        ]

    def __str__(self):
        """String representation."""
        return f"Order #{self.id} - {self.student.get_full_name()}"

    def calculate_total(self):
        """
        Calculate total order amount.
        
        Returns:
            Decimal: Total amount
        """
        total = sum(item.get_item_total() for item in self.items.all())
        return total


class OrderItem(models.Model):
    """
    Model representing individual items in an order.
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    # Relations
    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name='items',
        help_text="Associated order"
    )
    item = models.ForeignKey(
        MenuItem,
        on_delete=models.SET_NULL,
        null=True,
        related_name='order_items',
        help_text="Food menu item"
    )
    
    # Quantity and price
    quantity = models.IntegerField(
        default=1,
        validators=[MinValueValidator(1)],
        help_text="Quantity ordered"
    )
    price = models.DecimalField(
        max_digits=6,
        decimal_places=2,
        validators=[MinValueValidator(0)],
        help_text="Price at time of order"
    )
    
    class Meta:
        """Meta options for OrderItem."""
        verbose_name = 'Order Item'
        verbose_name_plural = 'Order Items'

    def __str__(self):
        """String representation."""
        return f"{self.item.name} x{self.quantity}"

    def get_item_total(self):
        """
        Calculate total for this item.
        
        Returns:
            Decimal: Total (price * quantity)
        """
        return self.price * self.quantity


class DemandTracker(models.Model):
    """
    Model to track demand for peak hour prediction.
    Used for AI-based demand forecasting.
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    # Date and slot information
    date = models.DateField(help_text="Date of tracking")
    slot = models.ForeignKey(
        BreakTimeSlot,
        on_delete=models.CASCADE,
        related_name='demand_records',
        help_text="Associated break time slot"
    )
    
    # Metrics
    total_orders = models.IntegerField(
        default=0,
        help_text="Total orders for this slot"
    )
    unique_customers = models.IntegerField(
        default=0,
        help_text="Number of unique customers"
    )
    total_revenue = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        help_text="Total revenue for slot"
    )
    peak_demand_percentage = models.FloatField(
        default=0,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        help_text="Peak demand percentage (0-100)"
    )
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        """Meta options for DemandTracker."""
        verbose_name = 'Demand Tracker'
        verbose_name_plural = 'Demand Trackers'
        ordering = ['-date', 'slot']
        unique_together = ['date', 'slot']

    def __str__(self):
        """String representation."""
        return f"Demand: {self.date} - {self.slot.name}"
