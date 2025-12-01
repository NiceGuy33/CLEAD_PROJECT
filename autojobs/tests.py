"""
autojobs/tests.py — API tests for shops, mechanics, and bookings
"""
from django.test import TestCase
from django.test import Client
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

    def test_refresh_token(self):
        # First get access token
        resp = self.client.post('/api/token/', {
            'username': 'testuser',
            'password': 'testpass123',
        })
        refresh_token = resp.json()['refresh']
        
        # Use refresh token to get new access token
        resp = self.client.post('/api/token/refresh/', {
            'refresh': refresh_token,
        })
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertIn('access', resp.json())


class MechanicAPITests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.shop = Shop.objects.create(
            name='Test Shop',
            address='123 Test St',
            latitude=40.7128,
            longitude=-74.0060,
        )
        self.mechanic = Mechanic.objects.create(
            name='John Mechanic',
            shop=self.shop,
            certification='ASE Certified',
            rating=4.5,
            reviews_count=50,
            is_available=True,
        )

    def test_list_mechanics(self):
        resp = self.client.get('/api/mechanics/')
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertEqual(len(resp.json()), 1)
        self.assertEqual(resp.json()[0]['name'], 'John Mechanic')

    def test_mechanic_detail(self):
        resp = self.client.get(f'/api/mechanics/{self.mechanic.id}/')
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        data = resp.json()
        self.assertEqual(data['name'], 'John Mechanic')
        self.assertEqual(data['certification'], 'ASE Certified')
        self.assertIn('shop', data)

    def test_mechanic_without_shop(self):
        mechanic2 = Mechanic.objects.create(
            name='Independent Mechanic',
            rating=4.0,
        )
        resp = self.client.get(f'/api/mechanics/{mechanic2.id}/')
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        data = resp.json()
        self.assertEqual(data['name'], 'Independent Mechanic')
        self.assertIsNone(data['shop'])

    def test_create_mechanic_with_shop_via_api(self):
        self.client.force_authenticate(user=self.user)
        resp = self.client.post('/api/mechanics/', {
            'name': 'Created Mechanic',
            'shop_id': self.shop.id,
            'certification': 'ASE',
            'rating': 4.0,
        }, format='json')
        self.assertEqual(resp.status_code, status.HTTP_201_CREATED)
        data = resp.json()
        self.assertEqual(data['name'], 'Created Mechanic')
        self.assertIsNotNone(data['shop'])
        # Ensure shop nested data is present and matches
        self.assertEqual(data['shop']['id'], self.shop.id)

    def test_create_mechanic_with_shop(self):
        # Ensure we can create a mechanic with shop via the API using `shop_id`
        client = APIClient()
        resp = client.post('/api/mechanics/', {
            'name': 'New Mechanic',
            'shop_id': self.shop.id,
            'rating': 3.9,
            'is_available': True
        }, format='json')
        # Creation should be allowed (no auth required for mechanics currently)
        self.assertIn(resp.status_code, [status.HTTP_201_CREATED, status.HTTP_200_OK])
        data = resp.json()
        self.assertEqual(data['name'], 'New Mechanic')
        self.assertEqual(data['shop']['id'], self.shop.id)


class MeEndpointTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(username='meuser', password='testpass')

    def test_get_me_requires_auth(self):
        resp = self.client.get('/api/me/')
        self.assertEqual(resp.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_get_me_authenticated(self):
        self.client.force_authenticate(user=self.user)
        resp = self.client.get('/api/me/')
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        data = resp.json()
        self.assertEqual(data['username'], 'meuser')


class BookingEdgeCaseTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(username='testuser', password='testpass')
        self.shop = Shop.objects.create(
            name='Test Shop',
            address='123 Test St',
            latitude=40.7128,
            longitude=-74.0060,
        )

    def test_create_booking_missing_required_fields(self):
        self.client.force_authenticate(user=self.user)
        resp = self.client.post('/api/bookings/', {}, format='json')
        # Should still create but with defaults
        self.assertIn(resp.status_code, [status.HTTP_201_CREATED, status.HTTP_400_BAD_REQUEST])

    def test_update_booking(self):
        self.client.force_authenticate(user=self.user)
        booking = Booking.objects.create(
            user=self.user,
            shop=self.shop,
            service_type='general_repair',
            status='requested',
        )
        resp = self.client.patch(f'/api/bookings/{booking.id}/', {
            'notes': 'Updated notes',
        }, format='json')
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertEqual(resp.json()['notes'], 'Updated notes')

    def test_delete_booking(self):
        self.client.force_authenticate(user=self.user)
        booking = Booking.objects.create(
            user=self.user,
            shop=self.shop,
            service_type='general_repair',
        )
        resp = self.client.delete(f'/api/bookings/{booking.id}/')
        self.assertEqual(resp.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Booking.objects.filter(id=booking.id).exists())

    def test_user_cannot_access_other_user_booking(self):
        user2 = User.objects.create_user(username='user2', password='testpass')
        booking = Booking.objects.create(
            user=user2,
            shop=self.shop,
            service_type='general_repair',
        )
        self.client.force_authenticate(user=self.user)
        resp = self.client.get(f'/api/bookings/{booking.id}/')
        self.assertEqual(resp.status_code, status.HTTP_404_NOT_FOUND)

    def test_prevent_double_booking_for_mechanic(self):
        self.client.force_authenticate(user=self.user)
        # Create a mechanic and assign to shop
        mechanic = Mechanic.objects.create(name='Mechanic A', shop=self.shop, is_available=True)
        # Create initial booking at a specific time
        booking = Booking.objects.create(
            user=self.user,
            shop=self.shop,
            mechanic=mechanic,
            service_type='general_repair',
            datetime='2025-12-15T10:00:00Z',
            duration_minutes=60,
        )
        # Attempt to create overlapping booking via API
        resp = self.client.post('/api/bookings/', {
            'shop': self.shop.id,
            'mechanic': mechanic.id,
            'service_type': 'battery_replacement',
            'datetime': '2025-12-15T10:30:00Z',
            'duration_minutes': 60,
        }, format='json')
        self.assertEqual(resp.status_code, status.HTTP_400_BAD_REQUEST)

    def test_staff_can_accept_booking(self):
        staff_user = User.objects.create_user(username='staff', password='testpass', is_staff=True)
        self.client.force_authenticate(user=self.user)
        # Create a booking as normal user
        resp = self.client.post('/api/bookings/', {
            'shop': self.shop.id,
            'service_type': 'general_repair',
            'datetime': '2025-12-20T10:00:00Z',
        }, format='json')
        self.assertEqual(resp.status_code, status.HTTP_201_CREATED)
        booking_id = resp.json()['id']
        # Staff accepts the booking
        self.client.force_authenticate(user=staff_user)
        resp = self.client.post(f'/api/bookings/{booking_id}/accept/')
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        # Verify status
        resp = self.client.get(f'/api/bookings/{booking_id}/')
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertEqual(resp.json()['status'], 'accepted')

    def test_staff_can_see_all_bookings(self):
        staff_user = User.objects.create_user(username='staff', password='testpass', is_staff=True)
        user2 = User.objects.create_user(username='user2', password='testpass')
        booking1 = Booking.objects.create(user=self.user, shop=self.shop, service_type='general_repair')
        booking2 = Booking.objects.create(user=user2, shop=self.shop, service_type='tire_service')
        
        self.client.force_authenticate(user=staff_user)
        resp = self.client.get('/api/bookings/')
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        data = resp.json()
        self.assertEqual(len(data), 2)


class ShopEdgeCaseTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.shop = Shop.objects.create(
            name='Test Shop',
            address='123 Test St',
            latitude=40.7128,
            longitude=-74.0060,
        )

    def test_nearby_shops_empty_radius(self):
        resp = self.client.get('/api/shops/nearby/?lat=40.7128&lng=-74.0060&radius=0')
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        # Should return empty or only exact matches

    def test_nearby_shops_large_radius(self):
        resp = self.client.get('/api/shops/nearby/?lat=40.7128&lng=-74.0060&radius=1000')
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        data = resp.json()
        self.assertGreaterEqual(len(data), 1)

    def test_nearby_shops_far_location(self):
        # Test location far from shop
        resp = self.client.get('/api/shops/nearby/?lat=50.0&lng=-100.0&radius=10')
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        data = resp.json()
        self.assertEqual(len(data), 0)

    def test_shop_detail_view(self):
        resp = self.client.get(f'/api/shops/{self.shop.id}/')
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        data = resp.json()
        self.assertEqual(data['name'], 'Test Shop')
        self.assertEqual(data['id'], self.shop.id)


class TemplateRenderTests(TestCase):
    def setUp(self):
        self.client = Client()

    def test_all_shops_page_renders(self):
        resp = self.client.get('/all-shops/', follow=True)
        self.assertEqual(resp.status_code, 200)
        # Ensure no TemplateSyntaxError text appears in the rendered content
        self.assertNotIn(b'TemplateSyntaxError', resp.content)

    def test_emergency_services_page_renders(self):
        resp = self.client.get('/emergency-services/', follow=True)
        self.assertEqual(resp.status_code, 200)
        self.assertNotIn(b'TemplateSyntaxError', resp.content)


class MeEndpointTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(username='meuser', password='testpass')

    def test_me_requires_auth(self):
        resp = self.client.get('/api/me/')
        self.assertEqual(resp.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_get_me_authenticated(self):
        self.client.force_authenticate(user=self.user)
        resp = self.client.get('/api/me/')
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        data = resp.json()
        self.assertEqual(data['username'], 'meuser')
        self.assertIn('profile', data)

    def test_put_me_update(self):
        self.client.force_authenticate(user=self.user)
        resp = self.client.put('/api/me/', {
            'email': 'me@example.com',
            'first_name': 'Me',
            'last_name': 'User',
            'phone': '+63-900-000-0000',
            'city': 'Manila',
            'vehicle_make': 'Toyota',
            'vehicle_model': 'Avanza'
        }, format='json')
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        # Verify profile updated
        from autojobs.models import UserProfile
        profile = UserProfile.objects.get(user=self.user)
        self.assertEqual(profile.city, 'Manila')