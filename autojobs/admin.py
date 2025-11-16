from django.contrib import admin
from .models import Shop, Mechanic, Booking


@admin.register(Shop)
class ShopAdmin(admin.ModelAdmin):
	list_display = ('name', 'phone', 'latitude', 'longitude')
	search_fields = ('name', 'address', 'phone')


@admin.register(Mechanic)
class MechanicAdmin(admin.ModelAdmin):
	list_display = ('name', 'rating', 'reviews_count')


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
	list_display = ('user', 'mechanic', 'shop', 'datetime', 'created_at')
