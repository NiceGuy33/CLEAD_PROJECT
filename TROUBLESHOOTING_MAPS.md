# 🔧 Troubleshooting: "This page didn't load Google Maps correctly"

## Common Causes & Solutions

### 1. ❌ Invalid API Key

**Symptoms:**
- Error message: "InvalidKeyMapError" or "ApiNotActivatedMapError"
- Map doesn't load

**Solution:**
1. Verify your API key is correct (no extra spaces, complete key)
2. Check in Google Cloud Console that the key exists
3. Make sure you copied the entire key

### 2. ❌ API Not Enabled

**Symptoms:**
- Error about API not being activated
- Map doesn't load

**Solution:**
1. Go to Google Cloud Console → APIs & Services → Library
2. Search for and enable:
   - **Maps JavaScript API** (required)
   - **Places API** (required for search)
3. Wait a few minutes for changes to propagate
4. Refresh your page

### 3. ❌ API Key Restrictions Blocking Localhost

**Symptoms:**
- Works in production but not on localhost
- Error: "RefererNotAllowedMapError"

**Solution:**
1. Go to Google Cloud Console → APIs & Services → Credentials
2. Click on your API key
3. Under "Application restrictions" → "HTTP referrers"
4. Add these referrers:
   - `http://localhost:*`
   - `http://127.0.0.1:*`
   - `http://localhost:8000/*`
   - `http://127.0.0.1:8000/*`
5. Save and wait a few minutes
6. Refresh your page

**OR** for testing only:
- Set "Application restrictions" to "None" (not recommended for production)

### 4. ❌ Billing Not Enabled

**Symptoms:**
- Error mentions billing
- Map doesn't load

**Solution:**
1. Go to Google Cloud Console → Billing
2. Link a billing account to your project
3. Note: Google provides $200/month free credit
4. Refresh your page

### 5. ❌ Wrong API Key Format

**Symptoms:**
- Key looks wrong
- Map doesn't load

**Solution:**
- Google Maps API keys should start with `AIza`
- They are typically 39 characters long
- Example: `AIzaSyB1234567890abcdefghijklmnopqrstuvwxyz`

## Quick Diagnostic Steps

### Step 1: Check Browser Console
1. Press **F12** to open Developer Tools
2. Click **Console** tab
3. Look for error messages
4. Check what it says about the API key

### Step 2: Check Django Server Terminal
When you start the server, you should see:
- ✅ `Google Maps API key loaded (length: XX)` - Good!
- ⚠️ `WARNING: GOOGLE_MAPS_API_KEY is not configured!` - Key not set

### Step 3: Test API Key Directly
Open this URL in your browser (replace YOUR_KEY):
```
https://maps.googleapis.com/maps/api/js?key=YOUR_KEY
```

**If valid:** You'll see JavaScript code
**If invalid:** You'll see an error message

### Step 4: Verify Settings
Check `CLEAD_PROJECT/autoedge_project/settings.py` line 194:
```python
GOOGLE_MAPS_API_KEY = os.environ.get('GOOGLE_MAPS_API_KEY', 'YOUR_API_KEY_HERE')
```

Make sure `'YOUR_API_KEY_HERE'` is replaced with your actual key.

## Still Not Working?

1. **Clear browser cache** and refresh
2. **Restart Django server** completely
3. **Check Google Cloud Console** for any error messages
4. **Try in incognito/private browser window**
5. **Check if other Google services work** (to rule out network issues)

## Need More Help?

Check the browser console (F12 → Console) for the exact error message and share it for more specific help.

