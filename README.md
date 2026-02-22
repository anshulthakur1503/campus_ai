# Smart AI-Enabled LPU Campus Management System

> A production-level, full-stack integrated campus management solution combining attendance, food ordering, resource planning, and remedial education systems with AI/ML capabilities.

## 🎯 Project Overview

This is a comprehensive Django-based campus management system designed for **Lovely Professional University (LPU)** that integrates four core modules into a unified platform:

1. **Smart Attendance System** - Facial recognition-enabled attendance with analytics
2. **Smart Food Stall Pre-Order System** - Online food ordering with demand prediction
3. **Campus Resource & Parameter Estimation** - Resource utilization tracking and optimization
4. **Make-up Class & Remedial Code System** - Automated remedial scheduling and attendance

### Key Features
- 🔐 Role-based authentication (Admin, Faculty, Student)
- 🧠 AI/ML integration (Face recognition, Demand prediction)
- 📊 Real-time analytics dashboards with Chart.js
- 📱 REST API (DRF) + Web interface
- 🗄️ PostgreSQL + SQLite support
- 🎨 Bootstrap 5 responsive UI
- 📝 Comprehensive logging & error handling
- 🚀 Production-ready code quality

---

## 🏗️ Architecture Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                    Smart Campus System                          │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  ┌──────────────────┬──────────────────┬──────────────────┐   │
│  │   Attendance     │  Food Order      │  Resources       │   │
│  │   • Sessions     │  • Menu Items    │  • Blocks        │   │
│  │   • Records      │  • Orders        │  • Classrooms    │   │
│  │   • Face Recog   │  • Demand Track  │  • Courses       │   │
│  │   • Alerts       │  • Peak Predict  │  • Timetable     │   │
│  └──────────────────┴──────────────────┴──────────────────┘   │
│                                                                 │
│  ┌──────────────────┬──────────────────┬──────────────────┐   │
│  │  Remedial Code   │   Users/Auth     │   AI Module      │   │
│  │  • Sessions      │  • CustomUser    │  • Face Recog    │   │
│  │  • Codes         │  • Signals       │  • Demand Pred   │   │
│  │  • Attendance    │  • Permissions   │  • Insights      │   │
│  │  • Alerts        │  • Validation    │  • Analytics     │   │
│  └──────────────────┴──────────────────┴──────────────────┘   │
│                                                                 │
│  ┌─────────────────────────────────────────────────────────┐  │
│  │          Django REST Framework API Layer               │  │
│  │  - Authentication (Token-based)                        │  │
│  │  - Serialization & Validation                          │  │
│  │  - Filtering & Pagination                             │  │
│  │  - Auto Documentation (Swagger/ReDoc)                 │  │
│  └─────────────────────────────────────────────────────────┘  │
│                                                                 │
│  ┌──────────────────────────┬─────────────────────────────┐  │
│  │   PostgreSQL Primary DB  │   SQLite (for Dev/Testing) │  │
│  └──────────────────────────┴─────────────────────────────┘  │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

---

## 📋 Database Schema Overview

### Core Models

**Users Module:**
- `CustomUser` - Extended Django user with roles (Admin/Faculty/Student)

**Attendance Module:**
- `AttendanceSession` - Scheduled class sessions
- `Attendance` - Student attendance records per session
- `FaceEncoding` - Face recognition data storage
- `AttendanceAlert` - Low attendance alerts

**Food Order Module:**
- `MenuItem` - Food catalog
- `BreakTimeSlot` - Available ordering time slots
- `Order` - Customer orders
- `OrderItem` - Items within orders
- `DemandTracker` - Historical demand data

**Resources Module:**
- `Block` - Campus buildings/blocks
- `Classroom` - Individual classrooms with capacity & facilities
- `Course` - Course information with faculty assignment
- `Timetable` - Class scheduling
- `ResourceUtilization` - Daily utilization metrics
- `FacultyWorkload` - Faculty workload tracking

**Remedial Module:**
- `RemedialSession` - Makeup class sessions
- `RemedialCode` - Unique attendance codes (UUID-based)
- `RemedialAttendance` - Attendance via code redemption
- `RemedialsAlert` - Student alerts for remedial attendance

---

## 🧠 AI/ML Implementation Guide

