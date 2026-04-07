"""
data_generator.py
==================
High-fidelity synthetic employee activity data generator.

Generates ~12,000-15,000 rows of realistic time-series data across
20 employees over 90 days with 5 persona archetypes, hourly/daily
probability distributions, and anomaly injection.
"""

import numpy as np
import pandas as pd
from datetime import datetime, timedelta

# ── Reproducibility ──────────────────────────────────────────────
RNG = np.random.default_rng(42)

# ── Persona definitions ─────────────────────────────────────────
PERSONAS = {
    "Deep Worker":    {"coding": 0.55, "meeting": 0.10, "communication": 0.15, "idle": 0.20, "base_prod": 80},
    "Meeting-Heavy":  {"coding": 0.20, "meeting": 0.45, "communication": 0.20, "idle": 0.15, "base_prod": 60},
    "Communicator":   {"coding": 0.25, "meeting": 0.20, "communication": 0.40, "idle": 0.15, "base_prod": 70},
    "Balanced":       {"coding": 0.35, "meeting": 0.25, "communication": 0.20, "idle": 0.20, "base_prod": 75},
    "Procrastinator": {"coding": 0.15, "meeting": 0.15, "communication": 0.15, "idle": 0.55, "base_prod": 45},
}

# 4 employees per persona → 20 total
EMPLOYEE_PERSONAS = {}
emp_id = 1
for persona_name in PERSONAS:
    for _ in range(4):
        EMPLOYEE_PERSONAS[f"EMP_{emp_id:03d}"] = persona_name
        emp_id += 1

ACTIVITY_TYPES = ["coding", "meeting", "communication", "idle"]

# ── Hourly probability weights (rows=hours 8-18, cols=activity) ──
# Each row sums to ~1; persona weights are applied on top.
HOURLY_WEIGHTS = {
    # hour: {activity: weight}
    8:  {"coding": 0.35, "meeting": 0.20, "communication": 0.15, "idle": 0.10},
    9:  {"coding": 0.40, "meeting": 0.25, "communication": 0.15, "idle": 0.10},
    10: {"coding": 0.45, "meeting": 0.35, "communication": 0.20, "idle": 0.08},
    11: {"coding": 0.45, "meeting": 0.35, "communication": 0.20, "idle": 0.08},
    12: {"coding": 0.10, "meeting": 0.08, "communication": 0.10, "idle": 0.55},  # lunch
    13: {"coding": 0.25, "meeting": 0.30, "communication": 0.20, "idle": 0.20},
    14: {"coding": 0.30, "meeting": 0.30, "communication": 0.20, "idle": 0.15},
    15: {"coding": 0.40, "meeting": 0.20, "communication": 0.20, "idle": 0.10},
    16: {"coding": 0.40, "meeting": 0.20, "communication": 0.20, "idle": 0.10},
    17: {"coding": 0.30, "meeting": 0.10, "communication": 0.15, "idle": 0.25},
    18: {"coding": 0.25, "meeting": 0.08, "communication": 0.10, "idle": 0.30},
}

# ── Day-of-week modifiers (Mon=0 … Fri=4) ───────────────────────
DAY_MODIFIERS = {
    0: {"coding": 1.0, "meeting": 1.2, "communication": 1.0, "idle": 1.0},  # Mon
    1: {"coding": 1.0, "meeting": 1.2, "communication": 1.0, "idle": 1.0},  # Tue
    2: {"coding": 1.0, "meeting": 1.2, "communication": 1.0, "idle": 1.0},  # Wed
    3: {"coding": 1.0, "meeting": 1.2, "communication": 1.0, "idle": 1.0},  # Thu
    4: {"coding": 1.1, "meeting": 0.5, "communication": 1.3, "idle": 1.0},  # Fri
}

# ── Duration distributions ───────────────────────────────────────
DURATION_PARAMS = {
    "coding":        {"dist": "normal", "mu": 45, "sigma": 15, "lo": 15, "hi": 90},
    "meeting":       {"dist": "normal", "mu": 35, "sigma": 12, "lo": 15, "hi": 60},
    "communication": {"dist": "normal", "mu": 20, "sigma": 8,  "lo": 5,  "hi": 45},
    "idle":          {"dist": "exponential", "scale": 20,       "lo": 5,  "hi": 60},
}


