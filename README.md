<p align="center">
  <img src="docs/assets/diagrams/banner.svg" alt="ELORA — solar-powered, fully offline edge-AI greenhouse controller" width="100%">
</p>

<p align="center">
  <img alt="Challenge" src="https://img.shields.io/badge/TSYP14-Edge_AI_%26_IoT_challenge-2f9e58?style=flat-square">
  <img alt="Edge" src="https://img.shields.io/badge/inference-100%25_on_device-0f4a2f?style=flat-square">
  <img alt="Board" src="https://img.shields.io/badge/board-Raspberry_Pi_3B-c51a4a?style=flat-square">
  <img alt="Models" src="https://img.shields.io/badge/models-Random_Forest_%2B_YOLO11n-f5b94a?style=flat-square&labelColor=555">
  <img alt="Radio" src="https://img.shields.io/badge/radio-nRF24L01%2B_2.4_GHz-4aa3df?style=flat-square">
  <img alt="App" src="https://img.shields.io/badge/app-Flutter_%2B_NestJS_%2B_three.js-6b7a99?style=flat-square">
  <img alt="Tests" src="https://img.shields.io/badge/tests-35_passing-2f9e58?style=flat-square">
</p>

<p align="center">
  <a href="#why-elora">Why</a> ·
  <a href="#the-prototype">Prototype</a> ·
  <a href="#architecture">Architecture</a> ·
  <a href="#intelligence-at-the-edge">Edge AI</a> ·
  <a href="#radio-link">Radio</a> ·
  <a href="#hardware">Hardware</a> ·
  <a href="#the-apps">Apps</a> ·
  <a href="#requirements-and-validation-status">Validation</a> ·
  <a href="#get-started">Get started</a>
</p>

> **ELORA** is a greenhouse that decides for itself. A Raspberry Pi 3B reads soil, air, light, water level and fire sensors, runs **two on-device AI models**, and acts through relays — a pump, a fan, a heating lamp, a buzzer — with **no cloud and no internet line**. It runs off a solar panel and a 12 V battery, and serves a mobile and web app over the site's own 4G hotspot. Above every AI decision sits a **deterministic safety layer** that always has the last word.
>
> Built for the **TSYP14 *Edge AI & IoT for Resilient Smart Infrastructure*** technical challenge: *sensing → intelligent processing at the edge → decision → action*.

<p align="center">
  <img src="docs/assets/prototype/demo.gif" alt="Demo clips: RFID badge access, flame test, solar tracker at night, and the mobile app" width="576"><br>
  <sub>Clips from the live demo: RFID gate (green = granted, red = denied) · flame sensor test · solar tracker · app safety screens.</sub>
</p>

---

## Why ELORA

<table align="center">
  <tr>
    <td align="center" width="25%"><h3>56 vs 509</h3><sub>tonnes of tomatoes per hectare:<br>Tunisia vs the Netherlands</sub></td>
    <td align="center" width="25%"><h3>380–390 m³</h3><sub>renewable freshwater per person per year in Tunisia</sub></td>
    <td align="center" width="25%"><h3>≈ 80 %</h3><sub>of water withdrawals go to agriculture</sub></td>
    <td align="center" width="25%"><h3>−58 %</h3><sub>irrigation water Tunisian greenhouses could save by watering to real conditions</sub></td>
  </tr>
</table>

Farms have unreliable power and no stable network, so a controller that needs the cloud cannot be trusted with the water. ELORA keeps every decision **local**, **explainable** and **safe by construction**.

| # | Objective | How ELORA delivers it |
|---|---|---|
| 1 | Irrigate only when needed | Random Forest predicts water stress **3 h ahead**; pump runs short, hardware-timed pulses |
| 2 | See disease, fire and smoke | YOLO11n (NCNN) analyses a camera frame every 30 s |
| 3 | Regulate the climate | Fan and heating lamp with hysteresis |
| 4 | Never be unsafe | Flame, empty tank, missing sensor, pump fault: safety rules sit **above** every model |
| 5 | Survive off-grid | Solar panel on a servo tracker, 12 V battery, buck converter; app over a 4G hotspot |
| 6 | Be accountable | Every automatic action is logged with its inputs and its reason (**“Why?”**) |

---

## The prototype

A scale model with real soil and real plants assembles every block of the architecture in one enclosed greenhouse.

