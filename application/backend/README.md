# ELORA backend (NestJS)

Bridge between the Flutter app and the greenhouse's **edge API** on the Raspberry Pi. It runs on the same local network as the Pi and never talks to a cloud.

| Route | Does |
|---|---|
| `GET /edge/etat` | Relays `GET {EDGE_API_URL}/etat` unchanged; `503` when the edge is unreachable |
| `POST /edge/commande` | Relays the JSON body (`kind`: `water`, `fan`, `stop_watering`, `set_mode`, `unlock_pump`) to `POST {EDGE_API_URL}/commande`; edge `400` errors pass through |
| `GET /health` | `{ "status": "ok" }` |

It also holds the SQLite service and schema (`src/database/`) for measures, events, thresholds and preferences (history kept 7 days). The `sensors`, `history`, `notifications`, `settings` and `actuators` modules are scaffolds.

```bash
cp .env.example .env     # PORT=3000, EDGE_API_URL=http://127.0.0.1:5000, EDGE_TIMEOUT_MS=5000
npm install
npm run start:dev        # watch mode
npm test                 # 3 unit tests
npm run test:e2e         # 9 end-to-end tests against a stub edge
```

See [`docs/ARCHITECTURE.md`](../../docs/ARCHITECTURE.md#42-edge-contract-consumed-by-the-nestjs-bridge) for the edge contract. The project is ESM (relative imports end in `.js`) and tests run on Vitest.