### Face Recognition System
```python
from ai_module.views import FaceRecognitionEngine

# Initialize engine
engine = FaceRecognitionEngine(confidence_threshold=0.6)

# Generate face encoding from image
encoding = engine.generate_face_encoding('path/to/image.jpg')

# Recognize student
is_match, confidence = engine.recognize_face(encoding, student_id='uuid')
```

**Technology Stack:**
- OpenCV (placeholder - can use face_recognition library)
- NumPy for array operations
- 128-dimensional face vectors
- Euclidean distance similarity matching

### Demand Prediction System
```python
from ai_module.views import DemandPredictionEngine

# Initialize and train model
predictor = DemandPredictionEngine()
predictor.train_model()  # Uses 30 days of historical data

# Predict peak hours
demand = predictor.predict_peak_hours(slot_id=1, date_offset=1)

# Get all predictions for today
peak_hours = predictor.get_peak_hours_today()
```

**Algorithm:**
- Linear Regression (scikit-learn)
- Features: Day of week, Slot ID, Historical orders
- Target: Peak demand percentage (0-100)
- Training data: Last 30 days of DemandTracker records

---

## 🚀 Setup & Installation

### Prerequisites
- Python 3.10+
- PostgreSQL 12+ (or SQLite for development)
- pip & virtualenv
- Git

### Step 1: Clone & Setup Environment

```bash
# Clone repository
cd campus_system/smart-campus

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### Step 2: Configure Environment Variables

```bash
# Copy example .env file
cp .env.example .env

# Edit .env with your configuration
# For local development with SQLite:
USE_SQLITE=True
DEBUG=True
SECRET_KEY=your-secret-key-here

# For PostgreSQL:
USE_SQLITE=False
DB_ENGINE=django.db.backends.postgresql
DB_NAME=campus_system_db
DB_USER=postgres
DB_PASSWORD=your_password
DB_HOST=localhost
DB_PORT=5432
```

### Step 3: Database Setup

```bash
# Create migrations for all apps
python manage.py makemigrations

# Apply migrations
python manage.py migrate

# Create superuser (admin)
python manage.py createsuperuser

# Load sample data (optional)
python manage.py loaddata initial_data.json
```

### Step 4: Run Development Server

```bash
# Start development server
python manage.py runserver

# Access:
# - Main app: http://localhost:8000
# - Admin panel: http://localhost:8000/admin
# - API Docs: http://localhost:8000/api/docs/
```

---

## 🔌 API Endpoints

### Authentication
```
POST   /api/v1/auth/register/          - Register new user
POST   /api/v1/auth/login/             - Login and get token
GET    /api/v1/auth/profile/           - Get user profile
PUT    /api/v1/auth/profile/           - Update profile
POST   /api/v1/auth/change-password/   - Change password
POST   /api/v1/auth/logout/            - Logout
```

### Attendance
```
GET    /api/v1/attendance/sessions/    - List sessions
POST   /api/v1/attendance/sessions/    - Create session (faculty)
GET    /api/v1/attendance/records/     - Get attendance records
GET    /api/v1/attendance/alerts/      - Get alerts
```

### Food Ordering
```
GET    /api/v1/food-order/menu/        - Get menu items
GET    /api/v1/food-order/slots/       - Get time slots
POST   /api/v1/food-order/orders/      - Create order
GET    /api/v1/food-order/orders/      - Get orders
GET    /api/v1/food-order/demand/      - Get demand data
```

### Resources
```
GET    /api/v1/resources/blocks/       - Get blocks
GET    /api/v1/resources/classrooms/   - Get classrooms
GET    /api/v1/resources/courses/      - Get courses
GET    /api/v1/resources/timetable/    - Get timetable
GET    /api/v1/resources/workload/     - Get faculty workload
```

### Remedial
```
GET    /api/v1/remedial/sessions/      - List sessions
POST   /api/v1/remedial/sessions/      - Create session (faculty)
POST   /api/v1/remedial/sessions/{id}/mark_attendance/ - Mark attendance
GET    /api/v1/remedial/attendance/    - Get attendance records
```

**All API endpoints require authentication (Token or Session)**

---

## 🔐 User Roles & Permissions

### Student
- View personal attendance records
- Browse food menu and place orders
- Redeem remedial codes
- View remedial attendance
- Access resources information

### Faculty
- Create attendance sessions and mark attendance
- Create remedial sessions
- View analytics and insights
- Generate remedial codes

### Administrator
- Full system access
- User management
- View all modules
- System configuration
- Generate reports

---

## 📊 Key Views & Dashboards

### Faculty Dashboard
```
/attendance/faculty-dashboard/
├── Session Management
├── Quick Attendance Marking
├── Analytics & Reports
└── Recent Sessions
```

### Student Attendance
```
/attendance/my-attendance/
├── Attendance History
├── Total/Present/Absent Statistics
├── Course-wise attendance
└── Low Attendance Alerts
```

### Food Ordering Flow
```
/food-order/menu/           → Browse menu
/food-order/place-order/    → Select items & slot
/food-order/order-history/  → View past orders
/food-order/demand-analytics/ → View demand trends
```

### Resource Management
```
/resources/dashboard/       → Overall utilization
/resources/block/<id>/      → Block-specific details
/resources/faculty-workload/ → Faculty load distribution
/resources/analytics/       → Trends & insights
```

---

## 📝 Management Commands

```bash
# Create sample data
python manage.py create_sample_users

