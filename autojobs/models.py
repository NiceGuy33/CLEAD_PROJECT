from django.db import models
from django.contrib.auth.models import User
import uuid

class Shop(models.Model):
    """Nearby repair shops / garages where vehicle owners can get help.

    Using DecimalField with 6 decimal places for latitude/longitude to
    avoid floating point rounding; this matches the starter suggestion.
    """
    name = models.CharField(max_length=200)
    address = models.TextField(blank=True)
    latitude = models.DecimalField(max_digits=9, decimal_places=6)
    longitude = models.DecimalField(max_digits=9, decimal_places=6)
    phone = models.CharField(max_length=50, blank=True)
    rating = models.FloatField(default=0.0)
    reviews_count = models.IntegerField(default=0)
    services = models.JSONField(default=list, blank=True)  # e.g. ["towing", "battery"]
    created_at = models.DateTimeField(auto_now_add=True)
    
    # Operating Hours (Feature 3)
    monday_open = models.TimeField(null=True, blank=True)
    monday_close = models.TimeField(null=True, blank=True)
    tuesday_open = models.TimeField(null=True, blank=True)
    tuesday_close = models.TimeField(null=True, blank=True)
    wednesday_open = models.TimeField(null=True, blank=True)
    wednesday_close = models.TimeField(null=True, blank=True)
    thursday_open = models.TimeField(null=True, blank=True)
    thursday_close = models.TimeField(null=True, blank=True)
    friday_open = models.TimeField(null=True, blank=True)
    friday_close = models.TimeField(null=True, blank=True)
    saturday_open = models.TimeField(null=True, blank=True)
    saturday_close = models.TimeField(null=True, blank=True)
    sunday_open = models.TimeField(null=True, blank=True)
    sunday_close = models.TimeField(null=True, blank=True)
    is_24_7 = models.BooleanField(default=False)
    
    def is_open_now(self):
        """Check if shop is currently open."""
        if self.is_24_7:
            return True
        from datetime import datetime, time
        now = datetime.now()
        weekday = now.weekday()  # 0=Monday, 6=Sunday
        
        day_fields = [
            ('monday', 0), ('tuesday', 1), ('wednesday', 2), ('thursday', 3),
            ('friday', 4), ('saturday', 5), ('sunday', 6)
        ]
        
        day_name, _ = day_fields[weekday]
        open_field = getattr(self, f'{day_name}_open', None)
        close_field = getattr(self, f'{day_name}_close', None)
        
        if not open_field or not close_field:
            return False
        
        current_time = now.time()
        return open_field <= current_time <= close_field

    def __str__(self):
        return self.name


class Mechanic(models.Model):
    # Link mechanic to a shop (a mechanic typically works at a shop)
    shop = models.ForeignKey(Shop, related_name='mechanics', on_delete=models.CASCADE, null=True, blank=True)
    name = models.CharField(max_length=100)
    certification = models.CharField(max_length=200, blank=True)
    rating = models.FloatField(default=0.0)
    reviews_count = models.IntegerField(default=0)
    is_available = models.BooleanField(default=True)
    
    # Enhanced fields
    specialties = models.JSONField(default=list, blank=True, help_text='List of specialties, e.g. ["Engine Repair", "Brake Service", "AC Repair"]')
    years_experience = models.IntegerField(null=True, blank=True, help_text='Years of experience')
    phone = models.CharField(max_length=50, blank=True, help_text='Direct contact number')
    email = models.EmailField(blank=True, help_text='Email address')
    bio = models.TextField(blank=True, max_length=500, help_text='Short biography')
    avatar = models.ImageField(upload_to='mechanics/', null=True, blank=True, help_text='Profile picture')
    languages_spoken = models.JSONField(default=list, blank=True, help_text='Languages spoken, e.g. ["English", "Tagalog"]')
    verified = models.BooleanField(default=False, help_text='Verified mechanic badge')
    response_time_hours = models.IntegerField(default=24, help_text='Average response time in hours')
    hourly_rate = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, help_text='Hourly rate in PHP')
    created_at = models.DateTimeField(auto_now_add=True, null=True)
    updated_at = models.DateTimeField(auto_now=True, null=True)

    def __str__(self):
        if self.shop:
            return f"{self.name} — {self.shop.name}"
        return self.name
    
    def get_specialties_display(self):
        """Get formatted specialties string."""
        if self.specialties:
            return ', '.join(self.specialties)
        return 'General Repair'
    
    def get_availability_status(self):
        """Get availability status with color."""
        if not self.is_available:
            return {'text': 'Unavailable', 'color': 'danger', 'icon': '❌'}
        if self.shop and self.shop.is_open_now():
            return {'text': 'Available Now', 'color': 'success', 'icon': '✅'}
        return {'text': 'Available', 'color': 'info', 'icon': '⏰'}
    
    def get_rating_stars(self):
        """Get star rating display."""
        full_stars = int(self.rating)
        half_star = 1 if self.rating - full_stars >= 0.5 else 0
        empty_stars = 5 - full_stars - half_star
        return {
            'full': full_stars,
            'half': half_star,
            'empty': empty_stars
        }


