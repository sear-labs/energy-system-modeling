# -*- coding: utf-8 -*-
"""Build data/ree3310/six_customers.csv: one invented month of hourly use for six invented customers.

    python tools/build_ree3310_bill_data.py

SYNTHETIC. No real meter is in it. Every customer uses exactly 36,000 kWh in 30 days (day 1 is a
Monday), so the only thing that differs is when they use it. One row is one customer in one hour;
`hour` runs from 1 to 24 and means the hour ending then.
"""
from pathlib import Path

import numpy as np
import pandas as pd

OUT = Path(__file__).resolve().parents[1] / "data" / "ree3310" / "six_customers.csv"
TOTAL, DAYS = 36_000, 30


def shape(name, day, hour):
    weekday = (day - 1) % 7                             # 0 is Monday
    if name == "cold store":
        return 10 + 1.5 * (12 <= hour <= 19)
    if name == "bakery":
        return 1.2 + 9 * (3 <= hour <= 10) * (weekday != 6)
    if name == "laundry":
        return 1 + 6 * (8 <= hour <= 21) + 2 * (weekday >= 5) * (10 <= hour <= 17)
    if name == "office":
        return 2 + 9 * (weekday < 5) * (8 <= hour <= 18)
    if name == "machine shop":
        spike = 11 * ((day in (4, 11, 17, 25)) and hour in (14, 15))
        return 1.5 + 7 * (weekday < 5) * (7 <= hour <= 16) + spike
    if name == "event hall":
        return 1 + 14 * (weekday in (4, 5)) * (18 <= hour <= 23) + 9 * (weekday == 6) * (13 <= hour <= 17)
    raise ValueError(name)


def main():
    rng, rows = np.random.default_rng(3310), []
    for name in ("cold store", "bakery", "laundry", "office", "machine shop", "event hall"):
        v = np.array([shape(name, d, h) * rng.normal(1, 0.05) for d in range(1, DAYS + 1) for h in range(1, 25)])
        v = np.round(v * TOTAL / v.sum(), 1)
        v[np.argsort(v)[len(v) // 2]] += TOTAL - v.sum()        # rounding, put in a middling hour
        rows += [(name, d, h, round(v[24 * (d - 1) + h - 1], 1)) for d in range(1, DAYS + 1) for h in range(1, 25)]
    t = pd.DataFrame(rows, columns=["customer", "day", "hour", "kwh"])
    s = t.groupby("customer")["kwh"].agg(["sum", "max", "min"])
    assert (abs(s["sum"] - TOTAL) < 0.01).all() and (s["min"] > 0).all(), s
    t.to_csv(OUT, index=False, encoding="utf-8", lineterminator="\n")
    print(OUT, len(t), "rows")
    print(s)


if __name__ == "__main__":
    main()
