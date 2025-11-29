# 🔧 Fix: Google Maps API Key Not Configured

## Quick Fix (Choose One Method)

### Method 1: Create .env File (Recommended)

1. **Create a file named `.env`** in the `CLEAD_PROJECT` folder
   - Location: `CLEAD_PROJECT/.env` (same folder as `manage.py`)

2. **Add this line to the file:**
   ```
   GOOGLE_MAPS_API_KEY=your_actual_api_key_here
   ```
   
   Replace `your_actual_api_key_here` with your actual Google Maps API key

3. **Example:**
   ```
   GOOGLE_MAPS_API_KEY=AIzaSyB1234567890abcdefghijklmnopqrstuvwxyz
   ```

4. **Save the file**

5. **Restart your Django server:**
   - Stop the server (Ctrl+C)
   - Run: `python manage.py runserver`
   - Refresh your browser

### Method 2: Add Directly to settings.py (Temporary)

1. **Open:** `CLEAD_PROJECT/autoedge_project/settings.py`

2. **Find line 193** (around there):
   ```python
   GOOGLE_MAPS_API_KEY = os.environ.get('GOOGLE_MAPS_API_KEY', '')
   ```

3. **Change it to:**
   ```python
   GOOGLE_MAPS_API_KEY = 'your_actual_api_key_here'
   ```

4. **Save and restart server**

## How to Get Your API Key

1. Go to: https://console.cloud.google.com/
2. Create/select a project
3. Enable APIs:
   - Maps JavaScript API
   - Places API
4. Create API Key:
   - APIs & Services → Credentials → Create Credentials → API Key
5. Copy the key (starts with `AIza...`)

## Verify It's Working

1. **Check browser console** (F12 → Console tab)
   - You should see: "Google Maps API Key Status: Loaded (XX chars)"
   - If you see "NOT SET", the key isn't being loaded

2. **Check Django server output**
   - When you start the server, you should see:
     - ✅ "Google Maps API key loaded (length: XX)"
   - If you see ⚠️ "WARNING: GOOGLE_MAPS_API_KEY is not set!", the .env file isn't being read

## Common Issues

### Issue: Still shows "not configured" after adding key

**Solutions:**
- ✅ Make sure `.env` file is in `CLEAD_PROJECT/` folder (same as `manage.py`)
- ✅ Make sure there are NO spaces around the `=` sign: `GOOGLE_MAPS_API_KEY=key` (not `GOOGLE_MAPS_API_KEY = key`)
- ✅ Make sure you RESTARTED the Django server after adding the key
- ✅ Check the file is named exactly `.env` (not `.env.txt` or `env`)

### Issue: Server shows warning but key is in .env

**Solutions:**
- ✅ Make sure `python-dotenv` is installed: `pip install python-dotenv`
- ✅ Check `.env` file is in the correct location
- ✅ Make sure there are no quotes around the key value in .env file

### Issue: Key is set but map still doesn't load

**Solutions:**
- ✅ Verify the API key is valid (test it in browser)
- ✅ Make sure Maps JavaScript API is enabled
- ✅ Make sure Places API is enabled
- ✅ Make sure billing is enabled on Google Cloud project
- ✅ Check browser console for specific error messages

## File Structure Should Look Like:

```
CLEAD_PROJECT/
├── .env                    ← CREATE THIS FILE HERE
├── manage.py
├── autoedge_project/
│   └── settings.py
├── autojobs/
└── ...
```

## Still Having Issues?

1. Open browser console (F12)
2. Check what error message appears
3. Check Django server terminal for warnings
4. Verify the API key works by testing it directly

