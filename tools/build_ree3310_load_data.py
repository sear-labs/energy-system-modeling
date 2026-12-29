# -*- coding: utf-8 -*-
"""Build data/ree3310/texas_load.csv from ERCOT's hourly load archives, 2021-2025.

    python tools/build_ree3310_load_data.py <folder holding native_load_YYYY.zip>

Source: ERCOT Hourly Load Data Archives, https://www.ercot.com/gridinfo/load/load_hist, one zip a year.

One row is one hour. `hour` is the hour ending, 1 to 24, as ERCOT counts it. Average megawatts in that
hour for the eight weather zones and the total, rounded to 1 MW. The time column is repaired, because
Homework 3 is about the distribution and not the dates: the one cell stored as a real date is put back
in order, and the extra hour in November (25 rows that day) and the missing one in March are left as
they are. The load values are not changed: on 17 and 18 May 2021 the zones add up to less than the total.
"""
import sys
import zipfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import pandas as pd

OUT = Path(__file__).resolve().parents[1] / "data" / "ree3310" / "texas_load.csv"
YEARS = range(2021, 2026)
ZONES = {"COAST": "coast", "EAST": "east", "FWEST": "far_west", "NORTH": "north", "NCENT": "north_central",
         "SOUTH": "south", "SCENT": "south_central", "WEST": "west", "ERCOT": "total"}


def one_year(path):
    z = zipfile.ZipFile(path)
    d = pd.read_excel(z.open(z.namelist()[0]))
    s = d.iloc[:, 0].astype(str)
    iso = s.str.match(r"\d{4}-")
    day = s.str[:10].where(~iso, s.str[5:7] + "/" + s.str[8:10] + "/" + s.str[:4])
    out = d[list(ZONES)].rename(columns=ZONES).round().astype(int)
    out.insert(0, "hour", s.str[11:13].astype(int))
    out.insert(0, "date", pd.to_datetime(day, format="%m/%d/%Y").dt.strftime("%Y-%m-%d"))
    return out


def main(folder):
    paths = [Path(folder) / f"native_load_{y}.zip" for y in YEARS]
    with ProcessPoolExecutor(5) as pool:
        d = pd.concat(pool.map(one_year, paths), ignore_index=True)
    assert d.groupby(d["date"].str[:4]).size().to_dict() == {
        "2021": 8760, "2022": 8760, "2023": 8760, "2024": 8784, "2025": 8760}
    d.to_csv(OUT, index=False, lineterminator="\n")
    print(OUT, len(d), "rows", round(OUT.stat().st_size / 1e6, 2), "MB")


if __name__ == "__main__":
    main(sys.argv[1])