# Train AI models
python manage.py train_demand_model

# Generate attendance alerts
python manage.py generate_attendance_alerts

# Cleanup old data
python manage.py cleanup_old_records

# Export data
python manage.py export_attendance_report --format=csv
```

---

## 🧪 Testing

```bash
# Run all tests
python manage.py test

# Run specific app tests
python manage.py test attendance

# With coverage
pytest --cov=.
coverage report
```

---

## 📦 Deployment Guide

### Production Checklist
```
☐ Set DEBUG=False in settings
☐ Configure SECRET_KEY environment variable
☐ Setup PostgreSQL database
☐ Configure email backend (SendGrid/Gmail)
☐ Enable HTTPS/SSL
☐ Configure CORS origins
☐ Setup WhiteNoise for static files
☐ Configure logging to external service
☐ Setup database backups
☐ Deploy with Gunicorn/uWSGI
☐ Setup reverse proxy (Nginx)
☐ Configure error tracking (Sentry)
```

### Docker Support
```bash
# Build image
docker build -t campus-system .

# Run container
docker run -p 8000:8000 --env-file .env campus-system
```

### Heroku Deployment
```bash
# Login to Heroku
heroku login

# Create app
heroku create your-app-name

# Configure environment
heroku config:set SECRET_KEY=your-key
heroku config:set DEBUG=False

# Deploy
git push heroku main
```

---

## 🔄 Workflow Examples

### Example 1: Faculty Creates Attendance Session
```
1. Faculty logs in browser
2. Navigate to /attendance/create-session/
3. Fill course details (name, code, classroom, time)
4. Submit → Session created with UUID
5. View session → Get list of enrolled students
6. Mark attendance (one-click marking for each student)
7. System auto-detects absences
8. Attendance alerts generated for low attendance
```

### Example 2: Student Orders Food
```
1. Student logs in
2. Navigate to /food-order/menu/
3. Browse items (filter by category/vegetarian)
4. Add items to cart
5. Select break-time slot (system shows available capacity)
6. Choose payment method
7. AI predicts if slot is peak hour (based on historical demand)
8. Order confirmation
9. Order appears in kitchen system
10. Student receives notification when ready
```

### Example 3: Faculty Creates Remedial Post Low Attendance
```
1. System detects low attendance in a course
2. Generates RemedialsAlert for affected students
3. Faculty creates RemedialSession
4. System auto-generates 30 unique RemedialCodes
5. Faculty shares codes with students via email/SMS
6. Students enter code at /remedial/redeem-code/
7. Attendance automatically marked when code redeemed
8. Code becomes inactive after redemial session ends
```

---

## 🎓 Use Cases & Scenarios

### Use Case 1: Automated Absentee Detection
```
Trigger: Attendance session ended
Flow:
  1. System auto-calculates no-shows
  2. AttendanceAlert created for each absent student
  3. Email/SMS notification sent
  4. Low attendance dashboard updated
  5. Faculty can appeal/excuse absence
Result: 100% coverage of attendance tracking
```

### Use Case 2: Peak Hour Prediction
```
Trigger: Each morning at 8 AM
Flow:
  1. DemandPredictionEngine.train_model()
  2. Predict demand for all break slots
  3. Update DemandTracker
  4. API alerts students of peak hours
  5. Food stall can prepare accordingly
