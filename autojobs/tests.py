"""
autojobs/tests.py — API tests for shops, mechanics, and bookings
"""
from django.test import TestCase
from django.contrib.auth.models import User
from rest_framework.test import APIClient
from rest_framework import status
from .models import Shop, Mechanic, Booking


class ShopAPITests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.shop = Shop.objects.create(
            name='Test Shop',
            address='123 Test St',
            latitude=40.7128,
            longitude=-74.0060,
            phone='+1-555-0001',
        )

    def test_list_shops(self):
        resp = self.client.get('/api/shops/')
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertEqual(len(resp.json()), 1)

    def test_nearby_shops(self):
        resp = self.client.get('/api/shops/nearby/?lat=40.7128&lng=-74.0060&radius=10')
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        data = resp.json()
        self.assertEqual(len(data), 1)
        self.assertEqual(data[0]['name'], 'Test Shop')
        self.assertIn('distance_km', data[0])

    def test_nearby_shops_missing_params(self):
        resp = self.client.get('/api/shops/nearby/?lat=40.7128')
        self.assertEqual(resp.status_code, status.HTTP_400_BAD_REQUEST)


class BookingAPITests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(username='testuser', password='testpass')
        self.shop = Shop.objects.create(
            name='Test Shop',
            address='123 Test St',
            latitude=40.7128,
            longitude=-74.0060,
        )

    def test_create_booking_requires_auth(self):
        resp = self.client.post('/api/bookings/', {'shop': self.shop.id, 'service_type': 'general_repair'})
        self.assertEqual(resp.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_create_booking_authenticated(self):
        self.client.force_authenticate(user=self.user)
        resp = self.client.post('/api/bookings/', {
            'shop': self.shop.id,
            'service_type': 'general_repair',
            'datetime': '2025-12-15T10:00:00Z',
        }, format='json')
        self.assertEqual(resp.status_code, status.HTTP_201_CREATED)

    def test_user_sees_only_own_bookings(self):
        user2 = User.objects.create_user(username='user2', password='testpass')
        booking1 = Booking.objects.create(
            user=self.user,
            shop=self.shop,
            service_type='general_repair',
        )
        booking2 = Booking.objects.create(
            user=user2,
            shop=self.shop,
            service_type='general_repair',
        )
        self.client.force_authenticate(user=self.user)
        resp = self.client.get('/api/bookings/')
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        data = resp.json()
        self.assertEqual(len(data), 1)
        self.assertEqual(data[0]['id'], booking1.id)


class JWTAuthTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(username='testuser', password='testpass123')

    def test_obtain_token(self):
        resp = self.client.post('/api/token/', {
            'username': 'testuser',
            'password': 'testpass123',
        })
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        data = resp.json()
        self.assertIn('access', data)
        self.assertIn('refresh', data)

    def test_invalid_credentials(self):
        resp = self.client.post('/api/token/', {
            'username': 'testuser',
            'password': 'wrongpass',
        })
        self.assertEqual(resp.status_code, status.HTTP_401_UNAUTHORIZED)
