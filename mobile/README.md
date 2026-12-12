# ELORA mobile app (Flutter): first iteration

“The greenhouse in your pocket.” A Flutter app that talks **only to the Raspberry Pi** of the greenhouse (no cloud) through the FastAPI server in `app/server/`: live state over REST and WebSocket, watering and ventilation control, the decision log with its “Why?”, and settings.

The newer, design-system build of the app is in [`application/mobile/`](../application/mobile/).

```bash
flutter pub get
flutter run                     # phone connected by USB (or: flutter run -d chrome)
flutter build apk --release     # build/app/outputs/flutter-apk/app-release.apk
```

At first launch, enter the greenhouse address: the Pi's IP on the local network (e.g. `192.168.1.20`), or `10.0.2.2` from the Android emulator to reach the PC running the simulation. In simulation the greenhouse code to create an account is `123456`.
