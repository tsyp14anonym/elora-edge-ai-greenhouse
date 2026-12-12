# ELORA mobile app (Flutter): design-system build

Farmer-facing app: one sentence about the greenhouse, then the soil, the tank, the air and the light, watering and ventilation, safety (flame), the logbook, and settings. Screens live in `lib/features/` (`serre`, `arrosage`, `aeration`, `capteurs`, `alerte`, `carnet`, `reglages`, `demarrage`, `hors_ligne`, …), shared widgets and the design tokens in `lib/core/`.

It reaches the greenhouse through the NestJS bridge in [`application/backend/`](../backend/) (`/edge/etat`, `/edge/commande`).

```bash
flutter pub get
flutter run
flutter test
```

Screens in action: see the main [README](../../README.md#the-apps).