class UserProfile(models.Model):
    """Extended user profile with enhanced features"""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    phone = models.CharField(max_length=20, blank=True)
    address = models.TextField(blank=True)
    city = models.CharField(max_length=100, blank=True)
    state = models.CharField(max_length=100, blank=True)
    zip_code = models.CharField(max_length=20, blank=True)
    country = models.CharField(max_length=100, default='Philippines', blank=True)
    
    # Vehicle Information
    vehicle_make = models.CharField(max_length=50, blank=True)
    vehicle_model = models.CharField(max_length=50, blank=True)
    vehicle_year = models.IntegerField(null=True, blank=True)
    vehicle_plate_number = models.CharField(max_length=20, blank=True)
    vehicle_color = models.CharField(max_length=50, blank=True)
    vehicle_vin = models.CharField(max_length=50, blank=True, help_text='Vehicle Identification Number')
    
    # Profile Enhancement
    avatar = models.ImageField(upload_to='avatars/', null=True, blank=True)
    bio = models.TextField(max_length=500, blank=True, help_text='Tell us about yourself')
    date_of_birth = models.DateField(null=True, blank=True)
    gender = models.CharField(max_length=20, choices=[
        ('male', 'Male'),
        ('female', 'Female'),
        ('other', 'Other'),
        ('prefer_not_to_say', 'Prefer not to say')
    ], blank=True)
    
    # Preferences
    preferred_contact_method = models.CharField(max_length=20, choices=[
        ('email', 'Email'),
        ('phone', 'Phone'),
        ('sms', 'SMS'),
        ('app', 'In-App Notification')
    ], default='email')
    notification_preferences = models.JSONField(default=dict, blank=True, help_text='Notification settings')
    language_preference = models.CharField(max_length=10, default='en', blank=True)
    timezone = models.CharField(max_length=50, default='Asia/Manila', blank=True)
    
    # Statistics (cached for performance)
    total_bookings = models.IntegerField(default=0)
    total_spent = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    favorite_shop_id = models.IntegerField(null=True, blank=True)
    member_since = models.DateTimeField(auto_now_add=True, null=True)
    last_active = models.DateTimeField(auto_now=True, null=True)
    
    # Achievements/Badges
    is_verified = models.BooleanField(default=False)
    loyalty_points = models.IntegerField(default=0)
    membership_tier = models.CharField(max_length=20, choices=[
        ('bronze', 'Bronze'),
        ('silver', 'Silver'),
        ('gold', 'Gold'),
        ('platinum', 'Platinum')
    ], default='bronze')
    
    def __str__(self):
        return f"{self.user.username}'s Profile"
    
    def get_profile_completion_percentage(self):
        """Calculate profile completion percentage."""
        fields = [
            self.user.first_name, self.user.last_name, self.user.email,
            self.phone, self.address, self.vehicle_make, self.vehicle_model,
            self.vehicle_year, self.vehicle_plate_number
        ]
        filled = sum(1 for field in fields if field)
        return int((filled / len(fields)) * 100)
    
    def update_membership_tier(self):
        """Update membership tier based on total bookings and spending."""
        if self.total_bookings >= 50 or self.total_spent >= 50000:
            self.membership_tier = 'platinum'
        elif self.total_bookings >= 25 or self.total_spent >= 25000:
            self.membership_tier = 'gold'
        elif self.total_bookings >= 10 or self.total_spent >= 10000:
            self.membership_tier = 'silver'
        else:
            self.membership_tier = 'bronze'
        self.save()
    
    def get_display_name(self):
        """Get user's display name."""
        if self.user.first_name and self.user.last_name:
            return f"{self.user.first_name} {self.user.last_name}"
        return self.user.username


