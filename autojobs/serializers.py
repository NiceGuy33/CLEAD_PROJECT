
from rest_framework import serializers
from django.contrib.auth.models import User
from .models import Shop, Mechanic, Booking, UserProfile


class ShopSerializer(serializers.ModelSerializer):
    class Meta:
        model = Shop
        fields = '__all__'


class MechanicSerializer(serializers.ModelSerializer):
    # Read nested shop data but allow writes via `shop_id`
    shop = ShopSerializer(read_only=True)
    shop_id = serializers.PrimaryKeyRelatedField(
        queryset=Shop.objects.all(), source='shop', write_only=True, required=False
    )

    class Meta:
        model = Mechanic
        fields = '__all__'


class BookingSerializer(serializers.ModelSerializer):
    user = serializers.StringRelatedField(read_only=True)
    estimated_end = serializers.DateTimeField(read_only=True)

    class Meta:
        model = Booking
        fields = '__all__'
        read_only_fields = ('user', 'created_at', 'status')

    def validate(self, data):
        # Validate that datetime and duration do not conflict with existing bookings
        from django.core.exceptions import ValidationError as DjangoValidationError
        import datetime
        # If creating, instance won't exist yet
        instance = getattr(self, 'instance', None)
        # Determine start and duration
        start = data.get('datetime') or (instance and instance.datetime)
        duration = data.get('duration_minutes') or (instance and instance.duration_minutes) or Booking.SERVICE_DEFAULTS.get(data.get('service_type') or (instance and instance.service_type), {}).get('duration', 60)
        # Calculate end
        if start:
            from datetime import timedelta
            end = start + timedelta(minutes=int(duration))
            # Create a temporary Booking-like object for checking
            temp = Booking(
                user=instance.user if instance else None,
                mechanic=data.get('mechanic') or (instance and instance.mechanic),
                shop=data.get('shop') or (instance and instance.shop),
                datetime=start,
                duration_minutes=duration,
            )
            conflict, reason = temp.conflicts_with_existing()
            if conflict:
                raise serializers.ValidationError({'__all__': reason})
        return data


class UserProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserProfile
        fields = '__all__'


class MeSerializer(serializers.Serializer):
    username = serializers.CharField(read_only=True)
    email = serializers.EmailField(read_only=True)
    profile = UserProfileSerializer(read_only=True)

    def update(self, instance, validated_data):
        # instance is a User model
        profile_data = self.context.get('profile_data', None)
        if profile_data and hasattr(instance, 'profile'):
            profile = instance.profile
            for k, v in profile_data.items():
                if hasattr(profile, k):
                    setattr(profile, k, v)
            profile.save()
        return instance
