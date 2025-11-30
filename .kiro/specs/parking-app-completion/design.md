# Design Document

## Overview

This design document outlines the architecture and implementation approach for completing the Vehicle Parking App V2. The application follows a client-server architecture with Flask REST API backend, VueJS frontend, SQLite database, Redis for caching and message brokering, and Celery for asynchronous task processing.

The existing codebase has implemented core functionality including user authentication, parking lot CRUD operations, reservation management, and basic UI components. This design focuses on completing the missing features: enhanced validation, caching, scheduled jobs, data export, analytics charts, and improved user experience.

## Architecture

### System Architecture

The application follows a layered architecture:

```
┌─────────────────────────────────────────┐
│         VueJS Frontend (SPA)            │
│  - Vue Router for navigation            │
│  - Axios for API calls                  │
│  - Bootstrap for styling               │
│  - Chart.js for visualizations         │
└─────────────────┬───────────────────────┘
                  │ HTTP/REST API
┌─────────────────▼───────────────────────┐
│         Flask Backend API               │
│  - JWT Authentication                   │
│  - Blueprint-based routing              │
│  - SQLAlchemy ORM                       │
│  - Redis caching layer                  │
└─────────────────┬───────────────────────┘
                  │
        ┌─────────┴─────────┐
        │                   │
┌───────▼────────┐  ┌──────▼──────┐
│  SQLite DB     │  │   Redis     │
│  - Users       │  │  - Cache    │
│  - Lots        │  │  - Broker   │
│  - Spots       │  └──────┬──────┘
│  - Reservations│         │
└────────────────┘         │
                  ┌────────▼────────┐
                  │  Celery Worker  │
                  │  - Daily remind │
                  │  - Monthly rpt  │
                  │  - CSV export   │
                  └─────────────────┘
```

### Technology Stack

- **Backend**: Flask 3.0, Flask-SQLAlchemy, Flask-JWT-Extended
- **Frontend**: VueJS 3 (CDN), Vue Router, Axios
- **Database**: SQLite
- **Cache/Broker**: Redis
- **Task Queue**: Celery with Celery Beat
- **Styling**: Bootstrap 5
- **Charts**: Chart.js
- **Email**: SMTP (smtplib) or webhook integration

## Components and Interfaces

### Backend Components

#### 1. Enhanced Database Initialization (`init_db.py`)

**Purpose**: Create database schema and seed initial data including admin user

**Interface**:
```python
def init_db():
    """Initialize database with tables and admin user"""
    pass

def create_admin_user():
    """Create default admin if not exists"""
    pass

def create_sample_data():
    """Optional: Create sample parking lots for testing"""
    pass
```

**Responsibilities**:
- Create all database tables using SQLAlchemy models
- Check for existing admin user before creation
- Create admin with username='admin', password='admin123', role='admin'
- Optionally seed sample parking lots
- Print success messages with credentials

#### 2. Caching Decorator (`utils/cache.py`)

**Purpose**: Provide Redis-based caching for API responses

**Interface**:
```python
def cache_response(timeout=300, key_prefix=None):
    """Decorator to cache API responses in Redis"""
    pass

def invalidate_cache(pattern):
    """Invalidate cache entries matching pattern"""
    pass

def get_cache_key(request):
    """Generate cache key from request"""
    pass
```

**Responsibilities**:
- Cache GET request responses with configurable TTL
- Generate unique cache keys based on endpoint and query params
- Invalidate cache on data mutations (POST, PUT, DELETE)
- Handle cache misses gracefully

#### 3. Celery Tasks (`tasks/tasks.py`)

**Purpose**: Execute background jobs for reminders, reports, and exports

**Interface**:
```python
@celery.task
def send_daily_reminders():
    """Send reminders to inactive users"""
    pass

@celery.task
def generate_monthly_reports():
    """Generate and email monthly activity reports"""
    pass

@celery.task
def export_user_history_csv(user_id):
    """Export user's reservation history to CSV"""
    pass

def send_email(to, subject, body, html=False):
    """Send email via SMTP or webhook"""
    pass
```

**Responsibilities**:
- Query users who haven't booked in 24+ hours
- Generate HTML/PDF monthly reports with statistics
- Create CSV files with reservation history
- Send notifications via email or webhook
- Log task execution and errors

#### 4. Celery Configuration (`celery_worker.py`)

**Purpose**: Configure Celery worker and beat scheduler

**Interface**:
```python
def make_celery(app):
    """Create Celery instance with Flask app context"""
    pass

# Beat schedule configuration
celery.conf.beat_schedule = {
    'daily-reminders': {...},
    'monthly-reports': {...}
}
```

