# CONNECT Android wrapper (API 27+)

This is now a simple Android WebView app. It opens the same CONNECT website that you use on your laptop. The website contains the actual messaging interface and backend connection; the Android app is only a compact app shell around it.

## 1. Set your website URL

Open `app/build.gradle.kts` and replace:

`https://YOUR-CONNECT-WEBSITE.example/`

with your real deployed HTTPS website URL. Keep the quotation marks.

You must deploy the backend/web app first. A placeholder URL will not work. Do not use `localhost` in the APK: on a phone, localhost means the phone itself.

## 2. Get the APK without Android Studio

The ZIP includes `.github/workflows/android-apk.yml`, which builds the APK on GitHub's servers.

1. Create a GitHub repository and upload/push the complete CONNECT folder.
2. In GitHub, open **Actions** and select **Build CONNECT Android APK**.
3. Press **Run workflow** (or let the workflow run after pushing).
4. Open the completed run.
5. Under **Artifacts**, download `CONNECT-Android-APK`.
6. Extract it; the file is `app-debug.apk`.
7. Transfer it to your Android phone and install it. Allow installation from that source if Android asks.

No Android Studio installation or Gradle sync is required on your computer. GitHub builds it in the cloud.

## Features of this wrapper

- Opens the CONNECT web app directly inside the Android app.
- Supports browser storage/session cookies.
- Supports microphone permission for web voice-note recording.
- Supports file picker uploads where the website requests them.
- Android Back navigates within the web page.

## Compatibility and limitations

- Minimum Android version: API 27 (Android 8.1).
- The phone needs internet access and the CONNECT site must use HTTPS.
- This wrapper does not add native background notifications or offline messaging.
- Keep the website/backend deployed; the APK does not contain the server.
- The APK produced by this workflow is a debug APK for testing, not a Play Store release-signed build.
