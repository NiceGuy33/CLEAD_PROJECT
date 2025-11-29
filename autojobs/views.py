from math import radians, cos, sin, asin, sqrt

from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.exceptions import ValidationError as DRFValidationError
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated

from django.contrib.auth.models import User
from .models import Shop, Mechanic, Booking
from .serializers import ShopSerializer, MechanicSerializer, BookingSerializer, MeSerializer, UserProfileSerializer


def haversine_km(lat1, lon1, lat2, lon2):
    # convert decimal degrees to radians
    lat1, lon1, lat2, lon2 = map(radians, [lat1, lon1, lat2, lon2])
    # haversine formula
    dlon = lon2 - lon1
    dlat = lat2 - lat1
    a = sin(dlat / 2) ** 2 + cos(lat1) * cos(lat2) * sin(dlon / 2) ** 2
    c = 2 * asin(sqrt(a))
    km = 6371 * c
    return km


class ShopViewSet(viewsets.ModelViewSet):
    queryset = Shop.objects.all()
    serializer_class = ShopSerializer
    permission_classes = [permissions.AllowAny]

    @action(detail=False, methods=['get'], url_path='nearby')
    def nearby(self, request):
        try:
            lat = float(request.query_params.get('lat'))
            lng = float(request.query_params.get('lng'))
        except (TypeError, ValueError):
            return Response({'detail': 'lat and lng query params are required and must be floats.'}, status=status.HTTP_400_BAD_REQUEST)

        radius_km = float(request.query_params.get('radius', 5))

        shops = Shop.objects.all()
        results = []
        for shop in shops:
            # shop.latitude/longitude are DecimalFields, convert to float
            dist = haversine_km(lat, lng, float(shop.latitude), float(shop.longitude))
            if dist <= radius_km:
                data = ShopSerializer(shop).data
                data['distance_km'] = round(dist, 2)
                results.append(data)

        results.sort(key=lambda x: x['distance_km'])
        return Response(results)


class MechanicViewSet(viewsets.ModelViewSet):
    queryset = Mechanic.objects.select_related('shop').all()
    serializer_class = MechanicSerializer
    permission_classes = [permissions.AllowAny]


class MeAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        # Ensure profile exists
        from .models import UserProfile
        profile, _ = UserProfile.objects.get_or_create(user=request.user)
        # Build serializer
        serializer = MeSerializer({
            'username': request.user.username,
            'email': request.user.email,
            'profile': request.user.profile
        }, context={'request': request})
        # Construct manual response
        return Response({
            'username': request.user.username,
            'email': request.user.email,
            'profile': UserProfileSerializer(request.user.profile).data
        })

    def patch(self, request):
        # Update allowed profile fields by applying incoming JSON to profile
        profile_data = request.data.get('profile', {})
        from .models import UserProfile
        profile, _ = UserProfile.objects.get_or_create(user=request.user)
        # Ensure profile exists
        if not hasattr(request.user, 'profile'):
            from .models import UserProfile
            profile = UserProfile.objects.create(user=request.user)

        for k, v in profile_data.items():
            if hasattr(profile, k):
                setattr(profile, k, v)
        profile.save()
        return Response({
            'username': request.user.username,
            'email': request.user.email,
            'profile': UserProfileSerializer(profile).data
        })


class BookingViewSet(viewsets.ModelViewSet):
    serializer_class = BookingSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        # staff can see all bookings, regular users only their own
        if user.is_staff:
            return Booking.objects.all()
        return Booking.objects.filter(user=user)

    def perform_create(self, serializer):
        # Save the booking owner as the authenticated user
        try:
            serializer.save(user=self.request.user)
        except Exception as e:
            # Convert Django ValidationErrors to DRF ValidationError
            if hasattr(e, 'message_dict') or hasattr(e, 'messages'):
                raise DRFValidationError(detail=str(e))
            raise DRFValidationError(detail=str(e))

    @action(detail=True, methods=['post'])
    def accept(self, request, pk=None):
        booking = self.get_object()
        # Only staff can accept bookings
        if not request.user.is_staff:
            return Response({'detail': 'Permission denied.'}, status=status.HTTP_403_FORBIDDEN)
        booking.status = 'accepted'
        booking.save()
        return Response({'detail': 'Booking accepted.', 'status': booking.status})

    @action(detail=True, methods=['post'])
    def reject(self, request, pk=None):
        booking = self.get_object()
        # Only staff can reject bookings
        if not request.user.is_staff:
            return Response({'detail': 'Permission denied.'}, status=status.HTTP_403_FORBIDDEN)
        booking.status = 'cancelled'
        booking.save()
        return Response({'detail': 'Booking rejected/cancelled.', 'status': booking.status})