<p align="center">
  <img src="docs/assets/prototype/greenhouse-prototype.jpg" alt="The ELORA greenhouse prototype: wooden frame with transparent film, growing bed, pump and reservoir, RFID gate, solar tracker" width="88%">
</p>

| Part | What is built |
|---|---|
| **Enclosure** | Wooden frame covered with transparent film, growing bed with soil and plants |
| **Irrigation** | Small pump with tubing from a water reservoir |
| **Climate** | Ventilation fan and air sensor on the frame |
| **Access** | RFID RC522 reader on the entrance gate, red/green status LED |
| **Energy** | Solar panel on a servo-driven tracker steered by two LDR light sensors |

<table>
  <tr>
    <td width="50%"><img src="docs/assets/prototype/rfid-granted-denied.jpg" alt="RFID gate: green LED for a known badge, red LED for an unknown one"><br><sub><b>RFID access.</b> A known badge lights the LED green; an unknown one lights it red.</sub></td>
    <td width="50%"><img src="docs/assets/prototype/solar-tracker-night.jpg" alt="Solar panel on its servo tracker"><br><sub><b>Solar tracker.</b> A servo turns the panel toward the light, read from two LDRs.</sub></td>
  </tr>
  <tr>
    <td><img src="docs/assets/prototype/soil-probe.jpg" alt="Capacitive soil probe planted next to a seedling"><br><sub><b>Soil probe.</b> Capacitive probe read through an Arduino (the Pi has no analog input).</sub></td>
    <td><img src="docs/assets/prototype/flame-test.jpg" alt="Flame sensor test with a lighter"><br><sub><b>Flame test.</b> A flame cuts the pump and sounds the buzzer immediately.</sub></td>
  </tr>
</table>

<details>
<summary><b>Sensors, tracker module, and what the camera sees</b></summary>

<p align="center"><img src="docs/assets/prototype/sensors.jpg" alt="The eight sensors: DHT22, soil probe, BH1750, JSN-SR04T, flame sensor, RFID RC522, Pi camera, LDR" width="80%"></p>

<table>
  <tr>
    <td width="45%"><img src="docs/assets/prototype/solar-tracker.jpg" alt="Solar tracker module with servo, LDRs and battery holder"><br><sub>Solar tracker module: MG995 servo, two LDRs, 18650 cell.</sub></td>
    <td width="55%"><img src="docs/assets/prototype/vision-on-prototype.jpg" alt="YOLO11n detections on the prototype's own plants"><br><sub>YOLO11n detections on the prototype's own plants (healthy leaves, a flower bud, a weed).</sub></td>
  </tr>
</table>
</details>

---

## Architecture

All reasoning runs on **one Raspberry Pi 3B**. The edge controller acts every 2 s, the camera pipeline adds a visual check every 30 s, and the backend and apps only *observe* and send manual commands.

<p align="center">
  <img src="docs/assets/diagrams/architecture.svg" alt="ELORA system architecture: sensors, Raspberry Pi edge controller with models and safety layer, actuators, power, NestJS backend and apps" width="100%">
</p>

### How a decision is made

<p align="center">
  <img src="docs/assets/diagrams/edge-pipeline.svg" alt="Decision pipeline: sense, features, three decision lanes, safety layer, actuators and journal" width="100%">
</p>

```mermaid
sequenceDiagram
    autonumber
    participant S as Sensors
    participant E as Edge controller (Pi)
    participant M as Models
    participant F as Safety layer
    participant A as Actuators
    participant J as Journal
    participant U as App (4G hotspot)
    loop every 2 s
        S->>E: soil, air, light, tank, flame
        E->>M: features (RF every 10 min, camera every 30 s)
        M-->>E: irrigate? fan? fire / leaf anomaly?
        E->>F: proposed actions
        F-->>E: allowed actions (faults override)
        E->>A: pump pulse / fan / lamp / buzzer
        E->>J: action + inputs + reason
    end
    U->>E: manual command (/commande)
    E->>F: same safety check as automatic actions
    E-->>U: state (/etat) over REST + WebSocket
```

---

## Intelligence at the edge

### Irrigation: Random Forest, 3 hours ahead

> *“If we do not water now, will the plants enter water stress (soil moisture < 70 %) within 3 hours?”*

