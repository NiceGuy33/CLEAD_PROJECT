"""
URL configuration for autoedge_project project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from rest_framework import routers
from rest_framework.decorators import api_view
from rest_framework.response import Response
from autojobs.views import ShopViewSet, MechanicViewSet, BookingViewSet, MeAPIView
from autojobs.web_views import (
    homepage, login_view, signup_view, logout_view, my_bookings, shop_detail,
    find_mechanics, all_shops, help_support, user_profile, change_password,
    service_history, notifications, mark_notification_read, mark_all_notifications_read, delete_notification,
    toggle_favorite, favorite_shops, cancel_booking, reschedule_booking, payment_history,
    emergency_services, submit_review
)
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated


@api_view(['GET'])
def api_root(request):
    """Root API endpoint with available endpoints."""
    return Response({
        'message': 'Welcome to AutoEdge API',
        'version': '1.0.0',
        'endpoints': {
            'shops': request.build_absolute_uri('/api/shops/'),
            'mechanics': request.build_absolute_uri('/api/mechanics/'),
            'bookings': request.build_absolute_uri('/api/bookings/'),
            'token': request.build_absolute_uri('/api/token/'),
            'admin': request.build_absolute_uri('/admin/'),
        }
    })


@api_view(['GET', 'PUT'])
@permission_classes([IsAuthenticated])
def api_me(request):
    """Return or update the authenticated user's information and profile."""
    from django.contrib.auth.models import User
    from autojobs.serializers import ShopSerializer
    from autojobs.models import UserProfile
    from rest_framework import status

    user = request.user
    if request.method == 'GET':
        profile, _ = UserProfile.objects.get_or_create(user=user)
        data = {
            'username': user.username,
            'email': user.email,
            'first_name': user.first_name,
            'last_name': user.last_name,
            'profile': {
                'phone': profile.phone,
                'city': profile.city,
                'vehicle_make': profile.vehicle_make,
                'vehicle_model': profile.vehicle_model,
                'membership_tier': profile.membership_tier,
            }
        }
        return Response(data)

    # PUT to update simple profile fields
    if request.method == 'PUT':
        profile, _ = UserProfile.objects.get_or_create(user=user)
        data = request.data
        user.email = data.get('email', user.email)
        user.first_name = data.get('first_name', user.first_name)
        user.last_name = data.get('last_name', user.last_name)
        user.save()
        profile.phone = data.get('phone', profile.phone)
        profile.city = data.get('city', profile.city)
        profile.vehicle_make = data.get('vehicle_make', profile.vehicle_make)
        profile.vehicle_model = data.get('vehicle_model', profile.vehicle_model)
        profile.save()
        return Response({'detail': 'Profile updated.'}, status=status.HTTP_200_OK)


router = routers.DefaultRouter()
router.register(r'shops', ShopViewSet, basename='shop')
router.register(r'mechanics', MechanicViewSet, basename='mechanic')
router.register(r'bookings', BookingViewSet, basename='booking')

urlpatterns = [
    # Web routes (HTML templates)
    # Public routes (no login required)
    path('login/', login_view, name='login'),
    path('signup/', signup_view, name='signup'),
    # Protected routes (login required)
    path('', homepage, name='homepage'),
    path('logout/', logout_view, name='logout'),
    path('my-bookings/', my_bookings, name='my_bookings'),
    path('booking/<int:booking_id>/cancel/', cancel_booking, name='cancel_booking'),
    path('booking/<int:booking_id>/reschedule/', reschedule_booking, name='reschedule_booking'),
    path('booking/<int:booking_id>/review/', submit_review, name='submit_review'),
    path('payments/', payment_history, name='payment_history'),
    path('profile/', user_profile, name='user_profile'),
    path('change-password/', change_password, name='change_password'),
    path('service-history/<int:booking_id>/', service_history, name='service_history'),
    path('notifications/', notifications, name='notifications'),
    path('notifications/<int:notification_id>/read/', mark_notification_read, name='mark_notification_read'),
    path('notifications/mark-all-read/', mark_all_notifications_read, name='mark_all_notifications_read'),
    path('notifications/<int:notification_id>/delete/', delete_notification, name='delete_notification'),
    path('shop/<int:shop_id>/favorite/', toggle_favorite, name='toggle_favorite'),
    path('favorites/', favorite_shops, name='favorite_shops'),
    path('find-mechanics/', find_mechanics, name='find_mechanics'),
    path('all-shops/', all_shops, name='all_shops'),
    path('emergency-services/', emergency_services, name='emergency_services'),
    path('help-support/', help_support, name='help_support'),
    path('shop/<int:shop_id>/', shop_detail, name='shop_detail'),
    
    # Admin
    path('admin/', admin.site.urls),
    
    # API routes
    path('api/', api_root, name='api_root'),
    path('api/me/', MeAPIView.as_view(), name='api_me'),
    path('api/', include(router.urls)),
    
    # JWT auth
    path('api/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
]

# Serve media files in development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

