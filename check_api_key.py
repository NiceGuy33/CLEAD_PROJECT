#!/usr/bin/env python
"""
Quick script to check if Google Maps API key is configured correctly.
Run this from the CLEAD_PROJECT directory: python check_api_key.py
"""
import os
import sys
from pathlib import Path
from dotenv import load_dotenv

# Get project root
BASE_DIR = Path(__file__).resolve().parent
env_path = BASE_DIR / '.env'

print("=" * 60)
print("Google Maps API Key Configuration Check")
print("=" * 60)
print()

# Check if .env file exists
if env_path.exists():
    print("✅ .env file found at:", env_path)
    load_dotenv(dotenv_path=env_path)
else:
    print("❌ .env file NOT found at:", env_path)
    print("   Please create a .env file in the CLEAD_PROJECT directory")
    print()

# Check environment variable
api_key = os.environ.get('GOOGLE_MAPS_API_KEY', '')
if api_key:
    # Mask the key for security (show first 10 and last 4 chars)
    masked_key = api_key[:10] + '...' + api_key[-4:] if len(api_key) > 14 else '***'
    print(f"✅ GOOGLE_MAPS_API_KEY found: {masked_key}")
    print(f"   Full key length: {len(api_key)} characters")
    
    # Basic validation
    if api_key.startswith('AIza'):
        print("✅ Key format looks correct (starts with 'AIza')")
    else:
        print("⚠️  Key format might be incorrect (should start with 'AIza')")
else:
    print("❌ GOOGLE_MAPS_API_KEY is NOT set")
    print()
    print("To fix this:")
    print("1. Create a .env file in CLEAD_PROJECT/ directory")
    print("2. Add this line: GOOGLE_MAPS_API_KEY=your_actual_key_here")
    print("3. Restart your Django server")

print()
print("=" * 60)
print("Next steps:")
print("1. If key is missing, add it to .env file")
print("2. Restart Django server: python manage.py runserver")
print("3. Refresh your browser")
print("=" * 60)

