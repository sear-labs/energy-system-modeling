# -*- coding: utf-8 -*-
"""Build data/ree3310/state_power_2024.csv: electricity made and CO2 released, by state and fuel.

    python tools/build_ree3310_emissions_data.py <folder holding f923_2024.zip>

Electricity and fuel burned: US Energy Information Administration, Form EIA-923, final 2024 file,
sheet "Page 1 Generation and Fuel Data". CO2 is CALCULATED here, not measured: the heat in the fuel
burned to make electricity times the standard factor for that fuel (kilograms of CO2 per million
Btu, 40 CFR Part 98, Table C-1, checked on ecfr.gov against the table as of January 2026). Biomass counts
as zero, and so do fuels the form does not name. Five fuel codes are not in the table and borrow a factor:
refined coal (RC), waste coal (WC), coal synfuel (SC) and gas made from coal (SGC) use bituminous coal's, and
gas made from petroleum coke (SGP) uses petroleum coke's.
CO2 only: no methane leaks, no plant construction.

One row is one state and one fuel. Pumped storage and batteries are inside `hydro` and `other`, and
can be negative.
"""
import re
import sys
import zipfile
from pathlib import Path

import pandas as pd

OUT = Path(__file__).resolve().parents[1] / "data" / "ree3310" / "state_power_2024.csv"
FUELS = {"COL": "coal", "WOC": "coal", "NG": "gas", "DFO": "oil", "RFO": "oil", "WOO": "oil", "PC": "oil",
         "NUC": "nuclear", "WND": "wind", "SUN": "solar", "HYC": "hydro", "HPS": "hydro"}
KG_PER_MMBTU = {"ANT": 103.69, "BIT": 93.28, "SUB": 97.17, "LIG": 97.72, "RC": 93.28, "WC": 93.28, "SGC": 93.28,
                "SC": 93.28, "NG": 53.06, "DFO": 73.96, "RFO": 75.10, "PC": 102.41, "SGP": 102.41, "JF": 72.22,
                "KER": 75.20, "WO": 74.00, "PG": 61.46, "BFG": 274.32, "OG": 59.00, "TDF": 85.97, "MSN": 90.70}


def main(folder):
    z = zipfile.ZipFile(Path(folder) / "f923_2024.zip")
    name = next(n for n in z.namelist() if "2_3_4_5" in n and n.endswith(".xlsx"))
    assert "Final" in name, name
    x = pd.read_excel(z.open(name), sheet_name="Page 1 Generation and Fuel Data", header=5, dtype=str)
    x.columns = [re.sub(r"\s+", " ", str(c)).strip() for c in x.columns]
    heat = pd.to_numeric(x["Elec Fuel Consumption MMBtu"], errors="coerce").fillna(0)
    d = pd.DataFrame({
        "state": x["Plant State"],
        "fuel": x["MER Fuel Type Code"].map(FUELS).fillna("other"),
        "mwh": pd.to_numeric(x["Net Generation (Megawatthours)"], errors="coerce"),
        "co2_tons": heat * x["Reported Fuel Type Code"].map(KG_PER_MMBTU).fillna(0) / 1000})
    d = d.groupby(["state", "fuel"])[["mwh", "co2_tons"]].sum().round().astype(int).reset_index()
    assert d["state"].nunique() == 51, d["state"].nunique()
    rate = 1000 * d["co2_tons"].sum() / d["mwh"].sum()
    assert 300 < rate < 400, rate                       # about a third of a ton per MWh
    d.to_csv(OUT, index=False, encoding="utf-8", lineterminator="\n")
    print(OUT, len(d), "rows; US", round(rate), "kg/MWh;", round(d["co2_tons"].sum() / 1e6), "million tons")


if __name__ == "__main__":
    main(sys.argv[1])
