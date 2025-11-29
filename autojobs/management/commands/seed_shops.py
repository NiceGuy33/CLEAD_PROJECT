from django.core.management.base import BaseCommand
from autojobs.models import Shop, Mechanic


SAMPLE_SHOPS = [
    {
        'name': 'Jigz Automotive Care Services',
        'address': 'Borromeo Street, Surigao City, 8400 Surigao del Norte',
        'latitude': 9.7853,
        'longitude': 125.4950,
        'phone': '+63-86-826-1234',
        'services': ['General Repair', 'Battery Replacement', 'Tire Service'],
        'rating': 4.8,
        'reviews_count': 120,
        'mechanics': [
            {
                'name': 'John Dela Cruz',
                'certification': 'Certified Auto Technician',
                'rating': 4.8,
                'reviews_count': 120
            },
            {
                'name': 'Michael Santos',
                'certification': 'ASE Certified Mechanic',
                'rating': 4.6,
                'reviews_count': 85
            }
        ]
    },
    {
        'name': 'All Time Auto Parts and Enterprises',
        'address': 'Rizal Street, Surigao City, 8400 Surigao del Norte',
        'latitude': 9.7863,
        'longitude': 125.4960,
        'phone': '+63-86-826-2345',
        'services': ['Tire Service', 'Battery Replacement', 'Emergency Roadside Help'],
        'rating': 4.7,
        'reviews_count': 95,
        'mechanics': [
            {
                'name': 'David Reyes',
                'certification': 'Master Technician',
                'rating': 4.7,
                'reviews_count': 95
            }
        ]
    },
    {
        'name': 'New Allied General Repair Shop & Trading',
        'address': 'Km. 2, Payawan 2, Barangay Luna, Surigao City, 8400 Surigao del Norte',
        'latitude': 9.7873,
        'longitude': 125.4970,
        'phone': '+63-86-826-3456',
        'services': ['General Repair', 'Emergency Roadside Help', 'Battery Replacement'],
        'rating': 4.9,
        'reviews_count': 150,
        'mechanics': [
            {
                'name': 'Robert Torres',
                'certification': 'Certified Auto Technician',
                'rating': 4.9,
                'reviews_count': 150
            },
            {
                'name': 'James Villanueva',
                'certification': 'ASE Certified',
                'rating': 4.5,
                'reviews_count': 60
            }
        ]
    },
    {
        'name': 'Speedy Repairs Surigao',
        'address': 'Navarro Street, Surigao City, 8400 Surigao del Norte',
        'latitude': 9.7883,
        'longitude': 125.4980,
        'phone': '+63-86-826-4567',
        'services': ['Tire Service', 'General Repair'],
        'rating': 4.6,
        'reviews_count': 78,
        'mechanics': [
            {
                'name': 'Chris Lim',
                'certification': 'Auto Service Technician',
                'rating': 4.6,
                'reviews_count': 78
            }
        ]
    },
    {
        'name': 'Reliable Auto Shop Surigao',
        'address': 'Burgos Street, Surigao City, 8400 Surigao del Norte',
        'latitude': 9.7893,
        'longitude': 125.4990,
        'phone': '+63-86-826-5678',
        'services': ['Battery Replacement', 'Emergency Roadside Help', 'Tire Service', 'General Repair'],
        'rating': 4.8,
        'reviews_count': 200,
        'mechanics': [
            {
                'name': 'Michael Bautista',
                'certification': 'Master Auto Technician',
                'rating': 4.8,
                'reviews_count': 200
            },
            {
                'name': 'Tom Hernandez',
                'certification': 'Certified Mechanic',
                'rating': 4.7,
                'reviews_count': 140
            }
        ]
    },
    {
        'name': '24/7 Auto Service Surigao',
        'address': 'Alegria Street, Surigao City, 8400 Surigao del Norte',
        'latitude': 9.7903,
        'longitude': 125.5000,
        'phone': '+63-86-826-6789',
        'services': ['Emergency Roadside Help', 'General Repair', 'Battery Replacement'],
        'rating': 4.5,
        'reviews_count': 110,
        'mechanics': [
            {
                'name': 'Alex Cruz',
                'certification': 'Emergency Roadside Specialist',
                'rating': 4.5,
                'reviews_count': 110
            }
        ]
    },
]


class Command(BaseCommand):
    help = 'Seed sample shops and mechanics into the DB (for development)'

    def handle(self, *args, **options):
        shops_created = 0
        mechanics_created = 0
        
        for s in SAMPLE_SHOPS:
            shop, created = Shop.objects.get_or_create(
                name=s['name'],
                defaults={
                    'address': s['address'],
                    'latitude': s['latitude'],
                    'longitude': s['longitude'],
                    'phone': s['phone'],
                    'services': s['services'],
                    'rating': s.get('rating', 4.5),
                    'reviews_count': s.get('reviews_count', 0),
                }
            )
            if created:
                shops_created += 1
            
            # Create mechanics for this shop
            for mech_data in s.get('mechanics', []):
                mechanic, mech_created = Mechanic.objects.get_or_create(
                    name=mech_data['name'],
                    shop=shop,
                    defaults={
                        'certification': mech_data.get('certification', 'Certified Auto Technician'),
                        'rating': mech_data.get('rating', 4.5),
                        'reviews_count': mech_data.get('reviews_count', 0),
                        'is_available': True,
                    }
                )
                if mech_created:
                    mechanics_created += 1
        
        self.stdout.write(self.style.SUCCESS(
            f'Seeded {shops_created} shops and {mechanics_created} mechanics'
        ))