The label is not “the soil is dry”. It is “the water left will not last 3 hours”, so the model needs both the **reserve** (soil moisture) and the **expected consumption** (light, temperature, air dryness, plant size, time of day).

- **10 physics-based features:** soil moisture, air temperature, humidity, light and its 1 h mean, vapour-pressure deficit (VPD), time of day (sin/cos), 1 h soil slope, days after transplant.
- **Training data:** 36,288 simulated readings at 10-minute intervals, with realistic sensor faults (DHT22 misses, ADC glitches, BH1750 saturation). Whole **weeks are held out** for testing, because readings 10 minutes apart are near-duplicates and a random split would leak.
- **Hyperparameters:** balanced classes, depth 12, ≥ 20 samples per leaf, found by `GridSearchCV` with grouped-by-week folds.
- **Decision threshold 0.30**, chosen on cross-validated *training* probabilities to maximise **F2** (recall counts twice as much as precision): a missed watering stresses the plant, an extra short pulse only wastes a little water.
- Shipped as **one 1.2 MB joblib file** ([`models/modele_irrigation_tomate.joblib`](models/modele_irrigation_tomate.joblib)).

| Held-out weeks (7,044 unseen samples) | Accuracy | Precision | Recall | F1 | Missed needs |
|---|---|---|---|---|---|
| Best fixed rule (`soil < 76 %`) | 0.934 | **0.968** | 0.851 | 0.906 | 391 |
| **ELORA Random Forest (threshold 0.30)** | **0.962** | 0.916 | **0.988** | **0.950** | **31** |

ROC AUC **0.996** · PR AUC **0.994** · **92 % fewer missed waterings** than the best fixed rule (391 → 31).

<p align="center"><img src="docs/figures/rf_metrics.png" alt="Test-set metrics: baseline rule vs Random Forest" width="86%"></p>

<details>
<summary><b>More evidence: confusion matrices, ROC/PR, threshold choice, where the model wins, feature importance</b></summary>

<p align="center">
  <img src="docs/figures/rf_confusion_matrices.png" alt="Confusion matrices" width="80%"><br>
  <img src="docs/figures/rf_roc_pr.png" alt="ROC and precision-recall curves" width="80%"><br>
  <img src="docs/figures/rf_threshold.png" alt="Recall, precision and F2 versus threshold" width="80%"><br>
  <img src="docs/figures/rf_boundary_zone.png" alt="F1 by soil-moisture band" width="80%"><br>
  <img src="docs/figures/rf_feature_importance.png" alt="Feature importance" width="80%">
</p>

In the ambiguous 65–95 % soil-moisture band, F1 rises from **0.774** (rule) to **0.896** (model). At the *same* 80 % soil moisture, the model waters at 11:00 in full sun and does nothing at 23:00. Above 85 % the fixed rule never waters at all, while the model still catches plants that will run dry within 3 hours.

Exploratory analysis: [`notebooks/smartfarm_irrigation_rf.ipynb`](notebooks/smartfarm_irrigation_rf.ipynb).
</details>

