# API Documentation
# Smart AI-Enabled LPU Campus Management System

## Base URL
```
Development: http://localhost:8000/api/v1/
Production: https://your-domain.com/api/v1/
```

## Authentication

All endpoints (except login & register) require authentication.

### Token-Based Authentication
```bash
# Get token
curl -X POST http://localhost:8000/api/v1/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"email": "user@example.com", "password": "password"}'

# Response
{
  "token": "abc123def456...",
  "user": {
    "id": "uuid",
    "email": "user@example.com",
    "first_name": "John",
    "last_name": "Doe",
    "user_type": "STUDENT"
  }
}

# Use token in requests
curl -H "Authorization: Token abc123def456..." \
  http://localhost:8000/api/v1/auth/profile/
```

### Header Format
```
Authorization: Token <your-token-here>
```

---

## Authentication Endpoints

### Register User
```
POST /auth/register/
Content-Type: application/json

{
  "email": "john@example.com",
  "password": "StrongPass@123",
  "password_confirm": "StrongPass@123",
  "first_name": "John",
  "last_name": "Doe",
  "user_type": "STUDENT"  # or FACULTY
}

Response (201):
{
  "message": "User registered successfully",
  "user": {
    "id": "uuid",
    "email": "john@example.com",
    "first_name": "John",
    "last_name": "Doe"
  }
}
```

### Login
```
POST /auth/login/
Content-Type: application/json

{
  "email": "john@example.com",
  "password": "StrongPass@123"
}

Response (200):
{
  "token": "abc123...",
  "user": {
    "id": "uuid",
    "email": "john@example.com",
    "first_name": "John",
    "user_type": "STUDENT"
  }
}
```

### Get Profile
```
GET /auth/profile/
Authorization: Token <token>

Response (200):
{
  "id": "uuid",
  "email": "john@example.com",
  "first_name": "John",
  "last_name": "Doe",
  "user_type": "STUDENT",
  "phone_number": "9876543210",
  "enrollment_number": "E001234",
  "branch": "CSE",
  "is_active": true,
  "date_joined": "2026-02-21T10:00:00Z"
}
```

### Update Profile
```
PUT /auth/profile/
Authorization: Token <token>
Content-Type: application/json

{
  "first_name": "John",
  "last_name": "Doe",
  "phone_number": "9876543210",
  "enrollment_number": "E001234"
}

Response (200):
{
  "id": "uuid",
  "email": "john@example.com",
  "first_name": "John",
  ...
}
```

### Change Password
```
POST /auth/change-password/
Authorization: Token <token>
Content-Type: application/json

{
  "old_password": "OldPass@123",
  "new_password": "NewPass@456"
}

Response (200):
{
  "message": "Password changed successfully"
}
```

### Logout
```
POST /auth/logout/
Authorization: Token <token>

Response (200):
{
  "message": "Logged out successfully"
}
```

---

## Attendance Endpoints

### List Attendance Sessions
```
GET /attendance/sessions/?course_id=uuid&date=2026-02-21&status=ONGOING
Authorization: Token <token>

Response (200):
{
  "count": 5,
  "next": "http://api.example.com/attendance/sessions/?page=2",
  "previous": null,
  "results": [
    {
      "id": "uuid",
      "faculty_name": "Dr. Smith",
      "course_name": "Python Programming",
      "course_code": "CS101",
      "classroom": "A1-201",
      "session_date": "2026-02-21",
      "start_time": "09:00",
      "end_time": "10:30",
      "status": "ONGOING",
      "total_students": 50,
      "present_count": 45
    }
  ]
}
```

### Create Attendance Session (Faculty Only)
```
POST /attendance/sessions/
Authorization: Token <token>
Content-Type: application/json

{
  "course_id": "uuid",
  "classroom": "A1-201",
  "start_time": "09:00",
  "end_time": "10:30"
}

Response (201):
{
  "id": "uuid",
  "message": "Session created successfully",
  "session_code": "ABC123XYZ"
}
```

