# -*- coding: utf-8 -*-
"""Build the three small tables REE 3310 Homework 2 joins to gas_pipelines.csv.

    python tools/build_ree3310_join_data.py <folder holding annual_gas_distribution_2024.xlsx>

pipe_age_2024.csv   one row per report per decade: miles of main by the decade it was laid
owners_2024.csv     one row per report: city, investor, private or cooperative
states.csv          one row per state: name and US Census Bureau region

The first two come from the same PHMSA form as gas_pipelines.csv (see its sidecar) and share its
report_number. NOTHING IS CLEANED: every decade is kept, zeros included, and a blank stays blank.
The form's own total column is left out, because adding it to the decades doubles the miles.
Puerto Rico files reports but is in no Census region, so states.csv has no row for it.
"""
import sys
from pathlib import Path

import pandas as pd

OUT = Path(__file__).resolve().parents[1] / "data" / "ree3310"
DECADES = {"UNK": "unknown", "PRE1940": "before 1940",
           **{f"{y}_TO_{y + 9}": f"{y}s" for y in range(1940, 2030, 10)}}
OWNERS = {"Municipal Owned": "city", "Investor Owned": "investor", "Privately Owned": "private",
          "Cooperative": "cooperative"}
REGIONS = {
    "Northeast": "CT Connecticut,ME Maine,MA Massachusetts,NH New Hampshire,RI Rhode Island,VT Vermont,"
                 "NJ New Jersey,NY New York,PA Pennsylvania",
    "Midwest": "IL Illinois,IN Indiana,MI Michigan,OH Ohio,WI Wisconsin,IA Iowa,KS Kansas,MN Minnesota,"
               "MO Missouri,NE Nebraska,ND North Dakota,SD South Dakota",
    "South": "DE Delaware,DC District of Columbia,FL Florida,GA Georgia,MD Maryland,NC North Carolina,"
             "SC South Carolina,VA Virginia,WV West Virginia,AL Alabama,KY Kentucky,MS Mississippi,"
             "TN Tennessee,AR Arkansas,LA Louisiana,OK Oklahoma,TX Texas",
    "West": "AZ Arizona,CO Colorado,ID Idaho,MT Montana,NV Nevada,NM New Mexico,UT Utah,WY Wyoming,"
            "AK Alaska,CA California,HI Hawaii,OR Oregon,WA Washington",
}


def save(table, name):
    table.to_csv(OUT / name, index=False, encoding="utf-8", lineterminator="\n")
    print(name, len(table), "rows")


def main(folder):
    x = pd.read_excel(Path(folder) / "annual_gas_distribution_2024.xlsx", header=2, dtype=str)
    reports = pd.read_csv(OUT / "gas_pipelines.csv", dtype=str)
    reports = reports[reports["year"] == "2024"]
    assert set(x["REPORT_NUMBER"]) == set(reports["report_number"]), "not the same reports as gas_pipelines.csv"

    age = x[["REPORT_NUMBER"]].rename(columns={"REPORT_NUMBER": "report_number"})
    for column, decade in DECADES.items():
        age[decade] = pd.to_numeric(x["MMILES_BY_DCD_" + column])
    age = age.melt("report_number", var_name="decade", value_name="miles")
    age["order"] = age["decade"].map(list(DECADES.values()).index)
    age = age.sort_values(["report_number", "order"]).drop(columns="order")
    assert len(age) == len(x) * len(DECADES)
    total = pd.to_numeric(x["MMILES_TOTAL"]).sum()
    assert abs(age["miles"].sum() / total - 1) < 0.001, "the decades no longer add up to the miles of main"
    save(age, "pipe_age_2024.csv")

    owners = x[["REPORT_NUMBER", "OPERATOR_TYPE"]].set_axis(["report_number", "owner"], axis=1)
    owners["owner"] = owners["owner"].map(OWNERS)
    assert owners["owner"].notna().all()
    save(owners.sort_values("report_number"), "owners_2024.csv")

    states = pd.DataFrame([(s[:2], s[3:], region) for region, names in REGIONS.items() for s in names.split(",")],
                          columns=["state", "name", "region"]).sort_values("state")
    assert len(states) == 51 and states["state"].is_unique
    assert set(reports["state"]) - set(states["state"]) == {"PR"}
    save(states, "states.csv")


if __name__ == "__main__":
    main(sys.argv[1])
