# Google Maps API Setup Guide

## Quick Setup

To fix the "This page can't load Google Maps correctly" error, you need to configure a Google Maps API key.

### Step 1: Get a Google Maps API Key

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select an existing one
3. Enable the following APIs:
   - **Maps JavaScript API** (required for the map)
   - **Places API** (required for location search)
4. Go to "Credentials" → "Create Credentials" → "API Key"
5. Copy your API key

### Step 2: Configure the API Key

**Option A: Environment Variable (Recommended)**
```bash
# Add to your .env file
GOOGLE_MAPS_API_KEY=your_actual_api_key_here
```

**Option B: Direct in settings.py (Not recommended for production)**
```python
# In autoedge_project/settings.py
GOOGLE_MAPS_API_KEY = 'your_actual_api_key_here'
```

### Step 3: Enable Billing

Google Maps requires billing to be enabled on your Google Cloud project:
1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Navigate to "Billing"
3. Link a billing account to your project

**Note:** Google provides $200 free credit per month for Maps API usage, which covers most small to medium applications.

### Step 4: Restrict Your API Key (Recommended for Production)

1. Go to "Credentials" in Google Cloud Console
2. Click on your API key
3. Under "API restrictions", select "Restrict key"
4. Choose "Maps JavaScript API" and "Places API"
5. Under "Application restrictions", add your domain (e.g., `yourdomain.com`)

### Step 5: Restart Your Django Server

After adding the API key, restart your Django development server:
```bash
python manage.py runserver
```

## Troubleshooting

### Error: "This page can't load Google Maps correctly"

**Common causes:**
1. ❌ API key is missing or empty
2. ❌ Maps JavaScript API is not enabled
3. ❌ Places API is not enabled
4. ❌ Billing is not enabled on the project
5. ❌ API key restrictions block your domain
6. ❌ Invalid API key

**Solutions:**
- Check that `GOOGLE_MAPS_API_KEY` is set in your environment or settings
- Verify APIs are enabled in Google Cloud Console
- Ensure billing is enabled
- Check API key restrictions allow your domain
- Verify the API key is correct (no extra spaces or characters)

### Testing Your API Key

You can test your API key by visiting:
```
https://maps.googleapis.com/maps/api/js?key=YOUR_API_KEY
```

If the key is valid, you'll see JavaScript code. If invalid, you'll see an error message.

## Cost Information

- **Free Tier:** $200 credit per month
- **Maps JavaScript API:** $7 per 1,000 requests (after free tier)
- **Places API:** Varies by request type

For most development and small applications, the free tier is sufficient.

## Security Notes

⚠️ **Never commit your API key to version control!**

- Use environment variables
- Add `.env` to `.gitignore`
- Use different keys for development and production
- Restrict API keys to specific domains/IPs in production

