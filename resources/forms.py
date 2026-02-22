"""
Django forms for Resources module.
"""

from django import forms
from .models import Course, Timetable


class TimetableForm(forms.ModelForm):
    """Form for creating/editing timetable entries."""
    
    class Meta:
        model = Timetable
        fields = ['course', 'classroom', 'faculty', 'date', 'start_time', 'end_time']
        widgets = {
            'course': forms.Select(attrs={'class': 'form-control'}),
            'classroom': forms.Select(attrs={'class': 'form-control'}),
            'faculty': forms.Select(attrs={'class': 'form-control'}),
            'date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'start_time': forms.TimeInput(attrs={'class': 'form-control', 'type': 'time'}),
            'end_time': forms.TimeInput(attrs={'class': 'form-control', 'type': 'time'}),
        }


class CourseForm(forms.ModelForm):
    """Form for creating/editing courses."""
    
    class Meta:
        model = Course
        fields = ['name', 'code', 'description', 'credits', 'semester', 'faculty']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Course Name'}),
            'code': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Course Code'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'credits': forms.NumberInput(attrs={'class': 'form-control', 'min': 0, 'max': 6}),
            'semester': forms.Select(attrs={'class': 'form-control'}),
            'faculty': forms.Select(attrs={'class': 'form-control'}),
        }
