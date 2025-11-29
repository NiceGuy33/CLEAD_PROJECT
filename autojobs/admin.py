from django.contrib import admin
from .models import (
    Shop, Mechanic, Booking, UserProfile, Review, 
    Notification, FavoriteShop, Payment
)


@admin.register(Shop)
class ShopAdmin(admin.ModelAdmin):
    list_display = ('name', 'phone', 'latitude', 'longitude', 'rating', 'is_24_7')
    search_fields = ('name', 'address', 'phone')
    list_filter = ('is_24_7', 'rating')
    readonly_fields = ('created_at',)


@admin.register(Mechanic)
class MechanicAdmin(admin.ModelAdmin):
    list_display = ('name', 'shop', 'rating', 'reviews_count', 'is_available', 'verified', 'years_experience')
    search_fields = ('name', 'certification', 'bio', 'phone', 'email')
    list_filter = ('is_available', 'verified', 'shop', 'rating')
    raw_id_fields = ('shop',)
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'shop', 'avatar', 'bio', 'certification')
        }),
        ('Contact Information', {
            'fields': ('phone', 'email')
        }),
        ('Professional Details', {
            'fields': ('specialties', 'years_experience', 'languages_spoken', 'hourly_rate', 'response_time_hours')
        }),
        ('Ratings & Status', {
            'fields': ('rating', 'reviews_count', 'is_available', 'verified')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    readonly_fields = ('created_at', 'updated_at')


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ('user', 'shop', 'mechanic', 'service_type', 'status', 'datetime', 'created_at')
    list_filter = ('status', 'service_type', 'created_at')
    search_fields = ('user__username', 'shop__name', 'notes')
    raw_id_fields = ('user', 'shop', 'mechanic')
    readonly_fields = ('created_at', 'receipt_number')


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'phone', 'vehicle_make', 'vehicle_model', 'vehicle_year')
    search_fields = ('user__username', 'phone', 'vehicle_plate_number')
    raw_id_fields = ('user',)


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('user', 'shop', 'rating', 'is_verified', 'created_at')
    list_filter = ('rating', 'is_verified', 'created_at')
    search_fields = ('user__username', 'shop__name', 'comment')
    raw_id_fields = ('user', 'shop', 'booking')
    readonly_fields = ('created_at',)


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ('user', 'notification_type', 'title', 'is_read', 'created_at')
    list_filter = ('notification_type', 'is_read', 'created_at')
    search_fields = ('user__username', 'title', 'message')
    raw_id_fields = ('user', 'booking')
    readonly_fields = ('created_at',)


@admin.register(FavoriteShop)
class FavoriteShopAdmin(admin.ModelAdmin):
    list_display = ('user', 'shop', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('user__username', 'shop__name')
    raw_id_fields = ('user', 'shop')
    readonly_fields = ('created_at',)


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ('user', 'booking', 'amount', 'method', 'status', 'created_at')
    list_filter = ('status', 'method', 'created_at')
    search_fields = ('user__username', 'transaction_id', 'booking__id')
    raw_id_fields = ('user', 'booking')
    readonly_fields = ('created_at',)
