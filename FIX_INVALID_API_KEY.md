# 🔧 Fix: "Your API key is invalid or Maps JavaScript API is not enabled"

## ✅ Good News: Your API Key is Being Read!

The error changed from "not configured" to "invalid or not enabled" - this means:
- ✅ Your API key IS in settings.py
- ✅ Django IS reading it
- ❌ But the key is either invalid OR the APIs aren't enabled

## Step-by-Step Fix

### Step 1: Verify Your API Key is Valid

1. **Open:** `CLEAD_PROJECT/autoedge_project/settings.py`
2. **Find line 213** (around there)
3. **Check what your key looks like:**
   - Should start with `AIza`
   - Should be about 39 characters long
   - Should be inside single quotes: `'AIzaSyB...'`

### Step 2: Test Your API Key Directly

1. **Copy your API key** from settings.py
2. **Open this URL in your browser** (replace YOUR_KEY with your actual key):
   ```
   https://maps.googleapis.com/maps/api/js?key=YOUR_KEY
   ```

**What you should see:**
- ✅ **Valid key:** JavaScript code (long text starting with `(function()`)
- ❌ **Invalid key:** Error message like "This API key is not authorized"

### Step 3: Enable the Required APIs

**This is CRITICAL - the APIs MUST be enabled!**

1. **Go to:** https://console.cloud.google.com/apis/library
2. **Search and enable EACH of these:**

   **Maps JavaScript API:**
   - Search: "Maps JavaScript API"
   - Click on it
   - Click the big blue **"ENABLE"** button
   - Wait for confirmation ✅

   **Places API:**
   - Search: "Places API"  
   - Click on it
   - Click the big blue **"ENABLE"** button
   - Wait for confirmation ✅

3. **Verify they're enabled:**
   - Go to: https://console.cloud.google.com/apis/dashboard
   - Under "Enabled APIs" you should see:
     - ✅ Maps JavaScript API
     - ✅ Places API

### Step 4: Enable Billing (Required!)

Google Maps requires billing to be enabled (but gives $200/month free credit):

1. **Go to:** https://console.cloud.google.com/billing
2. **Link a billing account** to your project
3. **Add a payment method** (credit card required)
4. **Note:** You won't be charged unless you exceed the free tier

### Step 5: Check API Key Restrictions

1. **Go to:** https://console.cloud.google.com/apis/credentials
2. **Click on your API key**
3. **Check "Application restrictions":**
   - If set to "HTTP referrers", add:
     - `http://localhost:*`
     - `http://127.0.0.1:*`
   - OR set to "None" for testing (not recommended for production)

4. **Check "API restrictions":**
   - Should include:
     - Maps JavaScript API
     - Places API
   - OR set to "Don't restrict key" for testing

### Step 6: Wait and Restart

1. **Wait 2-3 minutes** after enabling APIs (they need time to activate)
2. **Restart your Django server:**
   - Stop: Ctrl+C
   - Start: `python manage.py runserver`
3. **Refresh your browser**

## Quick Checklist

- [ ] API key starts with `AIza`
- [ ] API key is about 39 characters
- [ ] Maps JavaScript API is ENABLED
- [ ] Places API is ENABLED
- [ ] Billing is ENABLED
- [ ] API key restrictions allow localhost (or set to None)
- [ ] Waited 2-3 minutes after enabling APIs
- [ ] Server restarted
- [ ] Browser refreshed

## Still Not Working?

### Check Browser Console (F12)
Look for specific error messages that will tell you exactly what's wrong:
- "InvalidKeyMapError" = Invalid API key
- "ApiNotActivatedMapError" = APIs not enabled
- "RefererNotAllowedMapError" = Domain restrictions blocking it
- "Billing" error = Billing not enabled

### Common Issues:

**Issue:** "InvalidKeyMapError"
- **Fix:** Double-check you copied the entire key correctly
- **Fix:** Make sure there are no extra spaces or characters

**Issue:** "ApiNotActivatedMapError"  
- **Fix:** Enable Maps JavaScript API and Places API
- **Fix:** Wait a few minutes after enabling

**Issue:** "RefererNotAllowedMapError"
- **Fix:** Add localhost to API key restrictions
- **Fix:** Or set restrictions to "None" for testing

**Issue:** Billing error
- **Fix:** Enable billing on your Google Cloud project

## Test Your Setup

After making changes, test your API key again:
```
https://maps.googleapis.com/maps/api/js?key=YOUR_KEY
```

If you see JavaScript code, your key is valid and APIs are enabled!