**Responsibilities**:
- Initialize Celery with Redis broker
- Configure beat schedule for periodic tasks
- Provide Flask app context to tasks
- Set up task routing and retry policies

#### 5. Analytics API Endpoints (`routes/analytics.py`)

**Purpose**: Provide data for Chart.js visualizations

**Interface**:
```python
@analytics_bp.route('/admin/charts', methods=['GET'])
@jwt_required()
def get_admin_charts():
    """Return chart data for admin dashboard"""
    pass

@analytics_bp.route('/user/charts', methods=['GET'])
@jwt_required()
def get_user_charts():
    """Return chart data for user dashboard"""
    pass
```

**Responsibilities**:
- Aggregate parking lot statistics
- Calculate occupancy rates over time
- Compute user-specific metrics (frequency, spending, favorite lots)
- Return data in Chart.js compatible format

#### 6. Enhanced Validation Middleware

**Purpose**: Validate all API requests before processing

**Interface**:
```python
def validate_request(schema):
    """Decorator to validate request data against schema"""
    pass

def validate_parking_lot_data(data):
    """Validate parking lot creation/update data"""
    pass

def validate_reservation_data(data):
    """Validate reservation data"""
    pass
```

**Responsibilities**:
- Check required fields presence
- Validate data types and formats
- Enforce business rules (e.g., positive prices, valid pin codes)
- Return descriptive error messages

### Frontend Components

#### 1. Chart Components

**AdminCharts.vue**:
- Displays parking lot distribution chart (bar chart)
- Shows occupancy trends over time (line chart)
- Renders reservation statistics (pie chart)

**UserCharts.vue**:
- Shows user's monthly booking frequency (bar chart)
- Displays spending over time (line chart)
- Renders favorite parking lots (doughnut chart)

#### 2. Enhanced Dashboard Components

**AdminDashboard.vue** (enhancements):
- Add charts section below statistics cards
- Enhance parking spots table with occupied vehicle details
- Add real-time status indicators

**UserDashboard.vue** (enhancements):
- Add charts section for personal analytics
- Improve export functionality with status tracking
- Add loading states and better error handling

#### 3. Validation Components

**Form Validation**:
- HTML5 validation attributes (required, type, pattern)
- Custom validation messages
- Visual feedback for invalid fields
- Prevent submission until valid

## Data Models

### Existing Models (No Changes Required)

The existing models are well-designed and cover all requirements:

- **User**: id, username, email, password_hash, role, created_at
- **ParkingLot**: id, name, prime_location_name, address, pin_code, price_per_hour, number_of_spots, created_at
- **ParkingSpot**: id, lot_id, spot_number, status
- **Reservation**: id, spot_id, user_id, parking_timestamp, leaving_timestamp, parking_cost, status

### Additional Data Structures

#### Cache Keys Structure

```
cache:parking_lots:all -> List of all parking lots
cache:parking_lots:{id} -> Individual parking lot
cache:available_spots:{lot_id} -> Available spot count
cache:admin:stats -> Admin dashboard statistics
cache:user:{user_id}:stats -> User statistics
```

#### CSV Export Format

```csv
ID,Lot Name,Spot Number,Parked At,Left At,Cost,Status
1,Downtown Parking,5,2024-01-15 10:30:00,2024-01-15 14:30:00,20.00,completed
2,Airport Parking,12,2024-01-16 08:00:00,,0.00,active
```

#### Monthly Report Data Structure

```python
{
    'user': {
        'username': str,
        'email': str
    },
    'period': {
        'month': str,
        'year': int
    },
    'statistics': {
        'total_bookings': int,
        'total_spent': float,
        'total_hours': float,
        'most_used_lot': str,
        'average_cost_per_booking': float
    },
    'reservations': [...]  # List of reservations for detail
}
```

## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system-essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

### Property 1: Admin uniqueness on initialization

*For any* database initialization, creating the admin user should result in exactly one admin user existing in the system, regardless of how many times initialization is run.

**Validates: Requirements 1.1, 1.3**

### Property 2: Parking lot deletion safety

*For any* parking lot, deletion should succeed if and only if all parking spots in that lot have status 'A' (Available).

**Validates: Requirements 2.1, 2.2**

### Property 3: Spot count consistency

*For any* parking lot with N spots, the number of ParkingSpot records with that lot_id should equal N after any create or update operation.

**Validates: Requirements 2.4, 2.5**

### Property 4: Spot number decrease validation

