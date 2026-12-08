# Flutter Android client

This is a native Flutter client scaffold with camera/gallery capture and a configurable inference API.

## Run
1. Install Flutter and Android Studio.
2. From this directory run `flutter pub get`.
3. Deploy the API described in `../../backend/README.md`.
4. Run:
   `flutter run --dart-define=API_BASE_URL=https://YOUR-API-HOST`

## Build signed Play Store bundle
Configure Android applicationId, upload signing key and Gradle signing properties securely, then:
`flutter build appbundle --release --dart-define=API_BASE_URL=https://YOUR-API-HOST`

Do not commit signing keys, passwords, or private API credentials.