Result: Reduced waiting time, optimal resource allocation
```

### Use Case 3: Classroom Capacity Optimization
```
Trigger: Start of day
Flow:
  1. Calculate ClassroomUtilization %
  2. Identify underutilized classrooms
  3. Generate SmartInsights
  4. API recommended using smaller rooms for small classes
  5. Schedule adjustment recommendations
Result: Space savings, energy efficiency
```

---

## 📚 Code Examples

### Creating Attendance with Face Recognition
```python
from attendance.models import AttendanceSession, Attendance
from ai_module.views import FaceRecognitionEngine

# Create session
session = AttendanceSession.objects.create(
    faculty=faculty_user,
    course_name='Python Programming',
    session_date=timezone.now().date(),
    start_time='09:00',
    end_time='10:30',
    classroom='A1-201'
)

# Mark attendance using face recognition
engine = FaceRecognitionEngine()
encoding = engine.generate_face_encoding('student_photo.jpg')
is_match, confidence = engine.recognize_face(encoding, student_id)

if is_match:
    Attendance.objects.create(
        session=session,
        student=student,
        status='PRESENT',
        marked_by=faculty_user,
        face_recognized=True
    )
```

### Querying Food Orders with Demand Prediction
```python
from food_order.models import Order, DemandTracker
from django.utils import timezone

# Get today's orders
today = timezone.now().date()
orders = Order.objects.filter(order_date=today, status='COMPLETED')
total_revenue = orders.aggregate(Sum('total_amount'))

# Predict tomorrow's demand
predictor = DemandPredictionEngine()
tomorrow_peak = predictor.predict_peak_hours(slot_id=2, date_offset=1)

# Alert if peak demand expected
if tomorrow_peak > 80:
    notify_kitchen("High demand expected tomorrow")
```

---

## 🐛 Logging & Debugging

### View Logs
```bash
# Development logs (console)
tail -f logs/campus_system.log

# Security logs
tail -f logs/security.log

# Django debug toolbar
DEBUG=True
INSTALLED_APPS += ['debug_toolbar']
MIDDLEWARE += ['debug_toolbar.middleware.DebugToolbarMiddleware']
```

### Debug Mode
```python
# In settings.py
if DEBUG:
    LOGGING = {...}  # Verbose logging
    EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'
    TIME_ZONE = 'Asia/Kolkata'
```

---

## 🚨 Error Handling & Validation

### Custom Exception Handlers
- `IntegrityError` - Duplicate entries handled gracefully
- `PermissionDenied` - Role-based access control
- `ValidationError` - Field-level validation in forms/serializers
- `404 Not Found` - Missing records

### Email Notifications
- Welcome email on user registration
- Attendance alerts for absentees
- Remedial session invitations
- Order confirmation & status updates

---

## 📈 Performance Optimization

### Implemented
- Database indexing on frequently queried fields
- Pagination (20 records per page)
- Select_related/Prefetch_related for joins
- Local memory cache for AI models
- Static file compression

### Recommendations
- Use Redis for session caching
- Enable database query optimization
- Implement APScheduler for async tasks
- Use CDN for static files in production

---

## 🤝 Contributing

1. Create feature branch: `git checkout -b feature/xyz`
2. Commit changes: `git commit -m "Add feature XYZ"`
3. Push to branch: `git push origin feature/xyz`
4. Open Pull Request with description

---

## 📋 Future Enhancements

- [ ] Mobile app (React Native)
- [ ] Biometric attendance system
- [ ] Chatbot for student queries
- [ ] RFID-based food ordering
- [ ] Blockchain for credential verification
- [ ] Advanced analytics (ML clustering)
- [ ] Multi-campus support
- [ ] Real-time notifications (WebSockets)
- [ ] Payment gateway integration
- [ ] QR-based attendance

---

## 📞 Support & Contact

- **Issues:** GitHub Issues
- **Docs:** [Full API Documentation](http://localhost:8000/api/docs/)
- **Email:** support@campussystem.com

---

## 📄 License

This project is licensed under the MIT License - see [LICENSE](LICENSE) file for details.

---

## ✨ Credits

**Development Team:**
- Backend: Django, DRF
- Frontend: Bootstrap 5, Chart.js
- AI/ML: scikit-learn, OpenCV
- Database: PostgreSQL, SQLite

**Technologies:**
- Python 3.10+
- Django 4.2
- REST Framework 3.14
- Bootstrap 5.3

---

**Last Updated:** February 21, 2026  
**Version:** 1.0.0 Production Release
