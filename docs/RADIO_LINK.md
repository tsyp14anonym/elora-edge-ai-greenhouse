# nRF24 radio link

The farm has no stable network, so sensor nodes reach the greenhouse over a **local 2.4 GHz nRF24L01+ PA/LNA link**. A two-station test bench validates the link before it is integrated into the control loop.

> **Status: pending validation.** The link is not yet validated end to end. See [Open issue](#open-issue) and the [test protocol](#test-protocol).

## Radio parameters (identical on both stations)

| Parameter | Value |
|---|---|
| Module | nRF24L01+ PA/LNA with supplied antenna |
| Channel | **78** (2.478 GHz) |
| Data rate | **250 kbps** |
| Address | `SFAR1` |
| PA level | LOW (raised to HIGH for range tests) |
| Reliability | Auto-ACK, up to 15 retransmissions |
| Payload | 8 bytes: packet number + sender time (2 × `uint32`) |
| Rate | 5 packets per second (every 200 ms) |

## Test bench

<p align="center"><img src="assets/radio/bench-esp32-esp32.jpg" alt="Test bench wiring, latest revision: ESP32 transmitter and ESP32 receiver" width="100%"></p>

| Station | Board | nRF24 wiring (CE, CSN, SCK, MOSI, MISO) | Program |
|---|---|---|---|
| 1 · Transmitter | ESP32-WROOM-32 *(latest revision)* | GPIO4, GPIO5, GPIO18, GPIO23, GPIO19 | `station1_emetteur.ino` |
| 1 · Transmitter | Arduino Uno *(earlier revision)* | D9, D10, D13, D11, D12 | `station1_emetteur_arduino.ino` |
| 2 · Receiver + web | ESP32-WROOM-32 | GPIO4, GPIO5, GPIO18, GPIO23, GPIO19 | `station2_recepteur_web.ino` + `page.h` |

Station 2 creates its **own Wi-Fi network** (`SMARTFARM-GW`, Wi-Fi channel 1, far from radio channel 78) and serves a dashboard at `http://192.168.4.1`. The bench firmware sources are not part of this repository.

<details>
<summary>Earlier revision of the bench (Arduino Uno transmitter)</summary>

<p align="center"><img src="assets/radio/bench-arduino-esp32.jpg" alt="Earlier bench: Arduino Uno transmitter and ESP32 receiver" width="100%"></p>
</details>

### Wiring rules (both stations)

- Each nRF24 is fed by a **5 V → 3.3 V adapter** with a **100 µF capacitor across VCC/GND**.
- **Never** power the module from 5 V, and never from an Arduino's 3.3 V pin (about 50 mA, too weak for the PA/LNA version).
- Ground must be common between the board, the adapter and the module.
- Screw the antenna on before applying power; keep both antennas **vertical and parallel**.

## Web dashboard interface

| Request | Frequency | Response |
|---|---|---|
| `GET /` | once, on page load | Dashboard HTML |
| `GET /data` | every 300 ms | JSON: `recus`, `perdus`, `dernier`, `age` (ms), `rpd`, `maintenant`, `log` (last 15 packets) |

The page shows packets received, loss rate, throughput, a **strong-signal flag** (RPD, > −64 dBm), a 60-second chart and the last packets.

<p align="center"><img src="assets/radio/esp32-dashboard.png" alt="ESP32 web dashboard (demonstration data)" width="55%"><br><sub>Dashboard with demonstration data: 30 packets received, 3.2 % loss, 5.0 packets/s, strong signal.</sub></p>

## Test protocol

1. Upload both programs. Each serial monitor (115200 baud) must report its radio as **detected**.
2. Place the stations **1–2 m apart**, antennas vertical and parallel. The counter should rise by **about 5 per second**.
3. Move station 1 away in steps (**5, 10, 20, 50 m**) and record the loss rate at each distance.
4. Repeat with **PA level HIGH**.

Acceptance: counter ≈ 5/s at 1–2 m with loss < 5 %; loss rate recorded at 5, 10, 20 and 50 m.

## Open issue

On the **Arduino** transmitter, the nRF24 diagnostic reads `STATUS = 0x00` instead of the expected `0x0E` (SPI registers read `0x00`). That means the module is **not powered, or MISO is not connected**. Next checks:

1. Measure **3.3 V directly on the module's VCC/GND pins**.
2. Confirm a **common ground** between Arduino, adapter and module.
3. Re-check MISO (D12) continuity.

The latest revision of the bench diagram uses an ESP32 on both stations (same pins on both sides). That revision has not yet been recorded as validated.

| Check | Status |
|---|---|
| Station 1 reports its radio as ready | Not met on the Arduino (`STATUS = 0x00`) |
| Station 2 reports its radio as ready | To check |
| Link: ≈ 5 packets/s at 1–2 m, loss < 5 % | Pending |
| Range: loss at 5, 10, 20, 50 m | Pending |
