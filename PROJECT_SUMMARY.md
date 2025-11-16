# AutoEdge — Complete Project Summary

A production-ready mobile app + backend system to help vehicle owners find nearby repair shops and book services.

## Project Structure

```
CLEAD/
├── autoedge_project/          # Django backend
│   ├── autoedge_project/      # Settings, URLs, WSGI
│   ├── autojobs/              # App: Shop, Mechanic, Booking models + API
│   ├── requirements.txt        # Python dependencies
│   ├── Dockerfile             # Container image
│   ├── docker-compose.yml     # Web + Postgres stack
│   ├── .env.example           # Environment template
│   ├── .github/workflows/     # CI/CD
│   └── PLAY_STORE_GUIDE.md    # Publish instructions
├── autoedge_mobile/           # Flutter app
│   ├── lib/
│   │   ├── main.dart
│   │   ├── screens/           # HomeScreen, LoginScreen, BookingScreen, MapScreen, BookingsListScreen
│   │   └── services/          # ApiService, AuthService, HttpClient, CacheService
│   ├── pubspec.yaml           # Dependencies
│   └── README.md
└── CLEAD_env/                 # Python virtualenv
```

## Tech Stack

### Backend
- Django 5.2 + Django REST Framework (DRF)
- SimpleJWT for token authentication
- CORS headers enabled (configurable)
- PostgreSQL (with SQLite fallback for dev)
- Gunicorn + Docker deployment

### Mobile
- Flutter (Dart)
- google_maps_flutter for maps & markers
- flutter_secure_storage for JWT tokens
- url_launcher to open Google Maps directions
- intl for date/time formatting
- Cached responses + offline fallback

### DevOps
- GitHub Actions: automated AAB builds
- Docker Compose for local Postgres + Django
- Environment-driven configuration (no hardcoded secrets)

## Features Implemented

### Backend API (REST)
- GET `/api/shops/` — list all shops
- GET `/api/shops/nearby/?lat=...&lng=...&radius=...` — nearby search with Haversine distance
- GET `/api/mechanics/` — list mechanics (with shop info)
- POST/GET/PATCH `/api/bookings/` — create and manage bookings (auth required)
- POST `/api/token/` — JWT login (username/password)
- POST `/api/token/refresh/` — refresh expired token

### Mobile App
- **Home Screen**: find nearby shops, location permission
- **Shop List**: distance-sorted list, tap to see options
- **Options Per Shop**:
  - Open in Google Maps (directions)
  - View on map (google_maps_flutter with markers)
  - Create booking (date/time/service picker)
- **Login Screen**: JWT authentication with secure token storage
- **Bookings Screen**: list user's bookings
- **Caching**: offline-first nearby shops search
- **Auto-refresh**: 401 token refresh + retry (transparent to user)

### DevOps & Deployment
- Docker + docker-compose for easy local/prod setup
- Environment variables for all config (no secrets in code)
- Automated CI builds signed AAB via GitHub Actions
- Production security headers (HSTS, secure cookies, CORS control)
- Logging to stdout (container-friendly)

## How to Run Locally

### Backend

1. **Setup**:
   ```powershell
   cd C:\Users\coman\OneDrive\Desktop\CLEAD\autoedge_project
   python -m venv clead_env
   ..\clead_env\Scripts\Activate
   pip install -r requirements.txt
   ```

2. **Database** (SQLite for dev):
   ```powershell
   python manage.py migrate
   python manage.py createsuperuser
   python manage.py seed_shops
   ```

3. **Run server**:
   ```powershell
   python manage.py runserver
   ```
   Visit: http://127.0.0.1:8000/admin/

4. **Tests**:
   ```powershell
   python manage.py test autojobs
   ```

### Mobile

1. **Setup** (requires Flutter SDK):
   ```powershell
   cd C:\Users\coman\OneDrive\Desktop\CLEAD\autoedge_mobile
   flutter pub get
   ```

2. **Run**:
   - Android emulator: `flutter run`
   - Real device: update `baseUrl` in `lib/services/api_service.dart` to your machine's LAN IP

### Docker Compose

```powershell
cd autoedge_project
cp .env.example .env
# Edit .env with your values (SECRET_KEY, passwords, etc.)
docker compose up --build
```

This starts PostgreSQL and Django. Access at http://localhost:8000/

## API Examples

