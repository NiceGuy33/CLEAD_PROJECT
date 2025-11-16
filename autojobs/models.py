from django.db import models
from django.contrib.auth.models import User

class Mechanic(models.Model):
    # Link mechanic to a shop (a mechanic typically works at a shop)
    shop = models.ForeignKey('Shop', related_name='mechanics', on_delete=models.CASCADE, null=True, blank=True)
    name = models.CharField(max_length=100)
    certification = models.CharField(max_length=200, blank=True)
    rating = models.FloatField(default=0.0)
    reviews_count = models.IntegerField(default=0)
    is_available = models.BooleanField(default=True)

    def __str__(self):
        if self.shop:
            return f"{self.name} — {self.shop.name}"
        return self.name

class Booking(models.Model):
    SERVICE_CHOICES = (
        ('general_repair', 'General Repair'),
        ('battery_replacement', 'Battery Replacement'),
        ('tire_service', 'Tire Service'),
        ('emergency_roadside', 'Emergency Roadside Help'),
    )
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    mechanic = models.ForeignKey(Mechanic, on_delete=models.SET_NULL, null=True, blank=True)
    shop = models.ForeignKey('Shop', on_delete=models.SET_NULL, null=True, blank=True)
    service_type = models.CharField(max_length=120, choices=SERVICE_CHOICES, null=True, blank=True)
    notes = models.TextField(blank=True)
    datetime = models.DateTimeField(null=True, blank=True)
    status = models.CharField(max_length=30, default='requested')  # requested, accepted, completed, cancelled
    created_at = models.DateTimeField(auto_now_add=True)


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

    def __str__(self):
        return self.name