### Mark Attendance
```
POST /attendance/mark-attendance/
Authorization: Token <token>
Content-Type: application/json

{
  "session_id": "uuid",
  "student_id": "uuid",
  "status": "PRESENT"  # or ABSENT, LATE, EXCUSED
}

Response (201):
{
  "id": "uuid",
  "session": "uuid",
  "student": "uuid",
  "status": "PRESENT",
  "marked_at": "2026-02-21T09:05:00Z"
}
```

### Get Student Attendance Records
```
GET /attendance/records/?student_id=uuid&course_id=uuid&date_from=2026-01-01&date_to=2026-02-28
Authorization: Token <token>

Response (200):
{
  "count": 15,
  "results": [
    {
      "id": "uuid",
      "session": {
        "id": "uuid",
        "course_name": "Python Programming",
        "session_date": "2026-02-21"
      },
      "student_name": "John Doe",
      "status": "PRESENT",
      "marked_at": "2026-02-21T09:05:00Z"
    }
  ]
}
```

### Get Attendance Analytics
```
GET /attendance/analytics/?course_id=uuid
Authorization: Token <token>

Response (200):
{
  "course": "Python Programming",
  "total_sessions": 24,
  "attendance_rate": 85.5,
  "present": 614,
  "absent": 106,
  "late": 12,
  "excused": 8,
  "by_student": [
    {
      "student_name": "John Doe",
      "enrollment": "E001234",
      "attendance_rate": 90.0,
      "sessions_present": 21,
      "sessions_absent": 2,
      "at_risk": false
    }
  ]
}
```

### List Attendance Alerts
```
GET /attendance/alerts/?student_id=uuid&alert_type=WARNING
Authorization: Token <token>

Response (200):
{
  "results": [
    {
      "id": "uuid",
      "student": "John Doe",
      "course": "Python Programming",
      "alert_type": "WARNING",  # or CRITICAL, DEBARRED
      "attendance_rate": 65.0,
      "message": "Attendance is below 75%. Attend more classes.",
      "created_at": "2026-02-20T16:00:00Z"
    }
  ]
}
```

---

## Food Order Endpoints

### Get Menu Items
```
GET /food-order/menu/?category=VEGETARIAN&search=paneer
Authorization: Token <token>

Response (200):
{
  "count": 5,
  "results": [
    {
      "id": "uuid",
      "name": "Paneer Tikka",
      "description": "Grilled paneer cubes...",
      "category": "CURRY",
      "price": 120,
      "original_price": 150,
      "is_vegetarian": true,
      "image": "http://...",
      "available": true
    }
  ]
}
```

### Get Break Time Slots
```
GET /food-order/slots/?date=2026-02-21
Authorization: Token <token>

Response (200):
{
  "results": [
    {
      "id": "uuid",
      "name": "Morning Break",
      "start_time": "10:00",
      "end_time": "10:30",
      "total_capacity": 50,
      "current_orders": 45,
      "available_seats": 5,
      "is_peak_hour": true,
      "peak_percentage": 90
    }
  ]
}
```

### Create Order
```
POST /food-order/orders/
Authorization: Token <token>
Content-Type: application/json

{
  "slot_id": "uuid",
  "items": [
    {"menu_item_id": "uuid", "quantity": 1},
    {"menu_item_id": "uuid2", "quantity": 2}
  ],
  "special_requests": "No onions, extra spice"
}

Response (201):
{
  "id": "uuid",
  "order_number": "ORD-20260221-001",
  "status": "PLACED",
  "slot": "Morning Break",
  "items": [
    {"name": "Paneer Tikka", "quantity": 1, "price": 120}
  ],
  "subtotal": 240,
  "tax": 12,
  "total": 252,
  "created_at": "2026-02-21T09:00:00Z"
}
```

### Get Order History
```
GET /food-order/orders/?status=COMPLETED&date=2026-02-21
Authorization: Token <token>

Response (200):
{
  "count": 10,
  "results": [
    {
      "id": "uuid",
      "order_number": "ORD-20260221-001",
      "status": "COMPLETED",
      "slot": "Morning Break",
      "total": 252,
      "created_at": "2026-02-21T09:00:00Z",
      "ready_at": "2026-02-21T10:05:00Z"
    }
  ]
}
```

