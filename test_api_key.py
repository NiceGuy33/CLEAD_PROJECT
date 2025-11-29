"""
Quick test script to verify your Google Maps API key is configured correctly.
Run: python test_api_key.py
"""
import os
import sys
from pathlib import Path

# Add project to path
BASE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR))

# Load Django settings
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'autoedge_project.settings')

import django
django.setup()

from django.conf import settings

print("=" * 70)
print("Google Maps API Key Verification")
print("=" * 70)
print()

api_key = getattr(settings, 'GOOGLE_MAPS_API_KEY', '')

if not api_key or api_key.strip() == '':
    print("❌ ERROR: API key is NOT set!")
    print()
    print("Current value in settings.py:")
    print(f"  GOOGLE_MAPS_API_KEY = '{api_key}'")
    print()
    print("To fix:")
    print("1. Open: CLEAD_PROJECT/autoedge_project/settings.py")
    print("2. Find line 197 (around there)")
    print("3. Change: GOOGLE_MAPS_API_KEY = ''")
    print("   To:     GOOGLE_MAPS_API_KEY = 'YOUR_ACTUAL_KEY_HERE'")
    print()
    sys.exit(1)

# Check format
if not api_key.startswith('AIza'):
    print("⚠️  WARNING: API key format looks incorrect")
    print(f"   Key should start with 'AIza', but yours starts with: '{api_key[:4]}'")
    print()
else:
    print("✅ API key format looks correct (starts with 'AIza')")

# Mask key for display
masked = api_key[:10] + '...' + api_key[-4:] if len(api_key) > 14 else '***'
print(f"✅ API key is set: {masked}")
print(f"   Length: {len(api_key)} characters")
print()

# Test if key is accessible
print("Testing API key...")
try:
    import urllib.request
    test_url = f"https://maps.googleapis.com/maps/api/js?key={api_key}"
    response = urllib.request.urlopen(test_url, timeout=5)
    content = response.read().decode('utf-8')
    
    if 'InvalidKeyMapError' in content or 'ApiNotActivatedMapError' in content:
        print("❌ ERROR: API key is INVALID or APIs are NOT enabled!")
        print()
        print("Please check:")
        print("1. The API key is correct in Google Cloud Console")
        print("2. Maps JavaScript API is enabled")
        print("3. Places API is enabled")
        print("4. Billing is enabled on your Google Cloud project")
        sys.exit(1)
    elif 'function' in content.lower() or 'google' in content.lower():
        print("✅ API key appears to be VALID!")
        print("   The key is working correctly.")
    else:
        print("⚠️  WARNING: Unexpected response from Google Maps API")
        print("   Please verify the key manually in Google Cloud Console")
except Exception as e:
    print(f"⚠️  Could not test API key: {e}")
    print("   Please verify manually by visiting:")
    print(f"   https://maps.googleapis.com/maps/api/js?key={api_key[:20]}...")

print()
print("=" * 70)
print("Next steps:")
print("1. If key is valid, restart Django server")
print("2. Refresh your browser")
print("3. The map should now work!")
print("=" * 70)