class Booking(models.Model):
    SERVICE_CHOICES = (
        ('general_repair', 'General Repair'),
        ('battery_replacement', 'Battery Replacement'),
        ('tire_service', 'Tire Service'),
        ('emergency_roadside', 'Emergency Roadside Help'),
    )
    PRIORITY_CHOICES = (
        ('low', 'Low'),
        ('normal', 'Normal'),
        ('high', 'High'),
        ('emergency', 'Emergency'),
    )
    PAYMENT_METHOD_CHOICES = (
        ('cash', 'Cash'),
        ('card', 'Credit/Debit Card'),
        ('gcash', 'GCash'),
        ('paymaya', 'PayMaya'),
        ('bank_transfer', 'Bank Transfer'),
    )
    PAYMENT_STATUS_CHOICES = (
        ('pending', 'Pending'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
        ('refunded', 'Refunded'),
    )
    # Default duration & pricing data for services (local currency - PHP)
    SERVICE_DEFAULTS = {
        'general_repair': {'duration': 60, 'price': 1500.00},
        'battery_replacement': {'duration': 45, 'price': 1200.00},
        'tire_service': {'duration': 30, 'price': 800.00},
        'emergency_roadside': {'duration': 60, 'price': 2000.00},
    }
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    mechanic = models.ForeignKey(Mechanic, on_delete=models.SET_NULL, null=True, blank=True)
    shop = models.ForeignKey(Shop, on_delete=models.SET_NULL, null=True, blank=True)
    service_type = models.CharField(max_length=120, choices=SERVICE_CHOICES, null=True, blank=True)
    # Duration for the booking in minutes (used to calculate end time and conflict detection)
    duration_minutes = models.IntegerField(default=60)
    notes = models.TextField(blank=True)
    datetime = models.DateTimeField(null=True, blank=True)
    status = models.CharField(max_length=30, default='requested')  # requested, accepted, completed, cancelled
    created_at = models.DateTimeField(auto_now_add=True)

    # Enhanced Vehicle Details
    vehicle_make = models.CharField(max_length=50, blank=True, help_text='Vehicle make (e.g., Toyota)')
    vehicle_model = models.CharField(max_length=50, blank=True, help_text='Vehicle model (e.g., Camry)')
    vehicle_year = models.IntegerField(null=True, blank=True, help_text='Vehicle year')
    vehicle_plate_number = models.CharField(max_length=20, blank=True, help_text='License plate number')
    vehicle_vin = models.CharField(max_length=50, blank=True, help_text='Vehicle Identification Number')
    vehicle_color = models.CharField(max_length=50, blank=True, help_text='Vehicle color')
    vehicle_mileage = models.IntegerField(null=True, blank=True, help_text='Current mileage')
    vehicle_fuel_type = models.CharField(max_length=20, blank=True, help_text='Fuel type (gasoline, diesel, electric, hybrid)')

    # Customer Contact Information
    customer_phone = models.CharField(max_length=20, blank=True, help_text='Customer phone number')
    customer_email = models.EmailField(blank=True, help_text='Customer email address')
    customer_address = models.TextField(blank=True, help_text='Customer address for pickup/dropoff')

    # Priority and Status Tracking
    priority_level = models.CharField(max_length=20, choices=PRIORITY_CHOICES, default='normal', help_text='Booking priority level')
    status_changed_at = models.DateTimeField(null=True, blank=True, help_text='Last status change timestamp')
    status_notes = models.TextField(blank=True, help_text='Internal notes about status changes')

    # Specific Services (JSON for detailed service breakdown)
    specific_services = models.JSONField(default=list, blank=True, help_text='Detailed services requested, e.g. ["oil_change", "tire_rotation"]')

    # Location Information
    pickup_location = models.TextField(blank=True, help_text='Pickup location address')
    dropoff_location = models.TextField(blank=True, help_text='Dropoff location address')

    # Payment Information
    payment_method = models.CharField(max_length=50, choices=PAYMENT_METHOD_CHOICES, blank=True, help_text='Payment method used')
    payment_status = models.CharField(max_length=50, choices=PAYMENT_STATUS_CHOICES, default='pending', help_text='Payment status')

    # Attachments (photos, documents)
    attachments = models.JSONField(default=list, blank=True, help_text='List of attached file URLs (photos, documents)')

    # Follow-up Information
    follow_up_required = models.BooleanField(default=False, help_text='Whether follow-up is required')
    follow_up_date = models.DateTimeField(null=True, blank=True, help_text='Scheduled follow-up date')
    follow_up_notes = models.TextField(blank=True, help_text='Follow-up notes and actions')

    # Customer Feedback
    customer_rating = models.IntegerField(null=True, blank=True, help_text='Customer rating (1-5)')
    customer_feedback = models.TextField(blank=True, help_text='Customer feedback and comments')
    
    # Service History and Receipts (Feature 4)
    service_description = models.TextField(blank=True)
    parts_replaced = models.TextField(blank=True)
    labor_cost = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    parts_cost = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    total_cost = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    receipt_number = models.CharField(max_length=50, null=True, blank=True)
    
    def generate_receipt_number(self):
        """Generate a unique receipt number."""
        if not self.receipt_number:
            self.receipt_number = f"RCP-{uuid.uuid4().hex[:8].upper()}"
            self.save()
        return self.receipt_number

    @property
    def estimated_end(self):
        """Calculate estimated end time from datetime + duration_minutes."""
        if not self.datetime:
            return None
        from datetime import timedelta
        return self.datetime + timedelta(minutes=int(self.duration_minutes or 0))

    def overlaps(self, other_start, other_end):
        """Check if this booking overlaps with a given time range."""
        if not self.datetime:
            return False
        start = self.datetime
        end = self.estimated_end
        if not end:
            return False
        # overlap if start < other_end and other_start < end
        return (start < other_end) and (other_start < end)

    def conflicts_with_existing(self):
        """Check for conflicts with other bookings for the same mechanic or shop.
        Return a tuple (conflict_bool, reason_str).
        """
        from django.utils import timezone
        if not self.datetime:
            return False, ''

        start = self.datetime
        end = self.estimated_end or start

        # Check mechanic conflict if assigned
        if self.mechanic:
            qs = Booking.objects.filter(mechanic=self.mechanic).exclude(id=self.id).exclude(status__in=['cancelled', 'completed'])
            for b in qs:
                if b.overlaps(start, end):
                    return True, f"Mechanic {self.mechanic.name} already has a booking at {b.datetime}."

        # Optionally check shop conflict: if shop has limited slots, etc. For now, check exact same datetime for shop
        if self.shop:
            qs = Booking.objects.filter(shop=self.shop).exclude(id=self.id).exclude(status__in=['cancelled', 'completed'])
            for b in qs:
                if b.overlaps(start, end):
                    return True, f"Shop {self.shop.name} already has a booking at {b.datetime}."

        return False, ''

    def save(self, *args, **kwargs):
        """Override save to enforce defaults and run validation checks for conflicts.
        Raises ValidationError if conflicts or invalid.
        """
        from django.core.exceptions import ValidationError
        from django.utils import timezone

        # Track status changes
        if self.pk:  # If this is an update
            old_booking = Booking.objects.get(pk=self.pk)
            if old_booking.status != self.status:
                self.status_changed_at = timezone.now()

        # If service_type present, set default duration and cost unless provided
        if self.service_type in self.SERVICE_DEFAULTS:
            defaults = self.SERVICE_DEFAULTS[self.service_type]
            if not self.duration_minutes:
                self.duration_minutes = defaults['duration']
            if not self.total_cost:
                self.total_cost = defaults['price']

        # Check for conflicts
        conflict, reason = self.conflicts_with_existing()
        if conflict:
            raise ValidationError({'__all__': reason})

        super().save(*args, **kwargs)
    
    @property
    def total_cost_calculated(self):
        """Calculate total cost if not set."""
        if self.total_cost:
            return self.total_cost
        labor = self.labor_cost or 0
        parts = self.parts_cost or 0
        return labor + parts


class Review(models.Model):
    """Reviews and Ratings (Feature 2)"""
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    shop = models.ForeignKey(Shop, on_delete=models.CASCADE, related_name='reviews')
    booking = models.ForeignKey(Booking, on_delete=models.SET_NULL, null=True, blank=True, related_name='review')
    rating = models.IntegerField()  # 1-5
    comment = models.TextField(blank=True)
    is_verified = models.BooleanField(default=False)  # True if from a completed booking
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = [['user', 'shop', 'booking']]
    
    def __str__(self):
        return f"{self.user.username} - {self.shop.name} - {self.rating}⭐"


class Notification(models.Model):
    """Enhanced notifications with categories and priority"""
    NOTIFICATION_TYPES = (
        ('booking_confirmed', 'Booking Confirmed'),
        ('booking_cancelled', 'Booking Cancelled'),
        ('booking_rescheduled', 'Booking Rescheduled'),
        ('booking_completed', 'Booking Completed'),
        ('booking_reminder', 'Booking Reminder'),
        ('review_received', 'Review Received'),
        ('review_request', 'Review Request'),
        ('payment_received', 'Payment Received'),
        ('payment_failed', 'Payment Failed'),
        ('promotion', 'Promotion'),
        ('system_update', 'System Update'),
        ('shop_message', 'Shop Message'),
        ('loyalty_reward', 'Loyalty Reward'),
        ('achievement_unlocked', 'Achievement Unlocked'),
    )
    
    PRIORITY_LEVELS = (
        ('low', 'Low'),
        ('normal', 'Normal'),
        ('high', 'High'),
        ('urgent', 'Urgent'),
    )
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    booking = models.ForeignKey(Booking, on_delete=models.CASCADE, null=True, blank=True)
    shop = models.ForeignKey('Shop', on_delete=models.CASCADE, null=True, blank=True)
    notification_type = models.CharField(max_length=50, choices=NOTIFICATION_TYPES)
    priority = models.CharField(max_length=20, choices=PRIORITY_LEVELS, default='normal')
    title = models.CharField(max_length=200)
    message = models.TextField()
    action_url = models.CharField(max_length=500, blank=True, help_text='URL to navigate when clicked')
    action_text = models.CharField(max_length=100, blank=True, help_text='Text for action button')
    is_read = models.BooleanField(default=False)
    read_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', 'is_read', '-created_at']),
        ]
    
    def __str__(self):
        return f"{self.user.username} - {self.title}"
    
    def get_icon(self):
        """Get icon emoji based on notification type."""
        icons = {
            'booking_confirmed': '✅',
            'booking_cancelled': '❌',
            'booking_rescheduled': '🔄',
            'booking_completed': '🎉',
            'booking_reminder': '⏰',
            'review_received': '⭐',
            'review_request': '📝',
            'payment_received': '💰',
            'payment_failed': '⚠️',
            'promotion': '🎁',
            'system_update': '🔔',
            'shop_message': '💬',
            'loyalty_reward': '🏆',
            'achievement_unlocked': '🎖️',
        }
        return icons.get(self.notification_type, '🔔')
    
    def get_color_class(self):
        """Get Bootstrap color class based on priority and type."""
        if self.priority == 'urgent':
            return 'danger'
        elif self.priority == 'high':
            return 'warning'
        elif self.notification_type in ['booking_completed', 'payment_received', 'loyalty_reward', 'achievement_unlocked']:
            return 'success'
        elif self.notification_type in ['booking_cancelled', 'payment_failed']:
            return 'danger'
        return 'info'
    
    def mark_as_read(self):
        """Mark notification as read."""
        if not self.is_read:
            self.is_read = True
            from django.utils import timezone
            self.read_at = timezone.now()
            self.save()
    
    def get_time_ago(self):
        """Get human-readable time ago."""
        from django.utils import timezone
        from datetime import timedelta
        
        now = timezone.now()
        diff = now - self.created_at
        
        if diff < timedelta(minutes=1):
            return 'Just now'
        elif diff < timedelta(hours=1):
            minutes = int(diff.total_seconds() / 60)
            return f'{minutes} minute{"s" if minutes != 1 else ""} ago'
        elif diff < timedelta(days=1):
            hours = int(diff.total_seconds() / 3600)
            return f'{hours} hour{"s" if hours != 1 else ""} ago'
        elif diff < timedelta(days=7):
            days = diff.days
            return f'{days} day{"s" if days != 1 else ""} ago'
        else:
            return self.created_at.strftime('%b %d, %Y')


class FavoriteShop(models.Model):
    """Favorites/Saved Shops (Feature 6)"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='favorite_shops')
    shop = models.ForeignKey(Shop, on_delete=models.CASCADE, related_name='favorited_by')
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = [['user', 'shop']]
    
    def __str__(self):
        return f"{self.user.username} favorites {self.shop.name}"


class Payment(models.Model):
    """Payment Integration (Feature 9)"""
    PAYMENT_METHODS = (
        ('cash', 'Cash'),
        ('card', 'Credit/Debit Card'),
        ('gcash', 'GCash'),
        ('paymaya', 'PayMaya'),
        ('bank_transfer', 'Bank Transfer'),
    )
    PAYMENT_STATUS = (
        ('pending', 'Pending'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
        ('refunded', 'Refunded'),
    )
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='payments', null=True, blank=True)
    booking = models.ForeignKey(Booking, on_delete=models.CASCADE, related_name='payments')
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    method = models.CharField(max_length=50, choices=PAYMENT_METHODS, default='cash')
    status = models.CharField(max_length=50, choices=PAYMENT_STATUS, default='pending')
    transaction_id = models.CharField(max_length=100, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.user.username} - {self.amount} - {self.status}"


#
