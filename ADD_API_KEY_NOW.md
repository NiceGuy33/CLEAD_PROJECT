# ⚡ QUICK FIX - Add Your API Key Now

## The .env file has been created! Now add your key:

### Method 1: Edit .env File (Recommended)

1. **Open the file:** `CLEAD_PROJECT/.env`
2. **Find this line:**
   ```
   GOOGLE_MAPS_API_KEY=YOUR_API_KEY_HERE
   ```
3. **Replace `YOUR_API_KEY_HERE` with your actual key:**
   ```
   GOOGLE_MAPS_API_KEY=AIzaSyB1234567890abcdefghijklmnopqrstuvwxyz
   ```
4. **Save the file**
5. **Restart your Django server** (Ctrl+C, then `python manage.py runserver`)

### Method 2: Add Directly to settings.py (Faster for Testing)

1. **Open:** `CLEAD_PROJECT/autoedge_project/settings.py`
2. **Find line 196** (around there):
   ```python
   # GOOGLE_MAPS_API_KEY = 'YOUR_ACTUAL_API_KEY_HERE'
   ```
3. **Uncomment and add your key:**
   ```python
   GOOGLE_MAPS_API_KEY = 'AIzaSyB1234567890abcdefghijklmnopqrstuvwxyz'
   ```
4. **Save and restart server**

## Don't Have an API Key Yet?

1. Go to: https://console.cloud.google.com/
2. Create/select a project
3. Enable APIs:
   - Maps JavaScript API
   - Places API
4. Create API Key:
   - APIs & Services → Credentials → Create Credentials → API Key
5. Copy the key (starts with `AIza...`)
6. Enable billing (required, but $200/month free credit)

## After Adding the Key:

1. ✅ Restart Django server
2. ✅ Refresh browser
3. ✅ Check server terminal - should see: "✅ Google Maps API key loaded"
4. ✅ Map should now work!

