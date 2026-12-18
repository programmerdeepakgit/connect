

# CONNECT

**One account. One website. Your Android phone and laptop connected.**

CONNECT is a shared web application that can be opened from a laptop browser or inside a lightweight Android app.

## How CONNECT works

- **Android:** The Android app opens the CONNECT website inside a WebView.
- **Laptop:** Open the same website in Chrome, Edge, or another modern browser.
- **Backend:** The FastAPI server handles application requests and stores the app's data.
- **Messages:** Send and receive text messages.
- **Voice messages:** Record, send, and play voice messages.

Both devices need internet access and must use the same deployed CONNECT service.

> **Important:** The Android APK does not host the backend. You must deploy the website and backend before the Android app can connect to them.

## Current project scope

| Feature | Status |
|---|---|
| Shared website | Included |
| Android WebView app | Included |
| Laptop browser access | Included |
| Text messaging | Included |
| Voice messages | Included |
| Live voice calling | Not included |
| Find Device / location feature | Deferred |
| Background push notifications | Not included |

The in-app alert feature requires the receiving user to have CONNECT open and online. It is not a replacement for Android push notifications.

## Setup guide

### 1. Download the project

1. Open the CONNECT GitHub repository.
2. Select **Code → Download ZIP**, or clone the repository using Git.
3. Extract the ZIP.
4. Open the extracted `CONNECT` project folder.

### 2. Run the project locally

You need Python installed on your computer.

1. Open PowerShell in the project folder.
2. Create a virtual environment:

```powershell
python -m venv .venv
```

3. Activate it:

```powershell
.\.venv\Scripts\Activate.ps1
```

4. Install the backend dependencies:

```powershell
pip install -r backend/requirements.txt
```

5. Follow the backend entry-point and configuration instructions in the project files to start the FastAPI server.

If PowerShell cannot activate the environment, use:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

### 3. Test on your laptop

Once the backend and web application are running, open the local website address shown by the development server.

Check that you can:
- Open the CONNECT website.
- Register or sign in.
- Access the messaging interface.
- Send a test text message.

### 4. Deploy CONNECT online

To use CONNECT from different networks, deploy the application to a hosting provider that supports Python/FastAPI.

Your hosting setup must provide:

- HTTPS.
- A running FastAPI backend.
- Persistent database storage.
- Persistent storage for uploaded voice messages.
- Correct frontend-to-backend API configuration.

Do not use a static-only hosting service for the FastAPI backend.

After deployment, copy the final HTTPS website URL. For example:

```text
https://your-connect-domain.example
```

Replace this example with your actual deployed URL.

### 5. Configure the Android app

Before building the APK:

1. Open the Android project.
2. Open `android/app/build.gradle.kts`.
3. Find the `CONNECT_BASE_URL` configuration.
4. Replace the example URL with your real deployed HTTPS website URL.
5. Save and upload the change to GitHub.

**Do not leave the example URL in the final APK. Do not use `localhost` for an online APK.**

### 6. Build the Android APK using GitHub Actions

You do not need to run Android Studio on your computer for the configured cloud build workflow.

1. Push the updated project to GitHub.
2. Open the CONNECT repository.
3. Select the **Actions** tab.
4. Open **Build CONNECT Android APK**.
5. Click **Run workflow**, if the workflow provides that option.
6. Select the `main` branch.
7. Start the workflow.
8. Wait for the workflow to finish successfully.
9. Open the completed workflow run.
10. Find **Artifacts** and download the generated APK artifact.
11. Extract the downloaded artifact ZIP.
12. Transfer the APK to your Android phone and install it.

The configured workflow produces a debug APK. A Play Store release requires a separately signed release build.

## Using CONNECT

### On Android

1. Install the APK.
2. Open CONNECT.
3. Allow the permissions requested by the app when needed.
4. Sign in to your account.
5. Use the messaging features.

### On a laptop

1. Open Chrome or Edge.
2. Visit the same deployed HTTPS website.
3. Sign in using the same account.
4. Use CONNECT from the browser.

## Important limitations

- Both devices need internet access.
- Both users need to be online for live in-app messaging.
- The receiving device must have CONNECT open for the current in-app alert feature.
- Background push notifications are not included in this version.
- Live voice calling is not included.
- Find Device and location tracking are not included.
- Keep the backend and persistent storage running for the application to work.

## Troubleshooting

**Android app opens but the website does not load**

- Check that the deployed website URL is correct.
- Confirm that the website uses HTTPS.
- Check that the hosting service is running.
- Confirm that the URL configured in `CONNECT_BASE_URL` is correct.

**APK build fails**

- Open the failed GitHub Actions run.
- Open the failed build step.
- Read the first actual error in the log.
- Confirm that the Android project and workflow files were pushed to GitHub.

**Voice messages do not work**

- Allow microphone permission in Android or the browser.
- Check that the site uses HTTPS.
- Confirm that backend media storage is configured and writable.

**Messages do not sync**

- Check that both devices are signed in correctly.
- Confirm that both devices are using the same deployed service.
- Check the backend logs for API or database errors.

---

**CONNECT — One account. One website. Connected devices.**

