# -*- coding: utf-8 -*-
"""Build data/ree3310/generators_2024.csv and wind_by_month_2024.csv from EIA's 2024 plant reports.

    python tools/build_ree3310_generator_data.py <folder holding f923_2024.zip> <folder holding eia8602024.zip>

Source: US Energy Information Administration. Capacity and opening year: Form EIA-860, sheet "Operable".
Generation: Form EIA-923, "Page 1 Generation and Fuel Data".

generators_2024.csv: one row is one plant and one kind of generator, with at least 10 MW installed at the
end of 2024. Capacity is nameplate, every operable unit added together. A plant with two kinds has two
rows. NOTHING IS CLEANED: plants that opened during 2024, plants on standby and plants that used more than
they made are all in, and `mwh` is blank where EIA-923 has no match.

wind_by_month_2024.csv: the wind farms of five states that opened before 2024, one row a month.
"""
import re
import sys
import zipfile
from pathlib import Path

import pandas as pd

OUT = Path(__file__).resolve().parents[1] / "data" / "ree3310"
MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September",
          "October", "November", "December"]
WIND_STATES = ["CA", "IA", "NM", "OK", "TX"]


def kind(mover, fuel):
    """The same rule for both forms, from the prime mover and the fuel."""
    if mover in ("CA", "CT", "CS", "CC") and fuel == "NG":
        return "gas combined cycle"
    if mover == "GT" and fuel == "NG":
        return "gas turbine"
    if mover == "ST" and fuel == "NG":
        return "gas steam"
    if mover == "ST" and fuel in ("BIT", "SUB", "LIG", "RC", "WC"):
        return "coal"
    if mover == "ST" and fuel == "NUC":
        return "nuclear"
    if mover == "WT":
        return "wind"
    if mover == "PV":
        return "solar"
    if mover == "HY":
        return "hydro"
    return None


def main(folder923, folder860):
    z = zipfile.ZipFile(Path(folder860) / "eia8602024.zip")
    g = pd.read_excel(z.open("3_1_Generator_Y2024.xlsx"), sheet_name="Operable", header=1, dtype=str)
    g = g[g["Plant Code"].notna()]
    g["type"] = [kind(m, f) for m, f in zip(g["Prime Mover"], g["Energy Source 1"])]
    g["mw"] = pd.to_numeric(g["Nameplate Capacity (MW)"], errors="coerce")
    g["year"] = pd.to_numeric(g["Operating Year"], errors="coerce")
    g["plant_id"] = pd.to_numeric(g["Plant Code"], errors="coerce")
    cap = g.dropna(subset=["type", "plant_id"]).groupby(["plant_id", "type"]).agg(
        plant=("Plant Name", "first"), state=("State", "first"), capacity_mw=("mw", "sum"),
        opened=("year", "min"), newest_unit=("year", "max")).reset_index()

    z = zipfile.ZipFile(Path(folder923) / "f923_2024.zip")
    name = next(n for n in z.namelist() if "2_3_4_5" in n and n.endswith(".xlsx"))
    x = pd.read_excel(z.open(name), sheet_name="Page 1 Generation and Fuel Data", header=5, dtype=str)
    x.columns = [re.sub(r"\s+", " ", str(c)).strip() for c in x.columns]
    # Combined-cycle and steam units burn small amounts of a second fuel; count it with the main one.
    # Where one plant's units of the same kind burn different main fuels, the fuel EIA-923 reports decides.
    one = g.groupby(["Plant Code", "Prime Mover"])["type"].agg(["nunique", "first"])
    one = one[one["nunique"] == 1]["first"].to_dict()
    x["type"] = [one.get((p, m)) or kind(m, f) for p, m, f in
                 zip(x["Plant Id"], x["Reported Prime Mover"], x["Reported Fuel Type Code"])]
    x["plant_id"] = pd.to_numeric(x["Plant Id"])
    for m in MONTHS:
        x[m] = pd.to_numeric(x[f"Netgen {m}"].replace(".", None))
    made = x.dropna(subset=["type"]).groupby(["plant_id", "type"])[MONTHS].sum(min_count=1).reset_index()
    d = cap.merge(made, on=["plant_id", "type"], how="left", validate="one_to_one")
    d["mwh"] = d[MONTHS].sum(axis=1, min_count=1).round()
    d = d[d["capacity_mw"] >= 10].copy()
    for c in ("plant_id", "opened", "newest_unit"):
        d[c] = d[c].astype(int)
    d["capacity_mw"] = d["capacity_mw"].round(1)
    d = d.sort_values(["state", "plant_id", "type"])
    keep = d[["plant_id", "plant", "state", "type", "opened", "newest_unit", "capacity_mw", "mwh"]]
    keep.to_csv(OUT / "generators_2024.csv", index=False, encoding="utf-8", lineterminator="\n")
    print(len(keep), "rows;", keep["mwh"].isna().sum(), "with no generation reported")
    print(keep.groupby("type").agg(n=("mwh", "size"), gw=("capacity_mw", "sum"), twh=("mwh", "sum")).round(0))

    w = d[(d["type"] == "wind") & (d["newest_unit"] < 2024) & d["state"].isin(WIND_STATES)]
    w = w.melt(["plant_id", "plant", "state", "capacity_mw"], MONTHS, var_name="month", value_name="made")
    w["month"] = w["month"].map({m: i for i, m in enumerate(MONTHS, 1)})
    w = w.rename(columns={"made": "mwh"}).sort_values(["state", "plant_id", "month"])
    w["mwh"] = w["mwh"].round()
    w.to_csv(OUT / "wind_by_month_2024.csv", index=False, encoding="utf-8", lineterminator="\n")
    print(len(w), "wind rows", w.groupby("state")["plant_id"].nunique().to_dict())


if __name__ == "__main__":
    main(*sys.argv[1:3])
