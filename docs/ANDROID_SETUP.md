# Android companion setup

Open the `android/` directory in Android Studio with JDK 17 and Android SDK Platform 35 installed. Sync Gradle and build the app.

The current debug app targets the Android emulator, where `10.0.2.2` maps to the development computer's localhost. For a physical Android device, change the API base URL in `MainActivity.kt` to the Linux computer's LAN IP and ensure the backend is deliberately configured for LAN access with authentication and firewall restrictions. The backend currently binds to localhost by default, so do not expose it directly to an untrusted network.

This is an initial chat companion, not yet a production release. Add TLS/authentication before remote use.
