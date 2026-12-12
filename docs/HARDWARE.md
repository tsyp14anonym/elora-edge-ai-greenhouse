# Hardware

<p align="center"><img src="assets/prototype/sensors.jpg" alt="The eight sensors" width="80%"></p>

One Raspberry Pi 3B runs every layer. An Arduino Uno reads the analog soil probe (the Pi has no analog input). Power comes from a solar panel and a 12 V battery through a buck converter to 5 V.

## Bill of materials

| Block | Component | Role |
|---|---|---|
| Compute | Raspberry Pi 3 Model B (1 GB RAM) | Edge controller, both AI models, edge API |
| Compute | Arduino Uno | Soil probe interface (USB serial) |
| Compute | ESP32-WROOM-32 | Radio test receiver + Wi-Fi web page |
| Sensing | DHT22 | Air temperature and humidity |
| Sensing | Capacitive soil probe | Soil moisture (via Arduino) |
| Sensing | BH1750 | Light intensity |
| Sensing | JSN-SR04T | Tank water level |
| Sensing | Flame sensor | Fire signal 1 |
| Sensing | Pi Camera | Crop images, fire signal 2 |
| Sensing | LDR sensors | Light direction for the solar tracker |
| Access | RFID RC522 + RGB LED | Badge access, red/green status |
| Actuation | 12 V pump + relay | Irrigation pulses |
| Actuation | 12 V fan | Ventilation |
| Actuation | Heating lamp | Heating |
| Actuation | Buzzer | Fire and safety alarm |
| Actuation | TowerPro MG995 servo | Solar panel tracking |
| Radio | 2 × nRF24L01+ PA/LNA + antenna | Local 2.4 GHz link |
| Power | Solar panel, 12 V battery, buck converter to 5 V | Off-grid supply |

## Electrical rules

- **nRF24 modules: 1.9–3.6 V only.** Feed each from a **5 V → 3.3 V adapter with a 100 µF capacitor across VCC/GND**. Never from 5 V, never from an Arduino's 3.3 V pin (about 50 mA).
- **RC522 is 3.3 V only** (Pi pin 17). 5 V can destroy it.
- **JSN-SR04T ECHO outputs 5 V:** use the 1 kΩ + 2 kΩ divider before the Pi GPIO.
- **Relays isolate the 12 V side:** the Pi side only drives `In1`; the 12 V supply goes through the relay's COM/NO to the pump or fan.
- Screw the nRF24 antenna on **before** powering the module.

## Raspberry Pi 3B pin map (BCM)

| Component | Bus | Pi pins | GPIO (BCM) |
|---|---|---|---|
| BH1750 (light) | I²C | 1 (3.3 V), 3 (SDA), 5 (SCL), 9 (GND, ADDR → 0x23) | GPIO2 (SDA), GPIO3 (SCL) |
| RC522 (RFID) | SPI | 17 (3.3 V), 19 (MOSI), 21 (MISO), 23 (SCLK), 24 (CE0), 22 (RST), 20 (GND) | GPIO10, 9, 11, 8 (CE0), **25 (RST)** |
| Soil probe | analog → Arduino A0 | USB cable to the Pi (`/dev/ttyACM0`, 9600 baud) | none |
| JSN-SR04T (tank) | digital | 2 (5 V), 6 (GND), 16 (TRIG), 18 (ECHO via divider) | GPIO23 (TRIG), GPIO24 (ECHO) |
| DHT22 | 1-wire | 2 (5 V), 7 (OUT), 9 (GND), 10 kΩ pull-up if the module has none | GPIO4 |
| Flame sensor | digital | sensor DO | GPIO27 |
| Buzzer | digital out | 15 (+), 14 (GND) | GPIO22 |
| Fan relay | digital out | `In1` | GPIO18 |
| Pump relay | digital out | `In1` | GPIO17 |
| Warning lamp (code) | digital out | — | GPIO25 |

> ⚠️ **Pin conflict to resolve.** The technical dossier assigns **GPIO25 to the RC522 RST** line, while [`edge_ai/edge/config.py`](../edge_ai/edge/config.py) (`PIN["LAMP"] = 25`) uses GPIO25 for the warning lamp. Both cannot drive the same pin: move one of them to a free GPIO and update the config before wiring both.

Full French dossier with per-component wiring: [`dossier-technique.pdf`](dossier-technique.pdf).

## The Arduino soil bridge

The Pi has no ADC, so the Arduino Uno reads the probe and sends the raw value over USB serial, with no cloud involved:

```cpp
void setup() { Serial.begin(9600); }
void loop()  { Serial.println(analogRead(A0)); delay(500); }
```

The Pi side reads `/dev/ttyACM0` at 9600 baud; the first line after a buffer flush is discarded (it can be truncated), and soil is the **median of 3** readings. The capacitive probe reads **higher = drier**.

## Calibration checklist (first start on the real greenhouse)

Run `python3 runtime.py --selftest` from `edge_ai/edge/` (clicks each relay and the buzzer, checks the flame sensor with a lighter, prints the raw ultrasonic distance), then set in [`config.py`](../edge_ai/edge/config.py):

| Constant | What to measure |
|---|---|
| `RELAY_ACTIVE_LOW` | Flip it if a relay is ON at rest |
| `FLAME_ACTIVE_LOW` | LM393 modules output LOW when they see a flame: flip if detection is inverted |
| `SENSOR_DIST_FULL_CM` / `SENSOR_DIST_EMPTY_CM` | Distances measured with the tank full and empty |
| `SOIL_RAW_WET` / `SOIL_RAW_DRY` | Raw probe values just after watering and in dry soil/air |
| `TANK_LITERS` | Useful tank volume, for water statistics |

**JSN-SR04T blind zone:** it cannot measure closer than ~20–25 cm. Mount it at least **25 cm above the “full” water line**. The measured distance is converted linearly to the training scale (2.5 cm full, 10 cm empty), so the fill percentage is preserved.

Also measure on the prototype how much one 5 s pump pulse changes the soil reading and the tank level; the post-watering diagnosis assumes a soil drop of ~120–260 raw units.

## Solar tracker

<p align="center"><img src="assets/prototype/solar-tracker.jpg" alt="Solar tracker module" width="48%"></p>

Two LDR light sensors (left and right) compare the light on each side; the MG995 servo turns the panel toward the brighter side. The 3D view shows the servo angle and the left/right LDR values live.