*For any* parking lot update that decreases the number of spots, all spots with spot_number greater than the new count must have status 'A'.

**Validates: Requirements 2.3**

### Property 5: Occupied spot details completeness

*For any* parking spot with status 'O', there should exist an active reservation linking that spot to a user, and the API should return both username and parking_timestamp.

**Validates: Requirements 3.2, 3.3**

### Property 6: Cache invalidation on mutation

*For any* data modification operation (create, update, delete) on parking lots or reservations, all related cache entries should be invalidated immediately.

**Validates: Requirements 9.3, 9.5**

### Property 7: Daily reminder eligibility

*For any* user, they should receive a daily reminder if and only if their most recent reservation's parking_timestamp is more than 24 hours before the current time, or they have no reservations.

**Validates: Requirements 6.1**

### Property 8: Monthly report completeness

*For any* user's monthly report, the total_spent should equal the sum of parking_cost for all completed reservations in that month.

**Validates: Requirements 7.2, 7.3**

### Property 9: CSV export completeness

*For any* user's CSV export, the number of rows (excluding header) should equal the total number of reservations for that user.

**Validates: Requirements 8.2, 8.3**

### Property 10: Cache expiry consistency

*For any* cached data, reading the cache after the TTL has expired should return None/null, forcing a fresh database query.

**Validates: Requirements 9.2**

### Property 11: Async task notification

*For any* CSV export task, when the task completes successfully, a notification should be sent to the user.

**Validates: Requirements 8.5**

### Property 12: Required field validation

*For any* API request with missing required fields, the response status code should be 400 and the response body should contain a descriptive error message.

**Validates: Requirements 13.1**

### Property 13: Chart data accuracy

*For any* admin chart showing total spots per lot, the sum of all bar values should equal the total number of ParkingSpot records in the database.

**Validates: Requirements 4.1**

### Property 14: User chart filtering

*For any* user's personal charts, all data points should be derived exclusively from reservations where user_id matches the authenticated user.

**Validates: Requirements 5.5**

### Property 15: Responsive layout adaptation

*For any* viewport width less than 768px (mobile breakpoint), navigation should display as a collapsible menu and tables should use card layouts.

**Validates: Requirements 14.2, 14.3**

## Error Handling

### API Error Response Format

All API errors should follow a consistent format:

```json
{
    "message": "Human-readable error description",
    "error_code": "SPECIFIC_ERROR_CODE",
    "details": {
        "field": "field_name",
        "reason": "specific validation failure"
    }
}
```

### Error Categories

1. **Validation Errors (400)**:
   - Missing required fields
   - Invalid data types
   - Business rule violations

2. **Authentication Errors (401)**:
   - Invalid credentials
   - Expired tokens
   - Missing authentication

3. **Authorization Errors (403)**:
   - Insufficient permissions
   - Role-based access denial

4. **Not Found Errors (404)**:
   - Resource doesn't exist
   - Invalid IDs

5. **Conflict Errors (409)**:
   - Cannot delete occupied parking lot
   - Cannot decrease spots with occupied spots

6. **Server Errors (500)**:
   - Database connection failures
   - Redis connection failures
   - Unexpected exceptions

### Celery Task Error Handling

- Tasks should catch exceptions and log them
- Failed tasks should retry up to 3 times with exponential backoff
- Critical failures should send admin notifications
- Task status should be trackable via Celery result backend

### Frontend Error Handling

- Display user-friendly error messages
- Show loading states during async operations
- Provide retry mechanisms for failed requests
- Log errors to console for debugging

## Testing Strategy

### Unit Testing

Unit tests will verify specific functionality and edge cases:

**Backend Unit Tests**:
- Test admin user creation logic
- Test parking lot validation functions
- Test cache key generation
- Test cost calculation in reservations
- Test email/notification formatting
- Test CSV generation logic

**Frontend Unit Tests** (optional):
- Test form validation logic
- Test chart data transformation
- Test API error handling

### Property-Based Testing

Property-based tests will verify universal correctness properties using **Hypothesis** (Python PBT library):

**Configuration**:
- Each property test should run minimum 100 iterations
- Use Hypothesis strategies to generate random test data
- Tag each test with the property number from design doc

**Test Implementation Requirements**:
- Each correctness property MUST be implemented as a SINGLE property-based test
- Tests MUST be tagged with: `# Feature: parking-app-completion, Property {N}: {property_text}`
- Tests should generate random valid inputs (users, parking lots, reservations)
- Tests should verify the property holds across all generated inputs

