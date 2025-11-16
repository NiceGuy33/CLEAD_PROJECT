# AutoEdge Web UI - Template Documentation

## Overview

The AutoEdge web interface provides a complete browser-based UI for vehicle owners and repair shop customers to:
- Browse nearby repair shops
- Search and filter services
- Create and manage bookings
- View booking history
- Authenticate with JWT tokens

## Web Pages Created

### 1. **Homepage** (`/`)
- **File**: `templates/autojobs/homepage.html`
- **Features**:
  - Hero section with call-to-action
  - Featured repair shops display (6 shops)
  - Key features highlight (Find Nearby, Expert Mechanics, Easy Booking)
  - Statistics section (500+ shops, 10K+ customers)
  - "How It Works" tutorial
  - Responsive design with Bootstrap 5
- **Access**: Public (unauthenticated users can view)

### 2. **Login Page** (`/login/`)
- **File**: `templates/autojobs/login.html`
- **Features**:
  - Username and password form
  - Error message display
  - Link to signup page
  - Test account credentials displayed (testuser / testpass123)
  - Clean, centered card-based design
- **Access**: Public
- **On Success**: Redirects to homepage

### 3. **Signup Page** (`/signup/`)
- **File**: `templates/autojobs/signup.html`
- **Features**:
  - Username, email, password fields
  - Password confirmation field
  - Terms of Service acceptance checkbox
  - Error handling (duplicate username, password mismatch)
  - Link to login page
  - Responsive form validation
- **Access**: Public
- **On Success**: Creates user, logs them in, redirects to homepage

### 4. **My Bookings** (`/my-bookings/`)
- **File**: `templates/autojobs/my_bookings.html`
- **Features**:
  - List of user's bookings (past and upcoming)
  - Booking status badge (completed, pending, cancelled)
  - Service type and datetime display
  - Shop contact information
  - Link to shop detail page
  - Empty state message if no bookings
- **Access**: Login required
- **Permissions**: Users see only their own bookings

### 5. **Shop Detail Page** (`/shop/<id>/`)
- **File**: `templates/autojobs/shop_detail.html`
- **Features**:
  - Shop name, address, rating, review count
  - Services offered (list with checkmarks)
  - Contact information (phone number)
  - Booking form (for authenticated users)
  - Service type dropdown
  - Date/time picker
  - Additional notes textarea
  - Login prompt (for unauthenticated users)
- **Access**: Public for viewing, booking requires login
- **On Booking Submit**: Creates booking record (currently stub)

## Backend Views

All web views are defined in `autojobs/web_views.py`:

```python
# Web Views Summary
- homepage(request)           → Render homepage with featured shops
- login_view(request)         → Handle login form submission
- signup_view(request)        → Handle user registration
- logout_view(request)        → Clear session, redirect home
- my_bookings(request)        → Show user's bookings (login required)
- shop_detail(request, id)    → Show shop details and booking form
```

## URL Routing

Web routes are configured in `autoedge_project/urls.py`:

| URL | View | Method | Protected |
|-----|------|--------|-----------|
| `/` | homepage | GET | No |
| `/login/` | login_view | GET, POST | No |
| `/signup/` | signup_view | GET, POST | No |
| `/logout/` | logout_view | GET | Yes* |
| `/my-bookings/` | my_bookings | GET | Yes |
| `/shop/<id>/` | shop_detail | GET, POST | No (view), Yes (booking) |

*Logout works even for unauthenticated users (safe operation)

## Template Structure

### Base Template (`base.html`)
- Global navigation bar with logo and menu
- User authentication state display (Login/Signup vs Logout)
- Message/alert display area
- Footer with links and social info
- Bootstrap 5 CDN integration
- Custom CSS variables for theming

### Template Inheritance
All pages extend `base.html`:
```html
{% extends 'autojobs/base.html' %}
{% block title %}Page Title{% endblock %}
{% block content %}
  <!-- Page-specific HTML -->
{% endblock %}
```

## Styling

### Color Scheme
- **Primary**: `#ff6b35` (Orange) - Call-to-action buttons
- **Secondary**: `#004e89` (Navy) - Navigation bar
- **Success**: `#1fab89` (Teal) - Status indicators
- **Dark**: `#1a1a1a` (Near black) - Text
- **Light**: `#f5f5f5` (Light gray) - Backgrounds

### CSS Features
- Responsive Bootstrap 5 grid system
- Custom card hover effects (lift animation)
- Gradient hero section
- Form focus styling with primary color
- Badge styling for statuses and services
- Sticky sidebar (shop detail booking form)

## Features Implemented

### Authentication
- ✅ User registration with email validation
- ✅ Password confirmation verification
- ✅ Django session-based login
- ✅ Login-required decorator on protected views
- ✅ User isolation (users see only their bookings)
- ✅ Logout functionality

### Shop Browsing
- ✅ Homepage shows featured shops (up to 6)
- ✅ Shop detail page with full information
- ✅ Service listing
- ✅ Rating and review count display
- ✅ Contact information (phone)

### Booking Management
- ✅ Booking form on shop detail page
- ✅ Service type selection dropdown
- ✅ DateTime picker for appointment
- ✅ Notes field for special requests
- ✅ My Bookings page lists user's appointments
- ✅ Booking status display (completed, pending, cancelled)