def _sample_duration(activity: str) -> int:
    """Sample a clipped duration in minutes for the given activity."""
    p = DURATION_PARAMS[activity]
    if p["dist"] == "normal":
        val = RNG.normal(p["mu"], p["sigma"])
    else:
        val = RNG.exponential(p["scale"])
    return int(np.clip(val, p["lo"], p["hi"]))


def _compute_productivity(persona_cfg: dict, daily_meeting: float,
                          daily_coding: float, daily_idle: float) -> float:
    """Compute productivity score for one employee-day."""
    base = persona_cfg["base_prod"]
    penalty = -0.04 * max(0, daily_meeting - 120)
    bonus = 0.03 * max(0, daily_coding - 120)
    idle_penalty = -0.05 * max(0, daily_idle - 60)
    noise = RNG.normal(0, 3)
    return float(np.clip(base + penalty + bonus + idle_penalty + noise, 10, 100))


def generate_data(
    n_employees: int = 20,
    start_date: str = "2026-01-01",
    n_days: int = 90,
    anomaly_rate: float = 0.05,
) -> pd.DataFrame:
    """
    Generate synthetic employee activity data.

    Parameters
    ----------
    n_employees : int
        Number of employees (max 20 with default personas).
    start_date : str
        ISO date string for the first day.
    n_days : int
        Number of calendar days to simulate.
    anomaly_rate : float
        Fraction of employee-days that are anomalous.

    Returns
    -------
    pd.DataFrame with columns:
        employee_id, timestamp, activity_type, duration_minutes, productivity_score
    """
    start = pd.Timestamp(start_date)
    employees = list(EMPLOYEE_PERSONAS.keys())[:n_employees]
    rows = []

    for emp in employees:
        persona_name = EMPLOYEE_PERSONAS[emp]
        persona_cfg = PERSONAS[persona_name]

        for day_offset in range(n_days):
            current_date = start + pd.Timedelta(days=day_offset)
            dow = current_date.dayofweek

            # Skip weekends
            if dow >= 5:
                continue

            day_mod = DAY_MODIFIERS[dow]

            # Decide if this is an anomaly day
            is_anomaly = RNG.random() < anomaly_rate
            anomaly_type = RNG.choice(["crunch", "slack"]) if is_anomaly else None

            # Generate 6-10 activity slots per day
            n_activities = RNG.integers(6, 11)
            day_rows = []

            for slot in range(n_activities):
                # Pick an hour in the work window
                hour = RNG.integers(8, 19)
                minute = RNG.integers(0, 60)
                ts = current_date + pd.Timedelta(hours=int(hour), minutes=int(minute))

                # Compute activity probabilities
                hw = HOURLY_WEIGHTS.get(hour, HOURLY_WEIGHTS[17])
                probs = np.array([
                    hw[act] * persona_cfg[act] * day_mod[act]
                    for act in ACTIVITY_TYPES
                ])

                # Anomaly injection: skew probabilities
                if anomaly_type == "crunch":
                    probs[1] *= 2.5  # meeting ↑
                elif anomaly_type == "slack":
                    probs[3] *= 3.0  # idle ↑

                probs /= probs.sum()

                activity = RNG.choice(ACTIVITY_TYPES, p=probs)
                duration = _sample_duration(activity)

                day_rows.append({
                    "employee_id": emp,
                    "timestamp": ts,
                    "activity_type": activity,
                    "duration_minutes": duration,
                })

            # Compute daily totals for productivity score
            daily_totals = {"coding": 0, "meeting": 0, "communication": 0, "idle": 0}
            for r in day_rows:
                daily_totals[r["activity_type"]] += r["duration_minutes"]

            prod_score = _compute_productivity(
                persona_cfg, daily_totals["meeting"],
                daily_totals["coding"], daily_totals["idle"]
            )

            for r in day_rows:
                r["productivity_score"] = round(prod_score, 1)

            rows.extend(day_rows)

    df = pd.DataFrame(rows)
    df = df.sort_values(["employee_id", "timestamp"]).reset_index(drop=True)
    return df


if __name__ == "__main__":
    df = generate_data()
    print(f"Generated {len(df)} rows for {df['employee_id'].nunique()} employees")
    print(f"Date range: {df['timestamp'].min()} → {df['timestamp'].max()}")
    print(f"\nActivity distribution:\n{df['activity_type'].value_counts()}")
    print(f"\nSample rows:\n{df.head(10)}")
