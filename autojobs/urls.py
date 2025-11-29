from django.urls import path
from . import web_views as views

urlpatterns = [
    path('shops/', views.all_shops, name='shop-list'),
    path('shops/<int:shop_id>/', views.shop_detail, name='shop-detail'),
    path('shops/nearby/', views.all_shops, name='shop-nearby'),
]