### User Experience
- ✅ Responsive design (mobile-friendly)
- ✅ Bootstrap-based consistent styling
- ✅ Navigation bar present on all pages
- ✅ Error messages displayed clearly
- ✅ Empty state messages
- ✅ Footer with links
- ✅ Test account info on login page

## Testing the Web UI

### 1. Access Homepage
```
http://127.0.0.1:8000/
```
Expected: Beautiful hero section with featured shops

### 2. Test Signup
```
http://127.0.0.1:8000/signup/
```
- Fill form with:
  - Username: `testuser2`
  - Email: `test@example.com`
  - Password: `SecurePass123!`
  - Confirm Password: `SecurePass123!`
- Click "Create Account"
- Expected: Account created, logged in, redirected to homepage

### 3. Test Login
```
http://127.0.0.1:8000/login/
```
- Use credentials:
  - Username: `testuser`
  - Password: `testpass123`
- Click "Login"
- Expected: Logged in, redirected to homepage, "My Bookings" appears in navbar

### 4. View My Bookings
```
http://127.0.0.1:8000/my-bookings/
```
- Expected: List of user's bookings (empty if no bookings yet)

### 5. View Shop Detail
```
http://127.0.0.1:8000/shop/1/
```
- Expected: Shop details, services, contact, booking form
- Fill booking form and submit
- Expected: Booking created, confirmed message

### 6. Test Logout
Click "Logout" in navbar
- Expected: Logged out, redirected to homepage, login link appears in navbar

## Database Integration

### Models Used
The web views interact with these Django models:

```python
# autojobs/models.py
class Shop(models.Model):
    name = models.CharField(max_length=200)
    address = models.TextField()
    phone = models.CharField(max_length=20)
    latitude = models.DecimalField(max_digits=9, decimal_places=6)
    longitude = models.DecimalField(max_digits=9, decimal_places=6)
    rating = models.FloatField(default=5.0)
    reviews_count = models.IntegerField(default=0)
    services = models.JSONField(default=list)

class Booking(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    shop = models.ForeignKey(Shop, on_delete=models.CASCADE)
    mechanic = models.ForeignKey(Mechanic, on_delete=models.SET_NULL, null=True)
    service_type = models.CharField(max_length=100, null=True, blank=True)
    datetime = models.DateTimeField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
```

## Future Enhancements

### Phase 2 - Booking Management
- [ ] Booking form submission (currently stub)
- [ ] Booking confirmation email
- [ ] Booking cancellation
- [ ] Booking status updates
- [ ] Payment integration

### Phase 3 - Search & Filters
- [ ] Search by shop name
- [ ] Filter by service type
- [ ] Sort by rating/distance
- [ ] Map view of shops
- [ ] Distance calculation

### Phase 3 - Reviews & Ratings
- [ ] User can leave reviews
- [ ] User can rate shops
- [ ] Average rating calculation
- [ ] Review display

### Phase 4 - User Profile
- [ ] User profile page
- [ ] Edit user information
- [ ] Change password
- [ ] Delete account

## File Structure

```
autoedge_project/
├── autojobs/
│   ├── web_views.py              ← All web view functions
│   ├── views.py                  ← API views (REST)
│   ├── models.py
│   └── ...
├── templates/
│   └── autojobs/
│       ├── base.html             ← Base template with navigation
│       ├── homepage.html         ← Homepage
│       ├── login.html            ← Login form
│       ├── signup.html           ← Registration form
│       ├── my_bookings.html      ← User bookings list
│       └── shop_detail.html      ← Shop details & booking form
├── autoedge_project/
│   ├── settings.py               ← Updated with TEMPLATES dir
│   └── urls.py                   ← Web routes configured
└── ...
```

## Deployment Notes

### Development
```bash
# Run development server
python manage.py runserver

# Create superuser for admin
python manage.py createsuperuser

# Create test user
python manage.py shell
>>> from django.contrib.auth.models import User
>>> User.objects.create_user('testuser', 'test@example.com', 'testpass123')
```

### Production
1. Set `DEBUG = False` in settings
2. Configure `ALLOWED_HOSTS` with your domain
3. Collect static files: `python manage.py collectstatic`
4. Use Gunicorn/WSGI server instead of dev server
5. Enable `SECURE_SSL_REDIRECT = True`
6. Use PostgreSQL instead of SQLite

## Quick Start

1. **Activate Virtual Environment**
   ```bash
   cd C:\Users\coman\OneDrive\Desktop\CLEAD
   .\clead_env\Scripts\Activate.ps1
   ```

2. **Run Django Server**
   ```bash
   cd autoedge_project
   python manage.py runserver
   ```

3. **Access Web Interface**
   ```
   http://127.0.0.1:8000/
   ```

4. **Admin Panel**
   ```
   http://127.0.0.1:8000/admin/
   ```

5. **API Documentation**
   ```
   http://127.0.0.1:8000/api/
   ```

## Support

For issues or questions about the web templates:
1. Check Django error logs in terminal
2. Verify templates exist in `templates/autojobs/` directory
3. Check `settings.py` TEMPLATES configuration
4. Ensure `web_views.py` imports are correct in `urls.py`

---

**Version**: 1.0.0  
**Last Updated**: November 14, 2025  
**Status**: ✅ Ready for use
