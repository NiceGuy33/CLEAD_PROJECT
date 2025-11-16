from django.urls import path
from . import views

urlpatterns = [
    path('shops/', views.shop_list, name='shop-list'),
    path('shops/<int:pk>/', views.shop_detail, name='shop-detail'),
    path('shops/nearby/', views.shops_nearby, name='shop-nearby'),
]
