# -*- coding: utf-8 -*-
"""Build data/ree3310/louisiana_power.csv from EIA's power plant reports, 2019-2025.

    python tools/build_ree3310_power_data.py <folder holding f923_YYYY.zip>

Source: US Energy Information Administration, Form EIA-923, one zip a year, sheet "Page 1 Generation
and Fuel Data". The zips are public but large, so the reduced table is committed and they are not.

One row is one plant, one fuel, one month. A plant's generators are added together within a fuel.
NOTHING IS CLEANED: months a plant left empty stay blank, negative months stay (a plant can use more
than it makes), names change as filed, and plant 99999, EIA's estimate for plants that did not
answer, stays in. `reports` is EIA's code as filed: M for a plant that reports every month, A for one
that reports once a year. EIA's file layout does not define the third code, AM. Most gas plants coded
A have exactly the same monthly percentages as each other, so EIA spread their yearly total over the
months; no plant coded M or AM does. main() checks that before it writes. AM/A marks a plant whose
generators carry both codes (EIA's own plant list writes it that way).
"""
import re
import sys
import zipfile
from concurrent.futures import ProcessPoolExecutor
from functools import partial
from pathlib import Path

import pandas as pd

OUT = Path(__file__).resolve().parents[1] / "data" / "ree3310" / "louisiana_power.csv"
YEARS = range(2019, 2026)
STATE = "LA"
FUELS = {"COL": "coal", "NG": "gas", "NUC": "nuclear", "WND": "wind", "SUN": "solar", "HYC": "hydro"}


def one_year(folder, year):
    z = zipfile.ZipFile(Path(folder) / f"f923_{year}.zip")
    name = next(n for n in z.namelist() if "2_3_4_5" in n and n.endswith(".xlsx"))
    assert "Final" in name, name
    x = pd.read_excel(z.open(name), sheet_name="Page 1 Generation and Fuel Data", header=5, dtype=str)
    x.columns = [re.sub(r"\s+", " ", str(c)).strip() for c in x.columns]
    x = x[x["Plant State"] == STATE]
    fuel = next(c for c in x if re.fullmatch(r"(AER|MER) Fuel Type Code", c))
    often = next(c for c in x if c.lower().startswith("respondent frequency"))
    keep = pd.DataFrame({"plant_id": x["Plant Id"], "plant": x["Plant Name"], "reports": x[often],
                         "fuel": x[fuel].map(FUELS).fillna("other")})
    months = [c for c in x if c.startswith("Netgen ")]
    assert len(months) == 12
    for i, c in enumerate(months, 1):
        keep[f"{year}-{i:02d}"] = pd.to_numeric(x[c].replace(".", None))
    return keep.melt(["plant_id", "plant", "reports", "fuel"], var_name="month", value_name="mwh")


def same_shape(d, code):
    """Share of gas plants with this code whose monthly percentages match another plant's exactly."""
    g = d[(d["reports"] == code) & (d["fuel"] == "gas")].assign(year=d["month"].str[:4], m=d["month"].str[5:])
    t = g.pivot_table(index=["year", "plant_id"], columns="m", values="mwh")
    t = t[t.sum(axis=1) > 2_000]
    shape = (100 * t.div(t.sum(axis=1), axis=0)).round(1).reset_index("plant_id", drop=True).reset_index()
    return round(float(shape.duplicated(keep=False).mean()), 2)


def main(folder):
    with ProcessPoolExecutor(4) as pool:
        d = pd.concat(pool.map(partial(one_year, folder), YEARS), ignore_index=True)
    print("codes:", d["reports"].value_counts(dropna=False).to_dict())
    keys = ["month", "plant_id", "plant", "fuel"]
    codes = d.dropna(subset=["reports"]).groupby(keys)["reports"].agg(lambda c: "/".join(sorted(set(c), reverse=True)))
    d = d.groupby(keys, dropna=False)["mwh"].sum(min_count=1).round(1).reset_index()
    d = d.merge(codes.reset_index(), on=keys, how="left", validate="one_to_one")
    print("both codes at one plant:", (d["reports"] == "AM/A").sum(), "rows")
    assert not d.duplicated(["month", "plant_id", "fuel"]).any()
    d["plant_id"] = d["plant_id"].astype(int)
    d = d.sort_values(["month", "plant_id", "fuel"])[["month", "plant_id", "plant", "fuel", "reports", "mwh"]]
    same = {code: same_shape(d, code) for code in ("A", "AM", "M")}
    print("gas plants with exactly the same months as another plant:", same)
    assert same["A"] > 0.5 and same["AM"] == same["M"] == 0, same
    d.to_csv(OUT, index=False, encoding="utf-8", lineterminator="\n")
    print(OUT, len(d), "rows", round(OUT.stat().st_size / 1e6, 2), "MB")


if __name__ == "__main__":
    main(sys.argv[1])