**Example Property Test Structure**:
```python
from hypothesis import given, strategies as st

# Feature: parking-app-completion, Property 1: Admin uniqueness on initialization
@given(st.integers(min_value=1, max_value=10))
def test_admin_uniqueness_on_multiple_inits(num_inits):
    """For any number of init_db calls, only one admin should exist"""
    # Setup: Clear database
    # Execute: Call init_db() num_inits times
    # Assert: User.query.filter_by(role='admin').count() == 1
    pass
```

**Property Tests to Implement**:
1. Admin uniqueness (Property 1)
2. Parking lot deletion safety (Property 2)
3. Spot count consistency (Property 3)
4. Cache invalidation (Property 6)
5. Daily reminder eligibility (Property 7)
6. Monthly report completeness (Property 8)
7. CSV export completeness (Property 9)
8. Required field validation (Property 12)

### Integration Testing

Integration tests will verify component interactions:

- Test full reservation flow (book → park → release)
- Test admin dashboard data aggregation
- Test cache hit/miss scenarios
- Test Celery task execution end-to-end
- Test authentication and authorization flows

### Manual Testing Checklist

- Verify responsive design on mobile devices
- Test all user workflows in browser
- Verify email/notification delivery
- Test CSV download functionality
- Verify charts render correctly with real data

## Implementation Notes

### Caching Strategy

**What to Cache**:
- Parking lots list (TTL: 5 minutes)
- Available spots count per lot (TTL: 1 minute)
- Admin dashboard stats (TTL: 2 minutes)
- User statistics (TTL: 5 minutes)

**Cache Invalidation Triggers**:
- Parking lot created/updated/deleted → Invalidate `cache:parking_lots:*`
- Reservation created/released → Invalidate `cache:available_spots:*` and `cache:*:stats`
- User registers → Invalidate `cache:admin:stats`

### Celery Beat Schedule

```python
from celery.schedules import crontab

beat_schedule = {
    'send-daily-reminders': {
        'task': 'tasks.send_daily_reminders',
        'schedule': crontab(hour=18, minute=0),  # 6 PM daily
    },
    'generate-monthly-reports': {
        'task': 'tasks.generate_monthly_reports',
        'schedule': crontab(day_of_month=1, hour=9, minute=0),  # 1st of month, 9 AM
    },
}
```

### Email Configuration

For local development, use console output or file-based email backend. For production:

```python
SMTP_SERVER = 'smtp.gmail.com'
SMTP_PORT = 587
SMTP_USERNAME = os.environ.get('SMTP_USERNAME')
SMTP_PASSWORD = os.environ.get('SMTP_PASSWORD')
```

Alternatively, use webhook for notifications (Google Chat, Slack, etc.).

### Chart.js Integration

**Admin Charts**:
1. **Spots per Lot** (Bar Chart): X-axis = lot names, Y-axis = number of spots
2. **Occupancy Rate** (Line Chart): X-axis = time periods, Y-axis = percentage occupied
3. **Reservation Status** (Pie Chart): Segments = active, completed, cancelled

**User Charts**:
1. **Monthly Bookings** (Bar Chart): X-axis = months, Y-axis = booking count
2. **Spending Over Time** (Line Chart): X-axis = months, Y-axis = total spent
3. **Favorite Lots** (Doughnut Chart): Segments = parking lots by usage frequency

### Security Considerations

- Never expose admin password in logs or responses
- Validate all user inputs on backend
- Use parameterized queries (SQLAlchemy handles this)
- Implement rate limiting on authentication endpoints
- Sanitize data before rendering in HTML reports
- Use HTTPS in production
- Store sensitive config in environment variables

### Performance Optimization

- Use database indexes on foreign keys and frequently queried fields
- Implement pagination for large result sets
- Use Redis connection pooling
- Minimize database queries in loops (use joins)
- Lazy load chart data only when dashboard is viewed
- Compress API responses for large payloads

### Deployment Considerations

**Required Services**:
1. Flask application server (Gunicorn/uWSGI)
2. Redis server
3. Celery worker process
4. Celery beat scheduler process

**Startup Order**:
1. Start Redis
2. Initialize database (`python init_db.py`)
3. Start Flask app
4. Start Celery worker
5. Start Celery beat

**Environment Variables**:
- `SECRET_KEY`: Flask secret key
- `JWT_SECRET_KEY`: JWT signing key
- `REDIS_URL`: Redis connection string
- `SMTP_USERNAME`, `SMTP_PASSWORD`: Email credentials
- `DATABASE_URL`: SQLite file path (optional)
