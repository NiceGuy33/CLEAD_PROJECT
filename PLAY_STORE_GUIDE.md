# Play Store Publishing Guide for AutoEdge

## Step 1: Create a Google Play Developer Account

1. Go to [Google Play Console](https://play.google.com/console/)
2. Sign in with your Google account (create one if needed)
3. Pay the one-time registration fee ($25 USD)
4. Fill in account details (organization or personal)
5. Accept the Google Play Developer Agreement

## Step 2: Create Your App in Play Console

1. Click "Create app"
2. App name: "AutoEdge" (or your chosen name)
3. Default language: English (or your target language)
4. App or game: Select "App"
5. Category: "Automotive"
6. Content rating: Complete questionnaire (location data: Yes, user info: Yes)
7. Target audience: 13+

## Step 3: Prepare App Assets

You will need:

### 1. App Icon
- 512 x 512 px PNG or JPEG
- Safe zone: inner 48 dp (96 px at 2x density)
- No rounded corners in the image; Play Store adds them

### 2. Screenshots (minimum 2, up to 8)
- Minimum 1080 x 1920 px (phone portrait)
- Show key features: finding shops, viewing bookings, making reservations
- Use actual app screenshots or custom graphics
- Text captions help explain features

### 3. Feature Graphic
- 1024 x 500 px PNG or JPEG
- Highlights main app feature (finding repair shops nearby)

### 4. Short Description (80 characters max)
Example:
```
Find nearby repair shops and book services instantly
```

### 5. Full Description (4000 characters max)
Example:
```
AutoEdge helps vehicle owners locate nearby repair shops and mechanics 
when their vehicle needs service. 

Features:
- Find repair shops near your location
- View shop details: address, phone, services offered
- Browse available mechanics and their ratings
- Book service appointments instantly
- Track your bookings and service history
- Easy-to-use interface optimized for on-the-go access

Whether you need an emergency roadside repair, tire service, battery 
replacement, or general maintenance, AutoEdge connects you with qualified 
professionals in your area.

Download now and get reliable service whenever you need it.
```

### 6. Privacy Policy (URL)
Create a simple privacy policy hosted on your website or a service like Termly, Privacypolicies.com:

```
Privacy Policy - AutoEdge

Last updated: November 2025

1. Information We Collect
   - Location data (to find nearby shops)
   - Account information (username, email)
   - Booking history and service preferences

2. How We Use Your Data
   - To provide location-based shop search
   - To manage bookings and notifications
   - To improve the app

3. Data Protection
   - All data is encrypted in transit (HTTPS)
   - Passwords are securely hashed
   - We do not sell or share personal data with third parties

4. Contact Us
   - Email: support@yourdomain.com

5. Changes to Policy
   - We reserve the right to update this policy
   - Users will be notified of major changes
```

Host this on a website and provide the HTTPS URL in Play Console.

### 7. Content Rating Form
Answer questions about:
- Location tracking (Yes)
- Personal information (Yes)
- User-generated content (No)
- Payment methods (No, for MVP)
- Ads (No)

Play Store will assign an age rating (e.g., 3+, 12+, 16+, 18+)

## Step 4: Build Signed APK/AAB

### Option A: Using GitHub Actions (Automated)

1. Create a keystore (one-time):
   ```powershell
   keytool -genkey -v -keystore autoedge.jks -alias autoedge -keyalg RSA -keysize 2048 -validity 10000
   ```
   - When prompted, enter:
     - Keystore password: (e.g., `MySecurePassword123!`)
     - Key password: (same or different)
     - Name, organization, country info: fill as desired

2. Encode keystore to base64:
   ```powershell
   [Convert]::ToBase64String([IO.File]::ReadAllBytes("autoedge.jks")) | Out-Clipboard
   ```

3. In your GitHub repo, go to Settings > Secrets and variables > Actions
   - Click "New repository secret"
   - Add these secrets:
     - `KEYSTORE_BASE64`: paste the base64 keystore
     - `KEYSTORE_PASSWORD`: your keystore password
     - `KEY_PASSWORD`: your key password
     - `KEY_ALIAS`: `autoedge` (or whatever you set in keytool)

4. Push to main branch and GitHub Actions will build the signed AAB automatically
   - Find it in Actions > Build Flutter AAB > artifacts

### Option B: Manual Build Locally

1. In the Flutter mobile project, create `android/key.properties`:
   ```properties
   storePassword=MySecurePassword123!
   keyPassword=MySecurePassword123!
   keyAlias=autoedge
   storeFile=keystore.jks
   ```

2. Copy your keystore file to `android/app/keystore.jks`

3. Build the signed AAB:
   ```powershell
   cd autoedge_mobile
   flutter build appbundle --release
   ```

4. Output: `build/app/outputs/bundle/release/app-release.aab`

## Step 5: Upload to Play Console

1. In Play Console, go to your app > Release > Production (or Internal Testing first)
2. Click "Create new release"
3. Upload the .aab file (drag and drop or browse)
4. Review the app details:
   - App name
   - Icon, screenshots, feature graphic
   - Short and full descriptions
   - Privacy policy URL
   - Category, content rating

5. Fill required fields:
   - "Target countries/regions": Select where you want to launch (e.g., US, UK, Canada)
   - "Roll-out percentage": Start with 10% (staged rollout) to monitor crashes before 100% rollout

6. Review the **Content rating** questionnaire

7. Accept the **Declaration** (your app complies with US export laws, Google Play policies, etc.)

8. Click "Review release" → "Start rollout to Production"

## Step 6: Testing Before Release

1. **Internal Testing** (Recommended first):
   - Invite 10-50 internal testers (use Google Groups email)
   - Wait 1-2 hours for the build to process
   - Testers install via a shareable link and test

2. **Closed Testing** (Optional):
   - Invite a larger group of trusted users

3. **Open Testing** (Beta):
   - Public beta; anyone can opt-in to test

## Step 7: Monitor & Update

After publishing:
- Check Google Play Console Dashboard for:
  - Crash reports & ANRs (Application Not Responding)
  - User reviews and ratings
  - Install and uninstall trends
  - API quotas (especially Google Maps)
- Respond to user reviews (even negative ones) to show you care
- Fix bugs in new releases

## Checklist

- [ ] Create Google Play Developer account (paid)
- [ ] Create app listing in Play Console
- [ ] Prepare 512x512 icon PNG
- [ ] Create 2+ screenshots (1080x1920)
- [ ] Create 1024x500 feature graphic
- [ ] Write short (80 char) and full descriptions (4000 char max)
- [ ] Create and host privacy policy (HTTPS URL)
- [ ] Complete content rating questionnaire
- [ ] Generate keystore (keytool or Android Studio)
- [ ] Add keystore secrets to GitHub (KEYSTORE_BASE64, passwords, alias)
- [ ] Build signed AAB (GitHub Actions or locally)
- [ ] Upload .aab to Play Console
- [ ] Review all app details
- [ ] Start internal testing (1-2 hours wait)
- [ ] Get feedback and fix critical issues
- [ ] Stage rollout at 10% then increase
- [ ] Monitor crashes, reviews, and analytics

## Estimated Timeline

- Setup (keytool, CI/secrets): 30 min
- Asset creation (icon, screenshots, descriptions): 1-2 hours
- Internal testing & fixes: 2-5 days
- Staged rollout to 100%: 2-7 days
- Total before public availability: 1-2 weeks

## Cost

- Google Play Developer Account: $25 USD (one-time)
- Hosting (backend): $0-30/month (Render free tier or DigitalOcean $5/month)
- Google Maps API: Free tier covers ~25k requests/month; monitor billing

## Common Issues & Fixes

| Issue | Solution |
|-------|----------|
| "App signing key not set up" | Ensure `android/key.properties` is properly formatted and `keystore.jks` is in `android/app/` |
| "Build fails: signature invalid" | Verify keystore password and key alias match in `key.properties` |
| "Play Console won't accept AAB" | Ensure AAB is built with `flutter build appbundle --release`, not APK |
| "App crashes on launch" | Check logcat: `flutter logs`. Fix and rebuild. Test on internal track first. |
| Crashes/ANR reports after release | Prioritize fixes, release patch, monitor new users opt-in to the update |

---

Good luck shipping AutoEdge! 🚗🚀
