# ✅ Complete Fix Steps - Follow These Exactly

## Step 1: Enable the Required APIs

### Go to Google Cloud Console → APIs & Services → Library

**Enable these APIs (click ENABLE button for each):**

1. **Maps JavaScript API**
   - Search: "Maps JavaScript API"
   - Click on it
   - Click big blue **"ENABLE"** button
   - Wait for ✅ confirmation

2. **Places API**
   - Search: "Places API"
   - Click on it
   - Click big blue **"ENABLE"** button
   - Wait for ✅ confirmation

3. **Geocoding API** (optional but recommended)
   - Search: "Geocoding API"
   - Click on it
   - Click big blue **"ENABLE"** button
   - Wait for ✅ confirmation

**Verify they're enabled:**
- Go to: APIs & Services → Dashboard
- Under "Enabled APIs" you should see all three listed

---

## Step 2: Check Your API Key

### Go to APIs & Services → Credentials

1. **Find your API key** in the list
2. **Click on it** to open details
3. **Copy the key** (starts with `AIza...`)
4. **Verify it in your code:**
   - Open: `CLEAD_PROJECT/autoedge_project/settings.py`
   - Find line 210 (around there)
   - Make sure it says: `GOOGLE_MAPS_API_KEY = 'YOUR_ACTUAL_KEY_HERE'`
   - Replace with your copied key if different
   - Save the file

---

## Step 3: Remove or Adjust API Key Restrictions

### In your API key settings (still in Credentials):

1. **Click on your API key** to edit it
2. **Under "Application restrictions":**
   - **Option A (Recommended for testing):**
     - Select "HTTP referrers (web sites)"
     - Click "ADD AN ITEM"
     - Add: `http://localhost/*`
     - Add: `http://127.0.0.1/*`
     - Add: `http://localhost:8000/*`
     - Add: `http://127.0.0.1:8000/*`
   
   - **Option B (Quick test only):**
     - Select "None" (no restrictions)
     - ⚠️ Only for testing - not secure for production

3. **Under "API restrictions":**
   - **Option A (Recommended):**
     - Select "Restrict key"
     - Check these APIs:
       - ✅ Maps JavaScript API
       - ✅ Places API
       - ✅ Geocoding API (if enabled)
   
   - **Option B (Quick test):**
     - Select "Don't restrict key"
     - ⚠️ Only for testing

4. **Click "SAVE"** at the bottom
5. **Wait 1-2 minutes** for changes to take effect

---

## Step 4: Enable Billing

### Go to Billing → Link a billing account

1. **Go to:** https://console.cloud.google.com/billing
2. **Click "Link a billing account"**
3. **Create or select a billing account**
4. **Add payment method** (credit card required)
5. **Note:** 
   - Google provides $200/month free credit
   - You won't be charged unless you exceed free tier
   - Most small apps stay within free tier

---

## Step 5: Wait and Restart

### ⏰ IMPORTANT: Wait 2-5 minutes after enabling APIs

Google needs time to activate the APIs. Don't skip this step!

1. **Wait 2-5 minutes** after enabling APIs
2. **Restart your Django server:**
   - Stop: Press `Ctrl+C` in terminal
   - Start: `python manage.py runserver`
3. **Check terminal output:**
   - Should see: `✅ Google Maps API key loaded: AIzaSyB...xyz`
   - Should see: `✅ API key format looks correct`
4. **Refresh your browser** (hard refresh: Ctrl+Shift+R)
5. **Check browser console (F12):**
   - Should see: `Google Maps API Key Status: Loaded (XX chars)`

---

## Step 6: Verify It's Working

### Test your API key directly:

1. **Copy your API key** from settings.py
2. **Open this URL in browser** (replace YOUR_KEY):
   ```
   https://maps.googleapis.com/maps/api/js?key=YOUR_KEY
   ```
3. **What you should see:**
   - ✅ **Valid:** JavaScript code (long text starting with `(function()`)
   - ❌ **Invalid:** Error message

---

## ✅ Complete Checklist

Before testing, make sure:

- [ ] Maps JavaScript API is **ENABLED**
- [ ] Places API is **ENABLED**
- [ ] Geocoding API is **ENABLED** (optional)
- [ ] API key is correct in settings.py (line 210)
- [ ] API key restrictions allow localhost (or set to None)
- [ ] API restrictions include required APIs (or set to None)
- [ ] Billing is **ENABLED** and linked
- [ ] **Waited 2-5 minutes** after enabling APIs
- [ ] Django server **restarted**
- [ ] Browser **refreshed** (hard refresh: Ctrl+Shift+R)
- [ ] API key tested in browser URL (shows JavaScript code)

---

## 🎯 Expected Result

After completing all steps:

- ✅ Django server shows: `✅ Google Maps API key loaded`
- ✅ Browser console shows: `Google Maps API Key Status: Loaded`
- ✅ Map loads and displays correctly
- ✅ No error messages

---

## 🚨 If Still Not Working

### Check browser console (F12 → Console):

Look for specific error messages:

- **"InvalidKeyMapError"** = API key is wrong
  - Fix: Copy key again from Google Cloud Console
  
- **"ApiNotActivatedMapError"** = APIs not enabled
  - Fix: Enable Maps JavaScript API and Places API
  
- **"RefererNotAllowedMapError"** = Domain restrictions blocking
  - Fix: Add localhost to HTTP referrers or set to None
  
- **"Billing" error** = Billing not enabled
  - Fix: Enable billing in Google Cloud Console

---

## 📝 Quick Reference Links

- **APIs Library:** https://console.cloud.google.com/apis/library
- **Credentials:** https://console.cloud.google.com/apis/credentials
- **Billing:** https://console.cloud.google.com/billing
- **Dashboard:** https://console.cloud.google.com/apis/dashboard

---

**Follow these steps in order, and the error will disappear!** ✅