> ⚠️ **These scores come from simulated data**, not from this greenhouse. Final validation will use greenhouse recordings (see [limits](#honest-limits-and-roadmap)).

### Vision: YOLO11n, fire, smoke and leaf health

- **YOLO11n**, 2.6 M parameters, COCO pre-trained, **fine-tuned on D-Fire and PlantDoc**, exported to **NCNN** (fastest on the Pi CPU).
- **4 classes:** `leaf_healthy`, `leaf_anomaly`, `fire`, `smoke`. PlantDoc has only ~200 boxes per tomato disease, so all diseases are merged into one robust *anomaly* class: the greenhouse only needs to know a leaf needs attention.
- **Thresholds:** fire 0.35 (deliberately sensitive: a missed fire costs far more than a false alarm), smoke 0.40, leaf anomaly 0.45, healthy leaf 0.50.
- **Anti false-positive:** fire or smoke must appear in **2 consecutive frames**, then it is fused with the flame sensor.

<p align="center"><img src="docs/figures/vision_detections.png" alt="YOLO11n detections on fire, smoke, diseased and healthy leaf sample images" width="92%"><br><sub>Detections on sample images: fire, smoke, diseased and healthy leaves.</sub></p>

### Climate rules and the safety layer

- **Heating lamp** on below 18 °C, off above 21 °C. **Fan** on above 28 °C or 85 % humidity. Both use hysteresis so relays never chatter.
- **Safety rules run after both models and always win:**

| Condition | Action |
|---|---|
| Flame detected (sensor or confirmed vision) | Buzzer on, pump cut |
| Tank empty | Irrigation forbidden, refill alert |
| Sensor reading missing | Pump cut, cycle skipped: **no watering blind** |
| Two failed waterings in a row (leak / stuck pump) | `POMPE_BLOQUEE`: pump locked until a person unlocks it from the app |
| Every watering | Short pulse ended by a **hardware timer** (never > 10 s), then 60 s for the water to spread |

### A second, lighter brain: the tree agent

[`edge_ai/`](edge_ai/) ships three small **decision trees exported to plain Python `if/else`** (irrigation, climate, post-watering anomaly diagnosis). The Pi needs **no ML library at all**, decisions take microseconds, and the exported code is checked **100 % identical** to scikit-learn on the whole dataset. It diagnoses each watering 60 s later (`NORMAL`, `FUITE`, `POMPE_BLOQUEE`, `CAPTEUR_DEFAILLANT`). The app's **“How the AI decides”** screen draws these trees from the very code that runs on the Pi, so the explanation can never drift from the behaviour. Details: [`edge_ai/DOCUMENTATION.md`](edge_ai/DOCUMENTATION.md).

---

## Radio link

The farm has no stable network, so sensor nodes reach the greenhouse over a local **2.4 GHz nRF24L01+ PA/LNA** link. A two-station test bench validates it before integration.

<p align="center">
  <img src="docs/assets/radio/bench-esp32-esp32.jpg" alt="Radio test bench wiring: two ESP32 stations with nRF24L01+ modules, 5 V to 3.3 V adapters and 100 µF capacitors" width="94%">
</p>

| Parameter | Value (identical on both stations) |
|---|---|
| Module | nRF24L01+ PA/LNA with supplied antenna |
| Channel / rate | **78 (2.478 GHz)** / **250 kbps** |
| Address | `SFAR1` |
| PA level | LOW (HIGH for range tests) |
| Reliability | Auto-ACK, up to 15 retransmissions |
| Payload | 8 bytes: packet number + sender time (2 × `uint32`) |
| Rate | 5 packets / s (every 200 ms) |

**Station 2** creates its own Wi-Fi network (`SMARTFARM-GW`, Wi-Fi channel 1, far from radio channel 78) and serves a live dashboard at `http://192.168.4.1`: packets received, loss rate, throughput, a strong-signal flag (RPD, > −64 dBm), a 60 s chart and the last packets.

<p align="center"><img src="docs/assets/radio/esp32-dashboard.png" alt="ESP32 web dashboard showing 30 packets received, 3.2 % loss, 5.0 packets per second" width="52%"><br><sub>Receiver dashboard (demonstration data).</sub></p>

> **Status: pending validation.** See [`docs/RADIO_LINK.md`](docs/RADIO_LINK.md) for wiring, protocol, the 1–2 m / 5 / 10 / 20 / 50 m test plan and the open SPI issue.

---

## Hardware

One Raspberry Pi 3B runs every layer; an Arduino reads the analog soil probe; power comes from a solar panel and a 12 V battery through a buck converter to 5 V.

| Block | Component | Role |
|---|---|---|
| Compute | Raspberry Pi 3 Model B (1 GB) | Edge controller, both AI models, edge API |
| Compute | Arduino Uno | Soil probe interface (USB serial bridge) |
| Compute | ESP32-WROOM-32 | Radio test receiver + Wi-Fi web page |
| Sensing | DHT22 · BH1750 · JSN-SR04T | Air temp/humidity · light · tank level |
| Sensing | Capacitive soil probe · flame sensor · Pi Camera · 2 × LDR | Soil · fire signal 1 · crops + fire signal 2 · light direction |
| Access | RFID RC522 + RGB LED | Badge access, red/green status |
| Actuation | 12 V pump + relay · 12 V fan · heating lamp · buzzer · MG995 servo | Irrigation · ventilation · heating · alarm · panel tracking |
| Radio | 2 × nRF24L01+ PA/LNA + antenna | Local 2.4 GHz link |
| Power | Solar panel, 12 V battery, buck converter to 5 V | Off-grid supply |

> **Electrical rule.** nRF24 modules take **1.9–3.6 V only**. Each is fed from a **5 V → 3.3 V adapter with a 100 µF capacitor across VCC/GND**, never from 5 V and never from an Arduino's 3.3 V pin (about 50 mA, too weak).

Pin tables, per-component wiring, the Arduino bridge and the JSN-SR04T blind-zone note: [`docs/HARDWARE.md`](docs/HARDWARE.md) · French technical dossier: [`docs/dossier-technique.pdf`](docs/dossier-technique.pdf).

---

## The apps

The farmer sees the greenhouse in one sentence, then drills down. Everything talks **only to the Pi** (no cloud), over the site's 4G hotspot.

<table>
  <tr>
    <td align="center" width="20%"><img src="docs/assets/app/phone-home.jpg" alt="Home screen"><br><sub><b>Greenhouse</b><br>status in one sentence</sub></td>
    <td align="center" width="20%"><img src="docs/assets/app/phone-watering.jpg" alt="Watering screen"><br><sub><b>Watering</b><br>tank, last pulse, pump lock</sub></td>
    <td align="center" width="20%"><img src="docs/assets/app/phone-3d.jpg" alt="3D greenhouse view"><br><sub><b>3D view</b><br>live values in place</sub></td>
    <td align="center" width="20%"><img src="docs/assets/app/phone-safety.jpg" alt="Safety screen"><br><sub><b>Safety</b><br>flame status</sub></td>
    <td align="center" width="20%"><img src="docs/assets/app/phone-flame.jpg" alt="Flame alarm"><br><sub><b>Alarm</b><br>“A flame in the greenhouse”</sub></td>
  </tr>
</table>

<table>
  <tr>
    <td width="50%"><img src="docs/assets/app/greenhouse-3d.png" alt="three.js 3D greenhouse view with live sensor labels, RFID badge state and solar tracker"><br><sub><b>Live 3D view (three.js).</b> Each sensor and actuator carries its live value; the RFID gate shows <i>Badge</i> or <i>Unknown</i>.</sub></td>
    <td width="50%"><img src="docs/assets/app/dashboard-curves.png" alt="Six live curves: soil moisture, air temperature, humidity, light, reservoir level, fan activity"><br><sub><b>Six live curves.</b> Waterings are ticked on the soil curve; the empty-tank line shows where irrigation is blocked.</sub></td>
  </tr>
</table>

| Layer | Technology | Role |
|---|---|---|
| Edge API | Python · FastAPI (`app/server/`) | State (`/api/state`, `/etat` contract), manual commands, WebSocket, simulation lab |
| Backend | Node.js · NestJS · better-sqlite3 | Bridge relaying `GET /etat` and `POST /commande` to the edge, SQLite schema |
| Clients | Flutter app · HTML/JS web app · three.js | Dashboard, alerts, manual control, 3D view |

<details>
<summary><b>Web app screenshots (simulation mode, earlier UI iteration)</b></summary>

<table>
  <tr>
    <td align="center"><img src="docs/screenshots/farm.png" width="230" alt="Farm 3D view"></td>
    <td align="center"><img src="docs/screenshots/alerts.png" width="230" alt="Plant camera with detections"></td>
    <td align="center"><img src="docs/screenshots/farm-fire.png" width="230" alt="Fire alarm"></td>
    <td align="center"><img src="docs/screenshots/history.png" width="230" alt="History curves"></td>
  </tr>
</table>
</details>

---

## Requirements and validation status

Each requirement is testable on the prototype. **Be sure to read the legend:** “in this repo” means the code is here and exercised in simulation or tests; hardware-only items were demonstrated on the prototype (see the video clips above) but their firmware is not part of this repository.

| ID | Requirement | Measure / rule | Status |
|---|---|---|---|
| FR-01 | Read all sensors on a fixed cycle | every 2 s | ✅ in this repo |
| FR-02 | Predict water stress 3 h ahead | Random Forest, every 10 min, threshold 0.30 | 🧪 trained and evaluated, recall **0.988** on unseen weeks |
| FR-03 | Irrigate in short, hardware-timed pulses | pump relay, pulse-capped (≤ 10 s) | ✅ in this repo |
| FR-04 | Analyse a camera frame | every 30 s, YOLO11n (NCNN) | ✅ in this repo (sample photos in simulation; camera opt-in on Pi 3B) |
| FR-05 | Raise a fire alarm | fire/smoke in 2 consecutive frames, fused with flame sensor | ✅ in this repo |
| FR-06 | Heat below 18 °C, stop above 21 °C | heating lamp, hysteresis | 📝 specified; heating logic is not in this repo’s controller (its lamp output is the status/warning lamp) |
| FR-07 | Ventilate above 28 °C or 85 % humidity | 12 V fan, hysteresis | ✅ fan control in this repo (trained thresholds: see [`edge_ai/DOCUMENTATION.md`](edge_ai/DOCUMENTATION.md)) |
| FR-08 | Block irrigation on safety faults | low tank, missing sensor, `POMPE_BLOQUEE`, flame | ✅ in this repo, unit-tested |
| FR-09 | Grant access by RFID badge | RC522, red/green LED | 🔌 demonstrated on prototype; shown in the 3D simulation |
| FR-10 | Show live data, history, alerts and a 3D view | Flutter + web app over 4G hotspot | ✅ in this repo |
| FR-11 | Allow manual override from the app | edge API `/commande` | ✅ in this repo (NestJS relays it) |
| FR-12 | Log each decision with inputs and reason | decision journal | ✅ logged with a “Why?” in the server; SQLite schema in the backend |
| FR-13 | Carry sensor data over a local radio link | nRF24L01+ PA/LNA, 2.4 GHz | ⏳ pending, see [radio](#radio-link) |

**Legend:** ✅ implemented in this repository · 🧪 offline model, evaluated on simulated data · 🔌 hardware demonstrated, firmware not in this repo · 📝 specified, not yet in the code · ⏳ pending.

| Item | Acceptance criterion | Result |
|---|---|---|
| FR-02 Irrigation model | Recall ≥ 0.95 on unseen weeks | **Met** on simulated data (0.988) |
| FR-04/05 Vision model | Fire and leaf detections on sample images | **Demonstrated** on samples |
| FR-13 Radio, station 1 | Serial monitor reports the radio as ready | **Not met** on the Arduino: SPI registers read `0x00` |
| FR-13 Radio link | Counter rises ≈ 5/s at 1–2 m, loss < 5 % | Pending |
| FR-13 Range | Loss rate recorded at 5, 10, 20, 50 m | Pending |

**Open issue.** On the Arduino, the nRF24 diagnostic reads `STATUS = 0x00` instead of `0x0E`: the module is not powered, or MISO is not connected. Next check: 3.3 V measured directly on the module's VCC/GND pins, and a common ground between board, adapter and module. The latest bench diagram uses an ESP32 on both stations; that revision has not yet been recorded as validated.

**Software tests:** 23 Python tests pass (safety rules, fault diagnosis, pump lock, empty-tank rule, state persistence, statistics, API and accounts, plus a check that the app's explanations match the code running on the Pi). The NestJS bridge passes 3 unit and 9 end-to-end tests against a stub edge API.

---

## Repository map

```text
.
├── app/
│   ├── server/          FastAPI farm server: controller, simulator, vision, auth, stats, REST + WebSocket
│   └── web/             web app and dashboard (three.js vendored, fonts bundled, works offline)
├── edge_ai/             Pi runtime: hardware drivers, wiring/calibration config, 3 pure-Python decision trees
├── vision/              YOLO11n: dataset prep, training, Pi detector, trained weights (.pt, .onnx)
├── train.py predict.py  Random Forest training pipeline / inference + safety helpers
├── models/              irrigation model (joblib)
├── data/                simulated greenhouse dataset (36,288 rows)
├── notebooks/           Random Forest analysis notebook (EDA, cleaning, evaluation)
├── application/
│   ├── backend/         NestJS bridge to the edge API (+ SQLite schema, e2e tests)
│   └── mobile/          Flutter app (design-system build)
├── mobile/              Flutter app (first iteration, talks to the FastAPI server)
├── deploy/              Raspberry Pi install script, systemd unit, Pi requirements
├── tests/               Python test suite
└── docs/                architecture, hardware, radio link, validation, figures, screenshots, assets
```

---

## Get started

### Run the simulation (no hardware)

```bash
python -m venv .venv && source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install fastapi "uvicorn[standard]"                  # app only; add -r requirements.txt for ML + vision
python -m uvicorn app.server.main:app --host 127.0.0.1 --port 8000
```

Open <http://localhost:8000>, choose **Connect my greenhouse**, create an account with the simulation greenhouse code **`123456`**. In the **Simulation lab** you can speed up time, dry the soil, light a flame, or inject a leak, a stuck pump or a faulty probe, and watch the system react. (On Windows, `start_app.bat` does all of this; `start_app_phone.bat` also listens on the Wi-Fi.)

### Run the tests

```bash
pip install fastapi "uvicorn[standard]" httpx
python -m unittest discover -s tests -v                  # 23 tests, ~9 s
cd application/backend && npm install && npm test && npm run test:e2e   # NestJS bridge: 3 unit + 9 e2e
```

### Deploy on the Raspberry Pi 3B

```bash
bash deploy/install_pi.sh 2026-11-01          # argument: the plants' transplant date
cd edge_ai/edge && ../../venv/bin/python runtime.py --selftest   # click each relay, test flame + ultrasonic
sudo systemctl start smartfarm && journalctl -u smartfarm -f
```

Then open `http://<pi-ip>:8000` from any device on the same network, or enter the Pi's address in the Flutter app. Calibration constants (relay polarity, tank distances, soil-probe wet/dry values) live in [`edge_ai/edge/config.py`](edge_ai/edge/config.py).

### Reproduce the models

```bash
python train.py && python predict.py          # Random Forest → models/modele_irrigation_tomate.joblib
python vision/download_datasets.py && python vision/prepare_dataset.py && python vision/train_yolo.py
(cd edge_ai && python retrain.py)              # regenerate the 3 pure-Python decision trees
```

The irrigation model was trained with **scikit-learn 1.6.1** (pinned in `requirements.txt`); load it with the same version.

---

## Honest limits and roadmap

- **Simulated training data.** The irrigation model is trained on simulated tomato-agronomy data. Next step: log real greenhouse readings and retrain.
- **Public image datasets.** Vision is trained on D-Fire and PlantDoc; expect some domain shift in the real greenhouse. Fine-tune on prototype photos.
- **Pi 3B memory.** 1 GB is tight for the YOLO detector next to the controller: vision is opt-in (`SMARTFARM_VISION=1`) and the NCNN export is preferred.
- **One soil probe** is shared by the two pots.
- **Simple local accounts.** Anyone with the greenhouse code can create an account over plain HTTP on the local network.
- **Radio link** still to be validated and range-tested; nodes are not yet integrated into the control loop.

Full discussion, with what changed between the specification and the code: [`docs/VALIDATION.md`](docs/VALIDATION.md).

---

## Documentation

| Document | Contents |
|---|---|
| [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) | Layers, cadences, API contracts, data flow, what lives where |
| [`docs/HARDWARE.md`](docs/HARDWARE.md) | Bill of materials, GPIO map, wiring, electrical rules, calibration |
| [`docs/RADIO_LINK.md`](docs/RADIO_LINK.md) | nRF24 bench, parameters, dashboard API, test protocol, open issue |
| [`docs/VALIDATION.md`](docs/VALIDATION.md) | Requirement traceability, results, known gaps |
| [`edge_ai/DOCUMENTATION.md`](edge_ai/DOCUMENTATION.md) | The tree agent: thresholds, diagnosis, runtime parameters (French) |
| [`docs/dossier-technique.pdf`](docs/dossier-technique.pdf) | Full wiring dossier (French) |

## Tech stack

`Python` · `scikit-learn` · `Ultralytics YOLO11` · `NCNN / ONNX` · `FastAPI` · `RPi.GPIO` · `Arduino` · `ESP32` · `nRF24L01+` · `NestJS` · `better-sqlite3` · `Flutter` · `three.js`

## Credits and licences

- **D-Fire** (de Venâncio et al.), <https://github.com/gaiasd/DFireDataset>: check its licence before redistributing.
- **PlantDoc** (Singh et al.), CC BY 4.0, <https://github.com/pratikkayal/PlantDoc-Object-Detection-Dataset>.
- **YOLO11**, Ultralytics, <https://github.com/ultralytics/ultralytics> (AGPL-3.0).
- **three.js** (MIT), vendored in `app/web/vendor/three/`. **Nunito** and **Sora** fonts (SIL OFL).

No licence has been chosen for the project's own code yet.

<sub>This repository is **anonymised** for the challenge evaluation: it contains no team, member, institution or affiliation names, logos or contact details.</sub>