### Get Demand Analytics
```
GET /food-order/demand/?time_range=7days
Authorization: Token <token>

Response (200):
{
  "peak_hours": [
    {
      "slot": "Morning Break",
      "order_count": 180,
      "average_items": 2.3,
      "peak_percentage": 95
    }
  ],
  "popular_items": [
    {
      "item": "Paneer Tikka",
      "orders": 125,
      "percentage": 23.5
    }
  ],
  "trend": "increasing"
}
```

---

## Campus Resources Endpoints

### List Blocks
```
GET /resources/blocks/?name=Block+A
Authorization: Token <token>

Response (200):
{
  "count": 12,
  "results": [
    {
      "id": "uuid",
      "name": "Block A",
      "type": "ACADEMIC",
      "total_classrooms": 45,
      "total_capacity": 2250,
      "current_utilization": 78,
      "peak_hours": "10:00-12:00"
    }
  ]
}
```

### Get Block Details
```
GET /resources/blocks/{id}/
Authorization: Token <token>

Response (200):
{
  "id": "uuid",
  "name": "Block A",
  "classrooms": [
    {
      "id": "uuid",
      "number": "A1-201",
      "capacity": 50,
      "facilities": ["PROJECTOR", "AC", "WIFI"],
      "current_occupancy": 45,
      "utilization_percentage": 90
    }
  ],
  "utilization_chart": "..."
}
```

### List Classrooms
```
GET /resources/classrooms/?block_id=uuid&capacity_min=40&capacity_max=60&has_projector=true
Authorization: Token <token>

Response (200):
{
  "count": 125,
  "results": [
    {
      "id": "uuid",
      "block": "Block A",
      "number": "A1-201",
      "capacity": 50,
      "facilities": ["PROJECTOR", "AC", "WIFI"],
      "utilization": 90,
      "status": "OCCUPIED",
      "current_class": "Python Programming"
    }
  ]
}
```

### Get Faculty Workload
```
GET /resources/faculty-workload/?department=CSE
Authorization: Token <token>

Response (200):
{
  "results": [
    {
      "faculty_id": "uuid",
      "name": "Dr. Smith",
      "courses_assigned": 5,
      "max_courses": 4.5,
      "workload_percentage": 111,
      "status": "OVERLOADED",  # or NORMAL, UNDERLOADED
      "courses": [
        {"code": "CS101", "title": "Python Programming", "credits": 3}
      ]
    }
  ]
}
```

### Get Classroom Schedule
```
GET /resources/timetable/?classroom_id=uuid&date=2026-02-21
Authorization: Token <token>

Response (200):
{
  "results": [
    {
      "id": "uuid",
      "classroom": "A1-201",
      "course": "Python Programming",
      "faculty": "Dr. Smith",
      "start_time": "09:00",
      "end_time": "10:30",
      "day": "MONDAY",
      "enrolled_students": 45
    }
  ]
}
```

---

## Remedial Endpoints

### List Remedial Sessions
```
GET /remedial/sessions/?faculty_id=uuid&status=SCHEDULED
Authorization: Token <token>

Response (200):
{
  "count": 5,
  "results": [
    {
      "id": "uuid",
      "course": "Python Programming",
      "faculty": "Dr. Smith",
      "session_date": "2026-02-22",
      "start_time": "14:00",
      "end_time": "15:30",
      "classroom": "A1-201",
      "capacity": 30,
      "registered_students": 25,
      "status": "SCHEDULED"
    }
  ]
}
```

### Create Remedial Session (Faculty Only)
```
POST /remedial/sessions/
Authorization: Token <token>
Content-Type: application/json

{
  "course_id": "uuid",
  "classroom": "A1-201",
  "session_date": "2026-02-22",
  "start_time": "14:00",
  "end_time": "15:30",
  "description": "Make-up class for Chapter 3-4",
  "targeted_students": ["uuid1", "uuid2"]
}

Response (201):
{
  "id": "uuid",
  "message": "Remedial session created",
  "codes_generated": 30,
  "codes_sample": ["ABC123XY", "DEF456KL"]
}
```

