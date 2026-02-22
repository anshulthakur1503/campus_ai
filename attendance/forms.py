"""
Django forms for Attendance System.
"""

from django import forms
from django.utils import timezone
from .models import AttendanceSession, Attendance, FaceEncoding, AttendanceAlert


class AttendanceSessionForm(forms.ModelForm):
    """Form for creating/editing attendance sessions."""

    class Meta:
        model = AttendanceSession
        fields = ['course_name', 'course_code', 'classroom', 'session_date', 'start_time', 'end_time']
        widgets = {
            'course_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Course Name'
            }),
            'course_code': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Course Code'
            }),
            'classroom': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Classroom/Block'
            }),
            'session_date': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date',
                'value': timezone.now().date()
            }),
            'start_time': forms.TimeInput(attrs={
                'class': 'form-control',
                'type': 'time'
            }),
            'end_time': forms.TimeInput(attrs={
                'class': 'form-control',
                'type': 'time'
            }),
        }


class AttendanceMarkForm(forms.ModelForm):
    """Form for marking attendance for students."""

    class Meta:
        model = Attendance
        fields = ['student', 'status', 'notes']
        widgets = {
            'student': forms.Select(attrs={
                'class': 'form-control'
            }),
            'status': forms.Select(attrs={
                'class': 'form-control'
            }),
            'notes': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Additional notes'
            }),
        }


class BulkAttendanceForm(forms.Form):
    """Form for bulk attendance marking."""

    csv_file = forms.FileField(
        widget=forms.FileInput(attrs={
            'class': 'form-control',
            'accept': '.csv'
        }),
        label='Upload CSV File',
        help_text='CSV format: student_email,status'
    )
    session = forms.ModelChoiceField(
        queryset=AttendanceSession.objects.filter(status='ONGOING'),
        widget=forms.Select(attrs={
            'class': 'form-control'
        }),
        label='Attendance Session'
    )


class AttendanceFilterForm(forms.Form):
    """Form for filtering attendance records."""

    FILTER_CHOICES = [
        ('', 'All Status'),
        ('PRESENT', 'Present'),
        ('ABSENT', 'Absent'),
        ('LATE', 'Late'),
        ('EXCUSED', 'Excused'),
    ]
    
    status = forms.ChoiceField(
        choices=FILTER_CHOICES,
        required=False,
        widget=forms.Select(attrs={
            'class': 'form-control'
        })
    )
    
    course_code = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Course Code'
        })
    )
    
    date_from = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={
            'class': 'form-control',
            'type': 'date'
        })
    )
    
    date_to = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={
            'class': 'form-control',
            'type': 'date'
        })
    )


class FaceRecognitionUploadForm(forms.ModelForm):
    """Form for uploading face image for recognition."""

    class Meta:
        model = FaceEncoding
        fields = ['face_image']
        widgets = {
            'face_image': forms.FileInput(attrs={
                'class': 'form-control',
                'accept': 'image/*'
            })
        }


class AttendanceAlertForm(forms.ModelForm):
    """Form for managing attendance alerts."""

    class Meta:
        model = AttendanceAlert
        fields = ['student', 'course_name', 'alert_type', 'attendance_percentage', 'required_percentage', 'status']
        widgets = {
            'student': forms.Select(attrs={
                'class': 'form-control'
            }),
            'course_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Course Name'
            }),
            'alert_type': forms.Select(attrs={
                'class': 'form-control'
            }),
            'attendance_percentage': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': 0,
                'max': 100
            }),
            'required_percentage': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': 0,
                'max': 100
            }),
            'status': forms.Select(attrs={
                'class': 'form-control'
            }),
        }
