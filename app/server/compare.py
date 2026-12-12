"""AI watering against a plain timer, on the same simulated greenhouse (same seed, so the same weather).

The only difference is who decides when to water: tree 1, or a clock that gives a 5 s pulse at fixed hours.
Ventilation, tank refills and plant physics are identical. No faults are injected.
All of it is simulation: it says nothing measured about the physical prototype.
"""
import threading
from datetime import datetime, timedelta

from controller import PUMP_PULSE_S, STRESS_RAW, Controller
from config import model_cm_to_liters
from farm_sim import STEP_S, SimulatedFarm

START = datetime(2026, 12, 1)
DAYS = 14
TOO_WET_RAW = 350                       # soil this wet: roots short of air, water wasted
TIMERS = {2: (8, 16), 3: (8, 12, 16), 4: (8, 11, 14, 17)}      # pulses per day -> hours

_lock = threading.Lock()
_cache: dict | None = None


def run(hours: tuple | None) -> dict:
    """One 14-day run. hours=None: the AI decides. Otherwise: one pulse at each of these hours."""
    farm = SimulatedFarm(seed=12, start=START, start_day=30)
    farm.soil_raw = 520.0
    ctrl = Controller(farm)
    if hours:
        ctrl.modes["irrigation"] = {"mode": "manual", "since": "", "until": float("inf"), "by": "timer"}
    liters = thirsty = wet = 0.0
    fired = set()
    end = START + timedelta(days=DAYS)
    while farm.now < end:
        before = farm.dist
        farm.step(STEP_S)
        liters += model_cm_to_liters(max(0.0, farm.dist - before))
        thirsty += STEP_S * (farm.soil_raw > STRESS_RAW)
        wet += STEP_S * (farm.soil_raw < TOO_WET_RAW)
        if farm.now.hour == 7 and farm.dist > 7.75:             # same caretaker for everyone: tank under 30 %
            farm.refill()
        ctrl.step(farm.read())
        slot = (farm.now.date(), farm.now.hour)
        if hours and farm.now.hour in hours and slot not in fired:
            fired.add(slot)
            farm.pulse_pump(PUMP_PULSE_S)                       # a timer does not look at the soil
    return {"water_l": round(liters, 2), "thirsty_h": round(thirsty / 3600, 1), "too_wet_h": round(wet / 3600, 1)}


def results() -> dict:
    """Computed once (about 20 s), then kept in memory."""
    global _cache
    with _lock:
        if _cache is None:
            _cache = {"days": DAYS, "ai": run(None),
                      "timers": [{"per_day": n, "hours": list(h), **run(h)} for n, h in TIMERS.items()]}
        return _cache
