# Contributing Guidelines
# Smart AI-Enabled LPU Campus Management System

Thank you for your interest in contributing to Smart Campus! This document provides guidelines and instructions for contributing.

## Table of Contents

1. [Code of Conduct](#code-of-conduct)
2. [Getting Started](#getting-started)
3. [Development Setup](#development-setup)
4. [Making Changes](#making-changes)
5. [Testing](#testing)
6. [Code Style](#code-style)
7. [Submitting Changes](#submitting-changes)
8. [Reporting Bugs](#reporting-bugs)
9. [Feature Requests](#feature-requests)

## Code of Conduct

- Be respectful and inclusive
- Make constructive criticism
- Focus on the code, not the person
- Report unacceptable behavior

## Getting Started

1. Fork the repository
2. Clone your fork: `git clone https://github.com/your-username/campus_system.git`
3. Add upstream: `git remote add upstream https://github.com/original/campus_system.git`
4. Create a branch: `git checkout -b feature/your-feature-name`

## Development Setup

### Prerequisites
- Python 3.10+
- PostgreSQL or SQLite
- Redis (optional, for caching)
- Git

### Setup Steps

```bash
# Navigate to project
cd campus_system/smart-campus

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
pip install -r requirements-dev.txt

# Copy environment file
cp .env.example .env

# Run migrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser

# Run development server
python manage.py runserver
```

### Database

For development, SQLite is fine:
```env
USE_SQLITE=True
```

For production-like testing, use PostgreSQL:
```env
USE_SQLITE=False
DB_ENGINE=django.db.backends.postgresql
DB_NAME=campus_system_db
DB_USER=postgres
DB_PASSWORD=postgres
DB_HOST=localhost
DB_PORT=5432
```

## Making Changes

### Branch Naming Convention

```
feature/feature-name        # New feature
bugfix/bug-description      # Bug fix
docs/documentation-update   # Documentation
refactor/refactoring-task   # Code refactoring
test/test-improvements      # Test improvements
```

### Commit Message Convention

```
<type>(<scope>): <subject>

<body>

<footer>
```

#### Types:
- **feat**: A new feature
- **fix**: A bug fix
- **docs**: Documentation only changes
- **style**: Changes that don't affect code meaning (formatting, etc)
- **refactor**: Code change that neither fixes a bug nor adds a feature
- **perf**: Code change that improves performance
- **test**: Adding tests or fixing existing tests
- **chore**: Changes to build process, dependencies, etc

#### Example:
```
feat(attendance): add face recognition support

- Implement face encoding generation
- Add facial matching algorithm
- Create FaceEncoding model
- Add tests for face recognition

Closes #123
```

### Code Structure

- Always work on feature branches
- Create one feature per branch
- Keep commits atomic and meaningful
- Update tests as you modify code
- Update documentation for API changes

## Testing

### Running Tests

```bash
# Run all tests
python manage.py test

# Run specific app tests
python manage.py test attendance

# Run with coverage
pytest --cov=.
coverage report

# Test specific test class
python manage.py test attendance.tests.AttendanceModelTests
```

### Writing Tests

Place tests in `app/tests.py` or `app/tests/` directory:

```python
from django.test import TestCase
from django.contrib.auth import get_user_model

User = get_user_model()

class AttendanceModelTests(TestCase):
    """Test Attendance model"""
    
    def setUp(self):
        """Setup test data"""
        self.user = User.objects.create_user(
            email='test@example.com',
            password='testpass123'
        )
    
    def test_attendance_creation(self):
        """Test creating attendance record"""
        # Arrange & Act
        attendance = Attendance.objects.create(
            session_id='uuid',
            student=self.user,
            status='PRESENT'
        )
        
        # Assert
        self.assertEqual(attendance.status, 'PRESENT')
        self.assertEqual(attendance.student, self.user)

class AttendanceAPITests(TestCase):
    """Test Attendance API endpoints"""
    
    def setUp(self):
        """Setup test data"""
        self.user = User.objects.create_user(
            email='faculty@example.com',
            password='testpass123',
            user_type='FACULTY'
        )
        self.client.login(email='faculty@example.com', password='testpass123')
    
    def test_get_sessions_list(self):
        """Test GET /api/v1/attendance/sessions/"""
        response = self.client.get('/api/v1/attendance/sessions/')
        self.assertEqual(response.status_code, 200)
```

## Code Style

### Python Code Style (PEP 8)

We follow PEP 8 with some modifications:

```python
# Good
def create_attendance_session(course, classroom, start_time):
    """
    Create a new attendance session.
    
    Args:
        course: Course object
        classroom: Classroom identifier
        start_time: Session start time
    
    Returns:
        AttendanceSession object
    
    Raises:
        ValueError: If invalid inputs
    """
    if not course:
        raise ValueError("Course is required")
    
    session = AttendanceSession.objects.create(
        course=course,
        classroom=classroom,
        start_time=start_time,
        status='SCHEDULED'
    )
    return session

# Bad
def create_session(c, classroom, st):
    s = AttendanceSession.objects.create(course=c, classroom=classroom, start_time=st)
    return s
```

### Formatting

Use `black` for automatic formatting:

```bash
black .
```

Sort imports with `isort`:

```bash
isort .
```

Check code quality with `flake8`:

```bash
flake8 .
```

### Django Best Practices

**Models:**
```python
class Attendance(models.Model):
    """Student attendance record"""
    
    # Use descriptive names
    id = models.UUIDField(primary_key=True, default=uuid4, editable=False)
    session = models.ForeignKey(AttendanceSession, on_delete=models.CASCADE)
    student = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES)
    
    # Add indexes for frequently queried fields
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['session', 'student']),
        ]
    
    def __str__(self):
        return f"{self.student} - {self.session}"
```

**Views:**
```python
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

class AttendanceViewSet(viewsets.ModelViewSet):
    """API viewset for attendance management"""
    
    queryset = Attendance.objects.all()
    serializer_class = AttendanceSerializer
    permission_classes = [IsAuthenticated]
    
    @action(detail=False, methods=['get'])
    def my_records(self, request):
        """Get current user's attendance records"""
        records = self.get_queryset().filter(student=request.user)
        serializer = self.get_serializer(records, many=True)
        return Response(serializer.data)
```

**Serializers:**
```python
from rest_framework import serializers

class AttendanceSerializer(serializers.ModelSerializer):
    student_name = serializers.CharField(source='student.get_full_name', read_only=True)
    
    class Meta:
        model = Attendance
        fields = ['id', 'session', 'student', 'student_name', 'status', 'marked_at']
        read_only_fields = ['id', 'marked_at']
    
    def validate_status(self, value):
        """Validate status field"""
        if value not in dict(Attendance.STATUS_CHOICES).keys():
            raise serializers.ValidationError("Invalid status")
        return value
```

## Submitting Changes

### Before Submitting

1. **Update documentation**
   - Update README if needed
   - Add docstrings to new functions
   - Update API docs if endpoints change

2. **Run tests**
   ```bash
   python manage.py test
   pytest --cov=.
   ```

3. **Format code**
   ```bash
   black .
   isort .
   ```

4. **Check for issues**
   ```bash
   python manage.py check
   flake8 .
   ```

### Creating Pull Request

1. Push to your fork
   ```bash
   git push origin feature/your-feature-name
   ```

2. Create Pull Request with:
   - Clear title
   - Description of changes
   - Why changes are needed
   - Related issues (Closes #123)
   - Screenshots for UI changes

3. PR Template:
   ```markdown
   ## Description
   Brief description of what this PR does
   
   ## Type of Change
   - [ ] Bug fix
   - [ ] New feature
   - [ ] Breaking change
   - [ ] Documentation update
   
   ## Related Issues
   Closes #123
   
   ## Checklist
   - [ ] I have tested this change
   - [ ] I have updated documentation
   - [ ] Code follows style guidelines
   - [ ] No new warnings generated
   
   ## Screenshots (if applicable)
   ```

### PR Review Process

- At least 2 approvals required
- All tests must pass
- Code coverage must not decrease
- No conflicts with main branch

## Reporting Bugs

### Bug Report Template

**Title:** Brief description of the bug

**Description:**
- Expected behavior
- Actual behavior
- Steps to reproduce
- Environment (Python version, OS, etc)

**Example:**
```
Title: Attendance session not creating

Description:
Expected: When faculty clicks "Create Session", a new session should be created
Actual: Getting 500 error when submitting form

Steps:
1. Log in as faculty
2. Go to /attendance/create-session/
3. Fill form with valid data
4. Click Submit
5. See error

Environment:
- Python 3.10
- Django 4.2
- Windows 11
- SQLite
```

## Feature Requests

### Feature Request Template

**Title:** Brief description of feature

**Description:**
- Why this feature is needed
- User stories
- Acceptance criteria
- Proposed implementation (optional)

**Example:**
```
Title: Add email notifications for attendance alerts

Description:
As a student, I want to receive email notifications when my attendance is low
So that I can take corrective action

Acceptance Criteria:
- Send email when attendance drops below 75%
- Allow users to enable/disable notifications
- Include attendance percentage in email

Proposed Implementation:
- Add NotificationPreference model
- Create email template
- Setup Celery task for async email sending
```

## Development Tips

### Useful Commands

```bash
# Run migrations
python manage.py migrate

# Create new migration
python manage.py makemigrations

# Database shell
python manage.py dbshell

# Django shell
python manage.py shell

# Run server with threading
python manage.py runserver --nothreading

# Create dummy data
python manage.py loaddata fixtures/*.json

# Export data
python manage.py dumpdata app.Model > data.json
```

### Debugging

```python
# Using Django debug toolbar (in development)
# pip install django-debug-toolbar

# Print debugging
print("Debug output:", variable)

# Using pdb
import pdb; pdb.set_trace()

# Using ipdb (better pdb)
# pip install ipdb
import ipdb; ipdb.set_trace()

# Logging
import logging
logger = logging.getLogger(__name__)
logger.debug("Debug message")
logger.error("Error message")
```

### Performance

```bash
# Check slow queries
python manage.py debugsqlshell

# Profile code
import cProfile
pr = cProfile.Profile()
pr.enable()
# ... code to profile ...
pr.disable()
pr.print_stats()

# Memory usage
pip install memory_profiler
python -m memory_profiler script.py
```

## Resources

- [Django Documentation](https://docs.djangoproject.com/)
- [Django REST Framework](https://www.django-rest-framework.org/)
- [Python PEP 8](https://www.python.org/dev/peps/pep-0008/)
- [Git Guide](https://git-scm.com/doc)

## Questions?

- Create an issue with tag `question`
- Ask in discussions
- Contact maintainers

## Thank You!

Your contributions help make Smart Campus better for everyone!

---

**Last Updated:** February 21, 2026
