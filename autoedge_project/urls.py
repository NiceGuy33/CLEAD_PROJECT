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
from rest_framework import routers
from rest_framework.decorators import api_view
from rest_framework.response import Response
from autojobs.views import ShopViewSet, MechanicViewSet, BookingViewSet
from autojobs.web_views import (
    homepage, login_view, signup_view, logout_view, my_bookings, shop_detail
)
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)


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


router = routers.DefaultRouter()
router.register(r'shops', ShopViewSet, basename='shop')
router.register(r'mechanics', MechanicViewSet, basename='mechanic')
router.register(r'bookings', BookingViewSet, basename='booking')

urlpatterns = [
    # Web routes (HTML templates)
    path('', homepage, name='homepage'),
    path('login/', login_view, name='login'),
    path('signup/', signup_view, name='signup'),
    path('logout/', logout_view, name='logout'),
    path('my-bookings/', my_bookings, name='my_bookings'),
    path('shop/<int:shop_id>/', shop_detail, name='shop_detail'),
    
    # Admin
    path('admin/', admin.site.urls),
    
    # API routes
    path('api/', api_root, name='api_root'),
    path('api/', include(router.urls)),
    
    # JWT auth
    path('api/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
]

