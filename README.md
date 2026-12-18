# CONNECT — Interactive Setup & User Guide

> **One account. One website. Your Android phone and laptop connected.**
>
> CONNECT uses one shared web app. The Android app is a lightweight window into that website; on your laptop, open the same website in Chrome or Edge.

[![Android](https://img.shields.io/badge/Android-8.1%2B-3DDC84?logo=android&logoColor=white)](#-android-app)
[![Laptop](https://img.shields.io/badge/Laptop-Chrome%20%2F%20Edge-4285F4)](#-laptop)
[![Backend](https://img.shields.io/badge/Backend-FastAPI-009688)](#-run-the-server)
[![Build APK](https://img.shields.io/badge/APK-GitHub%20Actions-181717?logo=github)](#-build-the-android-apk-without-android-studio)

---

## 🧭 Start here

Choose what you want to do. On GitHub, the sections below can be expanded and collapsed.

<details open>
<summary><strong>🟢 I want to understand how CONNECT works</strong></summary>

```mermaid
flowchart TD
    A[Android CONNECT app] -->|opens the same HTTPS URL| C[CONNECT website]
    B[Laptop browser] -->|opens the same HTTPS URL| C
    C <-->|API requests| D[FastAPI backend]
    D --> E[(Database)]
    D --> F[(Voice message files)]
```

- **Android:** the APK opens your deployed CONNECT website inside an Android WebView.
- **Laptop:** open that exact same URL in Chrome or Edge.
- **Backend:** stores accounts, registered devices and messages.
- **Voice messages:** recorded in the website, uploaded to the backend and played from there.
- **No voice calls** in this simplified version.
- **Find Device** is intentionally left out for now.

Both clients need internet access and the server must be running. The APK does not contain or host the backend.

</details>

<details>
<summary><strong>📦 I just downloaded the ZIP — what next?</strong></summary>

1. Extract `CONNECT.zip` to a folder on your computer.
2. Open the extracted `CONNECT` folder.
3. Read this guide once.
4. Deploy the website/backend (see **Run the server** and **Deploy online** below).
5. Copy your final HTTPS website URL.
6. Put that URL in the Android configuration.
7. Upload the project to GitHub and build the APK using GitHub Actions.

**Do not build the final APK while the URL is still `YOUR-CONNECT-WEBSITE.example`.** It is only a placeholder.

</details>

<details>
<summary><strong>📱 I only want to install the Android APK</strong></summary>

You can build it without installing Android Studio. Follow [Build the Android APK without Android Studio](#-build-the-android-apk-without-android-studio).

Minimum Android version: **Android 8.1 (API 27)**.

</details>

<details>
<summary><strong>💻 I want to use CONNECT on my laptop</strong></summary>

After deployment, open the same HTTPS website URL in Chrome or Edge.

Optional: use the browser menu and choose **Install this site as an app** (if offered). This gives you an app-like window, but it is still the web client.

</details>

---

## 🧩 What is included?

| Part | What it does | Current scope |
|---|---|---|
| Android app | Opens CONNECT website inside the app | WebView wrapper |
| Laptop | Opens CONNECT website in browser | Web client |
| Accounts | Register and sign in | MVP backend |
| Device list | Register and manage devices | Same-account flow |
| Text messages | Send and receive text | MVP |
| Voice messages | Record, upload and play voice notes | Browser/WebView permission required |
| Ring | Send a ring command | Receiver client must be open/online |
| Find Device | Locate or request battery information | **Not included in this simplified version** |
| Voice calls | Live calling | **Removed** |

## 🛠️ Run the server locally

This is for testing on your own computer. It does not make the site publicly available on the internet.

<details open>
<summary><strong>Windows 10 / 11</strong></summary>

**1. Install Python 3.11 or newer.**

Check it in Command Prompt or PowerShell:

```powershell
py --version
```

**2. Open a terminal inside the `backend` folder.**

For example:

```powershell
cd path\to\CONNECT\backend
```

**3. Create and activate a virtual environment:**

```powershell
py -m venv .venv
.venv\Scripts\activate
```

**4. Install the required packages:**

```powershell
pip install -r requirements.txt
```

**5. Create your environment file:**

```powershell
copy .env.example .env
```

Open `.env` and set `CONNECT_SECRET` to a long, random secret. Do not share it or commit it to GitHub.

**6. Start CONNECT:**

```powershell
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

**7. Open the website on your laptop:**

[http://localhost:8000](http://localhost:8000)

Keep the terminal running while you use the local server.

</details>

<details>
<summary><strong>macOS / Linux</strong></summary>

```bash
cd path/to/CONNECT/backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Edit `.env`, set a long random `CONNECT_SECRET`, then run:

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

Open `http://localhost:8000`.

</details>

### Test from a phone on the same Wi-Fi

1. Keep the backend running on your laptop.
2. Find your laptop's local IPv4 address (on Windows, run `ipconfig`).
3. On the phone, open `http://YOUR-LAPTOP-IP:8000` in its browser.

Example format: `http://192.168.1.20:8000`.

This is only a local network test. Your firewall may ask whether Python can accept local network connections. Allow it only on a trusted private network.

**Note:** The Android APK wrapper is configured for HTTPS. Use a deployed HTTPS URL for the installed APK; do not put `localhost` in the APK configuration.

---

## ☁️ Deploy online

For phone and laptop access from different networks, the backend must be reachable on the public internet.

1. Choose a Python hosting service that can run a FastAPI application, such as Render, Railway, Fly.io or Google Cloud Run.
2. Deploy the `backend` application using the included `Dockerfile` or the host's Python service instructions.
3. Configure `CONNECT_SECRET` as a secure environment variable in the hosting dashboard.
4. Configure persistent storage for the SQLite database and uploaded voice files for this MVP. The exact mount path depends on the hosting provider; ensure the app writes its database and uploads to that persistent location.
5. Enable HTTPS.
6. Open the deployed HTTPS URL and test registration, login, text messages and voice notes on both devices.

<details>
<summary><strong>Why not InfinityFree?</strong></summary>

InfinityFree-style shared PHP hosting is not suitable for this FastAPI server and its persistent API process, database writes and voice-file handling. It may still host a simple static information page, but CONNECT's backend needs a Python-capable host.

</details>

**Hosting reminder:** Free plans can sleep, restrict persistent storage or limit bandwidth. For production, move from local SQLite/file storage to managed PostgreSQL and object storage, and add backups, monitoring, rate limits and file-retention controls.

---

## 🤖 Build the Android APK without Android Studio

The project includes this workflow:

`.github/workflows/android-apk.yml`

It asks GitHub's build machines to compile the Android project and attach the APK as a downloadable artifact.

### Step 1 — Set your real website URL

Open:

`android/app/build.gradle.kts`

Find:

```kotlin
buildConfigField("String", "CONNECT_BASE_URL", "\"https://YOUR-CONNECT-WEBSITE.example/\"")
```

Replace the placeholder with your deployed HTTPS URL. Example format:

```kotlin
buildConfigField("String", "CONNECT_BASE_URL", "\"https://connect.example.com/\"")
```

Use your actual URL, not the example domain. Keep the quotes and trailing slash.

### Step 2 — Upload the project to GitHub

1. Sign in to GitHub and create a new empty repository named `CONNECT`.
2. Upload/push the **contents** of the extracted `CONNECT` folder, including the hidden `.github` folder.
3. Confirm that `.github/workflows/android-apk.yml` exists in the repository.

If you use Git from PowerShell, run these commands from inside the extracted `CONNECT` folder (replace the repository URL with your own):

```powershell
git init
git add .
git commit -m "Add CONNECT app"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/CONNECT.git
git push -u origin main
```

### Step 3 — Run the workflow

1. Open your repository on GitHub.
2. Select **Actions**.
3. Select **Build CONNECT Android APK** in the workflow list.
4. Press **Run workflow**.
5. Wait until the run finishes successfully.

### Step 4 — Download the APK

1. Open the completed workflow run.
2. Find the **Artifacts** section near the bottom.
3. Download **CONNECT-Android-APK**.
4. Extract the downloaded artifact ZIP.
5. Find `app-debug.apk`.
6. Transfer it to your Android phone and install it.

Android may ask you to allow installation from the app you used to open the APK. Only install APKs you built or trust.

<details>
<summary><strong>What if Actions does not appear?</strong></summary>

- Check that `.github/workflows/android-apk.yml` was uploaded. Hidden folders can be missed by some file upload interfaces.
- Open the repository's **Actions** tab and enable GitHub Actions if GitHub asks.
- Confirm the workflow file is on the default branch.
- Open the failed run and read the first red error step.

</details>

<details>
<summary><strong>What if the workflow succeeds but the app shows a blank page?</strong></summary>

- Confirm the URL in `CONNECT_BASE_URL` is correct and publicly reachable.
- Open that URL in your phone's normal browser first.
- Confirm the site uses valid HTTPS.
- Rebuild the APK after changing the URL; an already-built APK keeps the old URL.

</details>

---

## 🎙️ Voice messages and permissions

Voice notes are recorded by the website, not by a separate native Android recording screen.

- On Android, allow microphone access when CONNECT asks.
- Use HTTPS for the deployed website. Modern browsers generally restrict microphone access on insecure origins.
- If the microphone prompt was denied, open Android app settings and allow microphone access, then reload CONNECT.
- On a laptop, allow microphone access for the site in Chrome/Edge.
- Use the website's recording controls to record, send and play voice notes.

The Android wrapper handles the WebView microphone permission request and file chooser. It does not provide background recording.

## 🔔 Ring behaviour

Ring is a lightweight in-app alert command. The receiving CONNECT client must be open and connected to the server to receive it. It is **not** a guaranteed background phone alarm or push notification in this version.

## 🔐 Security basics

- Use HTTPS for the public deployment.
- Set a strong, unique `CONNECT_SECRET`.
- Never publish `.env`, passwords, tokens or private database files.
- Do not use the same password on multiple services.
- Revoke devices you no longer use.
- Only pair devices and share messages with people/devices you trust.

The included code is an MVP foundation, not a completed security-audited production service.

---

## 🧯 Troubleshooting

<details>
<summary><strong>Website does not open</strong></summary>

- Is the backend process running?
- Is the hosting service healthy and deployed?
- Is the URL correct?
- For local phone testing, are both devices on the same Wi-Fi?
- Is the laptop firewall blocking port 8000?

</details>

<details>
<summary><strong>Cannot register or log in</strong></summary>

- Check the backend terminal/logs for the error.
- Confirm the database directory is writable and persistent.
- Restart the server after changing environment variables.
- Do not delete the database if you need to keep existing test accounts/messages.

</details>

<details>
<summary><strong>Voice recording does not start</strong></summary>

- Use the deployed HTTPS URL (or localhost for same-device development).
- Grant microphone permission in the browser or Android app settings.
- Check that the microphone is not being used exclusively by another app.
- Reload the website after changing permissions.

</details>

<details>
<summary><strong>Messages or ring do not sync</strong></summary>

- Confirm both devices are signed in to the intended account.
- Confirm both clients can reach the same backend URL.
- Keep the receiving web page open.
- Check the backend logs and refresh both clients.

</details>

<details>
<summary><strong>Android APK does not install</strong></summary>

- Confirm the phone runs Android 8.1/API 27 or newer.
- Re-download and extract the artifact ZIP.
- Install the actual `app-debug.apk`, not the artifact ZIP.
- If Android blocks installation, review the install-from-this-source permission for the file manager/browser you used.

</details>

---

## 📌 Current limitations — please read

This simplified build intentionally focuses on opening one shared web app on Android and laptop.

- The Android app is a WebView launcher, not a fully native Android messenger.
- The laptop client is the browser version.
- The backend must be deployed separately and remain available.
- Ring works only when the receiving client is online/open; push notifications are not configured.
- Find Device and location sharing are excluded for now.
- Voice calling is removed; voice notes are the communication option.
- Pairing is currently limited to the same-account flow implemented in this MVP.
- SQLite and local voice-file storage are suitable for development/testing only until persistent storage and production controls are configured.
- The GitHub workflow creates a **debug APK** for testing, not a Play Store release-signed APK.

## 🗺️ Quick completion checklist

Use this checklist as you set things up:

- [ ] Extract the CONNECT ZIP.
- [ ] Run the backend locally and open the dashboard.
- [ ] Deploy the backend/web app to a Python-capable host.
- [ ] Confirm the public HTTPS URL works on both laptop and phone.
- [ ] Replace `CONNECT_BASE_URL` in `android/app/build.gradle.kts`.
- [ ] Push the complete project, including `.github/workflows`, to GitHub.
- [ ] Run **Build CONNECT Android APK** in GitHub Actions.
- [ ] Download and install `app-debug.apk`.
- [ ] Sign in on Android and laptop using the same account.
- [ ] Test a text message and a voice note in both directions.

---

**CONNECT — one shared web experience across your devices.**
#   c o n n e c t  
 