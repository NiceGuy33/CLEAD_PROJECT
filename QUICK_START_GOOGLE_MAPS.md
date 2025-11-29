# Quick Start: Add Google Maps API Key

## 🚀 Fast Setup (2 minutes)

### Step 1: Get Your API Key

1. **Visit Google Cloud Console**: https://console.cloud.google.com/
2. **Create/Select Project**: Create a new project or select existing
3. **Enable APIs**:
   - Go to "APIs & Services" → "Library"
   - Search and enable: **"Maps JavaScript API"**
   - Search and enable: **"Places API"**
4. **Create API Key**:
   - Go to "APIs & Services" → "Credentials"
   - Click "Create Credentials" → "API Key"
   - Copy your API key (looks like: `AIzaSy...`)

### Step 2: Add API Key to Your Project

**Option A: Create .env file (Recommended)**

1. In your project root (`CLEAD_PROJECT/`), create a file named `.env`
2. Add this line:
   ```
   GOOGLE_MAPS_API_KEY=your_actual_api_key_here
   ```
   Replace `your_actual_api_key_here` with the key you copied

**Option B: Add directly to settings.py (Quick test only)**

1. Open `autoedge_project/settings.py`
2. Find the line: `GOOGLE_MAPS_API_KEY = os.environ.get('GOOGLE_MAPS_API_KEY', '')`
3. Change it to: `GOOGLE_MAPS_API_KEY = 'your_actual_api_key_here'`

### Step 3: Enable Billing (Required)

⚠️ **Important**: Google Maps requires billing to be enabled (but gives $200/month free credit)

1. In Google Cloud Console, go to "Billing"
2. Link a billing account (credit card required, but you won't be charged unless you exceed free tier)
3. The free tier covers most small applications

### Step 4: Restart Server

```bash
# Stop your server (Ctrl+C) and restart:
python manage.py runserver
```

## ✅ Done!

Your map should now load correctly. If you still see errors, check:

- ✅ API key is correct (no extra spaces)
- ✅ Maps JavaScript API is enabled
- ✅ Places API is enabled  
- ✅ Billing is enabled
- ✅ Server was restarted after adding the key

## 🔒 Security Note

**Never commit your `.env` file to Git!** It should already be in `.gitignore`.

For production, use environment variables or a secrets manager.

