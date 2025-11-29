# ✅ Step-by-Step: Fix "API key is invalid or Maps JavaScript API is not enabled"

## Step 1: Verify Your API Key is Set

1. **Open:** `CLEAD_PROJECT/autoedge_project/settings.py`
2. **Find line 194** (around there)
3. **Check if it says:**
   ```python
   GOOGLE_MAPS_API_KEY = os.environ.get('GOOGLE_MAPS_API_KEY', 'YOUR_API_KEY_HERE')
   ```
   
   **If you see `'YOUR_API_KEY_HERE'`**, replace it with your actual key:
   ```python
   GOOGLE_MAPS_API_KEY = os.environ.get('GOOGLE_MAPS_API_KEY', 'AIzaSyB1234567890abcdefghijklmnopqrstuvwxyz')
   ```
   (Replace with your actual key)

## Step 2: Get/Create Your API Key

### If you DON'T have an API key yet:

1. **Go to:** https://console.cloud.google.com/
2. **Create or select a project**
3. **Enable the APIs:**
   - Go to "APIs & Services" → "Library"
   - Search for "Maps JavaScript API" → Click it → Click "ENABLE"
   - Search for "Places API" → Click it → Click "ENABLE"
4. **Create API Key:**
   - Go to "APIs & Services" → "Credentials"
   - Click "Create Credentials" → "API Key"
   - Copy the key (starts with `AIza...`)
5. **Enable Billing:**
   - Go to "Billing"
   - Link a billing account (required, but $200/month free credit)

### If you ALREADY have an API key:

1. **Go to:** https://console.cloud.google.com/
2. **Navigate to:** APIs & Services → Credentials
3. **Click on your API key**
4. **Verify:**
   - The key is active
   - No restrictions blocking localhost (or set to "None" for testing)

## Step 3: Enable the Required APIs

**This is CRITICAL - the APIs must be enabled!**

1. **Go to:** https://console.cloud.google.com/apis/library
2. **Search and enable each:**

   **Maps JavaScript API:**
   - Search: "Maps JavaScript API"
   - Click on it
   - Click "ENABLE" button
   - Wait for confirmation

   **Places API:**
   - Search: "Places API"
   - Click on it
   - Click "ENABLE" button
   - Wait for confirmation

3. **Verify they're enabled:**
   - Go to "APIs & Services" → "Enabled APIs"
   - You should see both APIs listed

## Step 4: Test Your API Key

1. **Open this URL in your browser** (replace YOUR_KEY with your actual key):
   ```
   https://maps.googleapis.com/maps/api/js?key=YOUR_KEY
   ```

2. **What you should see:**
   - ✅ **Valid key:** JavaScript code (long text starting with `(function()`)
   - ❌ **Invalid key:** Error message like "This API key is not authorized"

3. **If invalid:**
   - Double-check you copied the entire key
   - Make sure there are no extra spaces
   - Verify the key exists in Google Cloud Console

## Step 5: Update Your Settings

1. **Open:** `CLEAD_PROJECT/autoedge_project/settings.py`
2. **Find line 194:**
   ```python
   GOOGLE_MAPS_API_KEY = os.environ.get('GOOGLE_MAPS_API_KEY', 'YOUR_API_KEY_HERE')
   ```
3. **Replace `'YOUR_API_KEY_HERE'` with your actual key:**
   ```python
   GOOGLE_MAPS_API_KEY = os.environ.get('GOOGLE_MAPS_API_KEY', 'AIzaSyB1234567890abcdefghijklmnopqrstuvwxyz')
   ```
4. **Save the file**

## Step 6: Restart and Test

1. **Stop your Django server** (Ctrl+C)
2. **Start it again:**
   ```bash
   python manage.py runserver
   ```
3. **Check the terminal output:**
   - Should see: `✅ Google Maps API key loaded (length: XX)`
   - If you see warning, the key isn't being read
4. **Refresh your browser**
5. **Check browser console (F12):**
   - Should see: "Google Maps API Key Status: Loaded (XX chars)"

## Step 7: Fix API Key Restrictions (If Still Not Working)

If the key is valid but still not working:

1. **Go to:** Google Cloud Console → APIs & Services → Credentials
2. **Click on your API key**
3. **Under "Application restrictions":**
   - Select "HTTP referrers (web sites)"
   - Add: `http://localhost:*`
   - Add: `http://127.0.0.1:*`
   - OR set to "None" for testing
4. **Click "SAVE"**
5. **Wait 1-2 minutes**
6. **Refresh your browser**

## Quick Checklist

- [ ] API key is set in settings.py (not 'YOUR_API_KEY_HERE')
- [ ] Maps JavaScript API is enabled
- [ ] Places API is enabled
- [ ] Billing is enabled on Google Cloud project
- [ ] API key is valid (tested in browser)
- [ ] Django server restarted after adding key
- [ ] Browser refreshed
- [ ] API key restrictions allow localhost (or set to None)

## Still Not Working?

1. **Check browser console (F12 → Console)** for exact error
2. **Check Django server terminal** for warnings
3. **Verify the API key works** by testing the URL directly
4. **Make sure you waited** a few minutes after enabling APIs (they take time to activate)

