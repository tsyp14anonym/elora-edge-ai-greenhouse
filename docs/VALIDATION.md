# Validation and status

This page says what is **demonstrated**, what is **measured**, and what is **still open**, so that nothing in the README is read as stronger than the evidence.

## Requirement traceability

| ID | Requirement | Rule | Where | Status |
|---|---|---|---|---|
| FR-01 | Read all sensors on a fixed cycle | every 2 s | `edge_ai/edge/runtime.py`, `app/server/main.py` (`REAL_PERIOD_S = 2.0`) | ✅ in repo |
| FR-02 | Predict water stress 3 h ahead | Random Forest, every 10 min, threshold 0.30 | `train.py`, `predict.py`, `models/` | 🧪 evaluated on simulated data |
| FR-03 | Irrigate in short, hardware-timed pulses | pump relay, pulse-capped | `edge_ai/edge/hardware.py`, `app/server/controller.py` | ✅ in repo |
| FR-04 | Analyse a camera frame | every 30 s, YOLO11n (NCNN) | `app/server/vision.py`, `vision/` | ✅ in repo |
| FR-05 | Raise a fire alarm | 2 consecutive frames, fused with flame sensor | `vision/detect_pi.py`, `app/server/vision.py`, `controller.py` | ✅ in repo |
| FR-06 | Heat below 18 °C, stop above 21 °C | heating lamp, hysteresis | — | 📝 specified, not in the controller |
| FR-07 | Ventilate above 28 °C or 85 % humidity | 12 V fan, hysteresis | `edge_ai/` (tree agent) | ✅ fan control; thresholds differ, see below |
| FR-08 | Block irrigation on safety faults | low tank, missing sensor, `POMPE_BLOQUEE`, flame | `controller.py`, `tests/test_agent.py` | ✅ unit-tested |
| FR-09 | Grant access by RFID badge | RC522, red/green LED | prototype; 3D view | 🔌 demonstrated, firmware not in repo |
| FR-10 | Live data, history, alerts, 3D view | Flutter + web app | `app/web/`, `application/mobile/`, `mobile/` | ✅ in repo |
| FR-11 | Manual override from the app | edge API `/commande` | `app/server/main.py`, `application/backend/` | ✅ in repo |
| FR-12 | Log each decision with inputs and reason | decision journal | `controller.py` (`log(..., why=)`), backend `schema.sql` | ✅ log with “Why?”; SQLite schema in backend |
| FR-13 | Carry sensor data over a local radio link | nRF24L01+ PA/LNA | [`RADIO_LINK.md`](RADIO_LINK.md) | ⏳ pending |

## Measured results

### Irrigation model (simulated data, whole weeks held out)

7,044 unseen test samples; threshold chosen on training folds only.

| Model | Accuracy | Precision | Recall | F1 | Missed needs | Unneeded waterings |
|---|---|---|---|---|---|---|
| Best fixed rule (`soil < 76 %`) | 0.934 | 0.968 | 0.851 | 0.906 | 391 | 75 |
| Random Forest, threshold 0.5 | 0.968 | 0.966 | 0.948 | 0.957 | 136 | 87 |
| **Random Forest, deployed (0.30)** | 0.962 | 0.916 | **0.988** | 0.950 | **31** | 240 |

ROC AUC 0.996 · PR AUC 0.994. Acceptance criterion **recall ≥ 0.95: met (0.988)**. The cost of the low threshold is more unneeded waterings, which the safety layer bounds by capping every pump pulse.

### Pure-Python decision trees (`edge_ai/`, simulated data, 20 % test split)

| Tree | Accuracy |
|---|---|
| Irrigation | 96.5 % |
| Climate | 93.7 % |
| Anomaly diagnosis | 100 % (simulated cases do not overlap; expect lower on real hardware) |

These measure **fidelity to the defined agronomic policy**, not performance on real plants. The exported Python code is checked identical to scikit-learn on the whole dataset.

### Vision model

Fire, smoke, healthy and diseased leaves are **demonstrated on sample images and on the prototype's own plants** (see the README figures). Per-class mAP is **not recorded in this repository yet**: add it from the `vision/train_yolo.py` run output.

### Software tests (run on 12 December 2026)

| Suite | Result |
|---|---|
| Python (`python -m unittest discover -s tests`) | **23 passed** |
| NestJS unit (`npm test`) | **3 passed** |
| NestJS end-to-end (`npm run test:e2e`) | **9 passed** |

## Known gaps between the specification and the code

These are tracked here so they can be closed deliberately.

1. **Random Forest in the live loop.** The specification has the Random Forest running on the Pi every 10 min. In this repository the RF is trained, evaluated and shipped (`models/`, `predict.py`), but the controller in `app/server/` currently drives irrigation with the pure-Python tree agent from `edge_ai/`. Both are 100 % local; wiring `predict.py` into `controller.py` would close the gap.
2. **Edge API flavour.** The specification names a Flask edge API (`/etat`, `/commande`). The edge server in this repo is FastAPI (`/api/*`); the NestJS bridge targets the `/etat` + `/commande` contract. See the contract note in [`ARCHITECTURE.md`](ARCHITECTURE.md).
3. **Heating lamp.** The specification has a heating lamp (on < 18 °C, off > 21 °C). The controller's lamp output is a status/warning lamp (green / orange / red); there is no heating logic.
4. **Fan thresholds.** Specification: fan on above 28 °C or 85 % humidity. The trained tree agent uses: > 30 °C; > 27 °C with humidity > 80 %; humidity > 90 %; > 28 °C with light > 30,000 lux (`edge_ai/training/settings.py`).
5. **GPIO25 conflict.** RC522 RST (dossier) and the warning lamp (`config.py`) both use GPIO25: see [`HARDWARE.md`](HARDWARE.md).
6. **Firmware not included.** RFID, solar-tracker and nRF24 bench firmware are not in this repository.
7. **Backend scope.** The NestJS backend contains the edge bridge, a health route and the SQLite service/schema; its sensors, history, notifications, settings and actuators modules are scaffolds.
8. **Radio.** Not validated, no range data yet.

## Limits of the evidence

- Model scores come from **simulated** data. Final validation needs greenhouse recordings (log real readings, retrain).
- Vision is trained on public datasets (D-Fire, PlantDoc); expect domain shift in the real greenhouse.
- One soil probe is shared by two pots.
- The Pi 3B has 1 GB RAM: the YOLO detector is opt-in and NCNN is preferred.