### Get Nearby Shops
```bash
curl "http://127.0.0.1:8000/api/shops/nearby/?lat=40.7128&lng=-74.0060&radius=5"
```

### Create Booking (with JWT)
```bash
# 1. Obtain token
TOKEN=$(curl -X POST http://127.0.0.1:8000/api/token/ \
  -d "username=testuser&password=testpass" | jq -r .access)

# 2. Create booking
curl -X POST http://127.0.0.1:8000/api/bookings/ \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "shop": 1,
    "service_type": "general_repair",
    "datetime": "2025-12-20T10:00:00Z"
  }'
```

## Production Deployment

### Backend

1. **Use Postgres** (not SQLite):
   ```bash
   DB_ENGINE=django.db.backends.postgresql
   DB_HOST=your-postgres-host
   DB_NAME=autoedge
   DB_USER=autoedge
   DB_PASSWORD=<secure-password>
   ```

2. **Deploy to Cloud** (e.g., Render, DigitalOcean):
   - Add environment variables in platform dashboard
   - Set `DJANGO_DEBUG=False`, `SECURE_SSL_REDIRECT=True`
   - Configure HTTPS (most platforms do this automatically)

3. **Command to run**:
   ```bash
   gunicorn autoedge_project.wsgi:application --bind 0.0.0.0:8000
   ```

### Mobile

1. **Build signed AAB**:
   ```bash
   flutter build appbundle --release
   # Output: build/app/outputs/bundle/release/app-release.aab
   ```

2. **Upload to Play Store** (see `PLAY_STORE_GUIDE.md`)

## Testing

### Backend Tests
```powershell
python manage.py test autojobs
```

Covers:
- Shop nearby search
- Booking creation and permissions
- JWT token obtain/refresh
- User can only see own bookings (staff exception)

### Manual Testing
- Create shops in admin: http://127.0.0.1:8000/admin/
- Test API endpoints with Postman or curl
- Test mobile app on emulator or device

## Next Steps

1. **Customize**:
   - Update app icon, colors, branding
   - Add mechanic ratings/reviews UI
   - Implement push notifications

2. **Scale**:
   - Migrate to PostGIS for true spatial queries
   - Add caching layer (Redis)
   - Implement search filtering by service type

3. **Publish**:
   - Follow `PLAY_STORE_GUIDE.md`
   - Create Google Play Developer account
   - Upload signed AAB and app assets
   - Launch! 🚀

## Files Checklist

| File | Purpose |
|------|---------|
| `autoedge_project/settings.py` | Django config (env-driven) |
| `autoedge_project/urls.py` | API routes + JWT endpoints |
| `autojobs/models.py` | Shop, Mechanic, Booking models |
| `autojobs/views.py` | DRF viewsets + nearby search |
| `autojobs/serializers.py` | API serializers |
| `autojobs/tests.py` | Unit tests |
| `autojobs/management/commands/seed_shops.py` | Populate sample data |
| `autojobs/admin.py` | Django admin registration |
| `requirements.txt` | Python dependencies |
| `Dockerfile` | Container image |
| `docker-compose.yml` | Multi-container stack |
| `.env.example` | Environment template |
| `.github/workflows/flutter-build.yml` | CI build workflow |
| `PLAY_STORE_GUIDE.md` | Publishing instructions |
| `autoedge_mobile/lib/main.dart` | Flutter entry point |
| `autoedge_mobile/lib/screens/*.dart` | UI screens |
| `autoedge_mobile/lib/services/*.dart` | API, auth, caching |
| `autoedge_mobile/pubspec.yaml` | Dependencies |

## Support & Troubleshooting

### Django Issues
- Migrations fail: `python manage.py makemigrations --empty autojobs --name fix_models`
- Import error: `pip install -r requirements.txt`
- CORS error: check `CORS_ALLOW_ALL_ORIGINS` in settings

### Flutter Issues
- `flutter` command not found: add Flutter SDK to PATH
- Build fails: `flutter clean && flutter pub get && flutter build appbundle`
- Google Maps not showing: add API key to Android manifest

### Deployment Issues
- Database connection: verify DB_HOST, DB_USER, DB_PASSWORD env vars
- HTTPS certificate: use Let's Encrypt (free) via cloud platform
- Play Store rejection: review app content rating, privacy policy, store listing

---

**Status**: MVP complete, ready for production deployment and Play Store launch! ✅