### Redeem Remedial Code
```
POST /remedial/redeem-code/
Authorization: Token <token>
Content-Type: application/json

{
  "code": "ABC123XY"
}

Response (201):
{
  "message": "Code redeemed successfully",
  "session": {
    "id": "uuid",
    "course": "Python Programming",
    "session_date": "2026-02-22"
  },
  "attendance": {
    "id": "uuid",
    "status": "MARKED",
    "timestamp": "2026-02-22T14:05:00Z"
  }
}
```

### Get Remedial Attendance
```
GET /remedial/attendance/?student_id=uuid&session_id=uuid
Authorization: Token <token>

Response (200):
{
  "results": [
    {
      "id": "uuid",
      "session": "Python Programming Remedial",
      "status": "MARKED",
      "attendance_date": "2026-02-22",
      "attendance_time": "14:05:00"
    }
  ]
}
```

---

## Error Responses

### 400 Bad Request
```json
{
  "error": "Bad Request",
  "detail": "Invalid field value",
  "fields": {
    "email": ["Enter a valid email address"]
  }
}
```

### 401 Unauthorized
```json
{
  "error": "Unauthorized",
  "detail": "Invalid token or token expired"
}
```

### 403 Forbidden
```json
{
  "error": "Forbidden",
  "detail": "You don't have permission to access this resource"
}
```

### 404 Not Found
```json
{
  "error": "Not Found",
  "detail": "Resource not found"
}
```

### 500 Internal Server Error
```json
{
  "error": "Internal Server Error",
  "detail": "Something went wrong on the server"
}
```

---

## Pagination

All list endpoints support pagination:

```
GET /api/v1/attendance/sessions/?page=1&page_size=20

Response:
{
  "count": 100,
  "next": "http://api.example.com/attendance/sessions/?page=2",
  "previous": null,
  "results": [...]
}
```

---

## Filtering & Searching

Most endpoints support filtering and searching:

```
GET /api/v1/food-order/menu/?category=VEGETARIAN&search=paneer&available=true
GET /api/v1/attendance/sessions/?date=2026-02-21&status=ONGOING
GET /api/v1/resources/classrooms/?block_id=uuid&capacity_min=40&capacity_max=60
```

---

## Rate Limiting

API requests are rate-limited:
- Authenticated users: 1000 requests/hour
- Unauthenticated users: 100 requests/hour

Response headers:
```
X-RateLimit-Limit: 1000
X-RateLimit-Remaining: 999
X-RateLimit-Reset: 1613996400
```

---

## Testing API with cURL

```bash
# Register
curl -X POST http://localhost:8000/api/v1/auth/register/ \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "password": "Test@1234",
    "password_confirm": "Test@1234",
    "first_name": "Test",
    "user_type": "STUDENT"
  }'

# Login
curl -X POST http://localhost:8000/api/v1/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "password": "Test@1234"
  }'

# Get profile with token
curl http://localhost:8000/api/v1/auth/profile/ \
  -H "Authorization: Token your-token-here"
```

---

## Testing API with Python

```python
import requests

BASE_URL = "http://localhost:8000/api/v1"

# Register
response = requests.post(f"{BASE_URL}/auth/register/", json={
    "email": "test@example.com",
    "password": "Test@1234",
    "password_confirm": "Test@1234",
    "first_name": "Test",
    "user_type": "STUDENT"
})

# Login
login_response = requests.post(f"{BASE_URL}/auth/login/", json={
    "email": "test@example.com",
    "password": "Test@1234"
})
token = login_response.json()["token"]

# Authenticated request
headers = {"Authorization": f"Token {token}"}
profile = requests.get(f"{BASE_URL}/auth/profile/", headers=headers)
print(profile.json())
```

---

**Last Updated:** February 21, 2026
**API Version:** v1
**Status:** Production Ready
