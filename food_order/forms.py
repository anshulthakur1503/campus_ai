"""
Django forms for Food Order System.
"""

from django import forms
from .models import MenuItem, Order, OrderItem, BreakTimeSlot


class OrderCreationForm(forms.Form):
    """Form for placing a food order."""
    
    slot = forms.ModelChoiceField(
        queryset=BreakTimeSlot.objects.filter(is_active=True),
        widget=forms.Select(attrs={'class': 'form-control'}),
        label='Select Break Time Slot'
    )
    
    special_instructions = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 3,
            'placeholder': 'Special instructions (optional)'
        }),
        label='Special Instructions'
    )
    
    payment_method = forms.ChoiceField(
        choices=Order.PAYMENT_CHOICES,
        widget=forms.RadioSelect(attrs={'class': 'form-check-input'}),
        label='Payment Method'
    )


class OrderItemForm(forms.ModelForm):
    """Form for adding items to cart."""
    
    class Meta:
        model = OrderItem
        fields = ['item', 'quantity']
        widgets = {
            'item': forms.Select(attrs={'class': 'form-control'}),
            'quantity': forms.NumberInput(attrs={
                'class': 'form-control',
                'type': 'number',
                'min': 1,
                'max': 10
            }),
        }


class MenuFilterForm(forms.Form):
    """Form for filtering menu items."""
    
    CATEGORY_CHOICES = [('', 'All Categories')] + MenuItem.CATEGORY_CHOICES
    
    search = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Search items...'
        })
    )
    
    category = forms.ChoiceField(
        choices=CATEGORY_CHOICES,
        required=False,
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    
    vegetarian_only = forms.BooleanField(
        required=False,
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        label='Vegetarian Only'
    )
