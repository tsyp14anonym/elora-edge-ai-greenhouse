"""The greenhouse diary behind the calendar: what happened each day.

In simulation mode the days are GENERATED: the virtual greenhouse runs the same controller and decision trees
from 1 to 14 December 2026, with a few scripted incidents, and stops on the 15th (the prototype is offline).
The app always marks these days as simulated. In real mode the diary is built from what the Pi recorded.
"""
import threading
from datetime import date, datetime, timedelta

from controller import Controller
from farm_sim import STEP_S, SimulatedFarm

FIRST_DAY = date(2026, 12, 1)
OFFLINE_DAY = date(2026, 12, 15)

# Scripted incidents, so the jury can see the safety layer react: (day, hour, minute) -> what happens
SCRIPT = {
    (4, 14, 0): "leak",  (4, 17, 0): "repair",
    (9, 11, 30): "flame", (9, 11, 33): "flame_out",
    (12, 10, 0): "blocked", (12, 13, 0): "repair",
}

_lock = threading.Lock()
_cache: dict | None = None


def _apply(action: str, farm: SimulatedFarm, ctrl: Controller):
    if action in ("leak", "blocked"):
        farm.fault = action
        farm.dry_out()                     # a watering is needed now, so tree 3 gets to see the fault
    elif action == "repair":
        farm.fault = None
        farm.refill()
        ctrl.unlock_pump("the caretaker")
    else:
        farm.flame = action == "flame"


def day_record(ctrl: Controller, key: str) -> dict:
    """Everything the app shows for one day, taken from the controller."""
    d = ctrl.daily.get(key)
    points = [p for p in ctrl.history if p["t"][:10] == key]
    events = [e for e in ctrl.events if e["time"][:10] == key]
    temps = [p["temp"] for p in points if p["temp"] is not None]
    soils = [p["soil"] for p in points if p["soil"] is not None]
    hourly = [0] * 24
    for p in points:
        hourly[int(p["t"][11:13])] += p["pump"]
    problems = [e for e in events if e["level"] in ("warn", "alarm")]
    waterings = []
    for w in reversed(ctrl.diagnoses):                         # oldest first
        if w["time"][:10] == key:                              # checked 60 s after the pulse ended
            start = datetime.fromisoformat(w["time"]) - timedelta(seconds=w["seconds"] + 60)
            waterings.append({"time": start.strftime("%H:%M"), "seconds": w["seconds"],
                              "ml": round(w["water_l"] * 1000), "ok": w["label"] == "NORMAL"})
    return {
        "date": key,
        "waterings": waterings,
        "timeline": [{k: p[k] for k in ("t", "soil", "temp", "hum", "light", "tank", "fan")} for p in points],
        "water_ml": round((d["water_l"] if d else 0) * 1000),
        "pulses": d["pulses"] if d else 0,
        "fan_min": round((d["fan_s"] if d else 0) / 60),
        "temp_min": min(temps, default=None),
        "temp_max": max(temps, default=None),
        "soil_avg": round(sum(soils) / len(soils)) if soils else None,
        "status": "red" if any(e["level"] == "alarm" for e in problems) else "orange" if problems else "green",
        "problems": len(problems),
        "hourly_pulses": hourly,
        "soil": soils[::3],
        "events": events,
    }


def _simulate() -> dict:
    start = datetime.combine(FIRST_DAY, datetime.min.time())
    farm = SimulatedFarm(seed=12, start=start - timedelta(seconds=STEP_S), start_day=30)
    farm.soil_raw = 520.0
    ctrl = Controller(farm)
    days, current = {}, FIRST_DAY
    script = dict(SCRIPT)
    while current < OFFLINE_DAY:
        farm.step(STEP_S)
        today = farm.now.date()
        if today != current:                                   # midnight: close the day that just ended
            days[current.isoformat()] = day_record(ctrl, current.isoformat())
            current = today
            if current >= OFFLINE_DAY:
                break
        key = (farm.now.day, farm.now.hour, farm.now.minute)
        if key in script:
            _apply(script.pop(key), farm, ctrl)
        if farm.now.hour == 7 and ctrl.sensors and (ctrl.sensors.get("water_level_pct") or 100) < 30:
            farm.refill()                                      # the caretaker fills a low tank in the morning
        ctrl.step(farm.read())
        farm.auto_refilled = False
    return days


def simulated_days() -> dict:
    """Computed once (a few seconds), then kept in memory. Same seed, so the same diary every time."""
    global _cache
    with _lock:
        if _cache is None:
            _cache = _simulate()
        return _cache
