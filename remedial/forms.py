"""
Django forms for Remedial Code System.
"""

from django import forms
from .models import RemedialSession


class RemedialSessionForm(forms.ModelForm):
    """Form for creating/editing remedial sessions."""
    
    class Meta:
        model = RemedialSession
        fields = ['course_name', 'course_code', 'description', 'session_date', 'start_time', 'end_time', 'classroom', 'max_capacity']
        widgets = {
            'course_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Course Name'}),
            'course_code': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Course Code'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'session_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'start_time': forms.TimeInput(attrs={'class': 'form-control', 'type': 'time'}),
            'end_time': forms.TimeInput(attrs={'class': 'form-control', 'type': 'time'}),
            'classroom': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Classroom Location'}),
            'max_capacity': forms.NumberInput(attrs={'class': 'form-control', 'min': 1}),
        }


class RemedialCodeRedeemForm(forms.Form):
    """Form for redeeming remedial codes."""
    
    code = forms.CharField(
        max_length=20,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter your remedial code',
            'autocomplete': 'off',
            'style': 'text-transform: uppercase; letter-spacing: 2px;'
        }),
        label='Remedial Code'
    )
