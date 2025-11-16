from django.core.management.base import BaseCommand
from autojobs.models import Shop


SAMPLE_SHOPS = [
    {
        'name': 'Joe Repair',
        'address': '123 Main St',
        'latitude': 40.712776,
        'longitude': -74.005974,
        'phone': '+1-555-0001',
        'services': ['towing', 'battery']
    },
    {
        'name': 'QuickFix Garage',
        'address': '45 Elm Road',
        'latitude': 40.713776,
        'longitude': -74.001974,
        'phone': '+1-555-0002',
        'services': ['tire_service', 'battery']
    },
]


class Command(BaseCommand):
    help = 'Seed sample shops into the DB (for development)'

    def handle(self, *args, **options):
        created = 0
        for s in SAMPLE_SHOPS:
            shop, _ = Shop.objects.get_or_create(
                name=s['name'],
                defaults={
                    'address': s['address'],
                    'latitude': s['latitude'],
                    'longitude': s['longitude'],
                    'phone': s['phone'],
                    'services': s['services'],
                }
            )
            created += 1
        self.stdout.write(self.style.SUCCESS(f'Seeded {created} shops'))
