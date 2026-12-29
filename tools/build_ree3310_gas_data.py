# -*- coding: utf-8 -*-
"""Build data/ree3310/gas_pipelines.csv from PHMSA's gas distribution annual reports, 2010-2024.

    python tools/build_ree3310_gas_data.py <folder holding annual_gas_distribution_YYYY.xlsx>

Source: PHMSA (US DOT), form F 7100.1-1, one spreadsheet a year. The files are public but large, so
the reduced table is committed and the raw ones are not. They carry the names, phones and emails of
whoever filed each report; those columns are never read into the output.

NOTHING IS CLEANED, ON PURPOSE. Blanks stay blank, impossible values stay, and an operator that
files twice in a state and year keeps both rows. Finding those is the first homework. The one thing
computed here is `leaks_repaired`: the sum of the form's leak causes, mains plus services, left
blank when a report left every cause blank.
"""
import sys
from concurrent.futures import ProcessPoolExecutor
from functools import partial
from pathlib import Path

import pandas as pd

OUT = Path(__file__).resolve().parents[1] / "data" / "ree3310" / "gas_pipelines.csv"
YEARS = range(2010, 2025)
KEEP = {
    "REPORT_NUMBER": "report_number", "REPORT_YEAR": "year", "STOP": "state",
    "OPERATOR_ID": "operator_id", "OPERATOR_NAME": "operator", "COMMODITY": "gas",
    "MMILES_TOTAL": "miles_total", "MMILES_PLASTIC": "miles_plastic",
    "MMILES_CI": "miles_cast_iron", "MMILES_STEEL_UNP_BARE": "miles_bare_steel",
    "NUM_SRVCS_TOTAL": "services", "KNOWN_LEAKS": "leaks_waiting",
    "PERCENT_UNACC_GAS": "unaccounted_gas_pct",
}
TEXT = ["report_number", "state", "operator_id", "operator", "gas"]


def one_year(folder, year):
    x = pd.read_excel(Path(folder) / f"annual_gas_distribution_{year}.xlsx", header=2, dtype=str)
    out = x.reindex(columns=list(KEEP)).rename(columns=KEEP)
    causes = x[[c for c in x if c.startswith("TOTAL_LEAKS_")]].apply(pd.to_numeric)
    out.insert(11, "leaks_repaired", causes.sum(axis=1, min_count=1))
    for c in out.columns.difference(TEXT):
        out[c] = pd.to_numeric(out[c])
    assert (out.year == year).all(), year
    return out


def main(folder):
    with ProcessPoolExecutor(5) as pool:
        d = pd.concat(pool.map(partial(one_year, folder), YEARS), ignore_index=True)
    d = d.sort_values(["year", "state", "operator", "report_number"], ignore_index=True)
    assert d.report_number.is_unique and d.state.nunique() == 52
    assert not [c for c in d if "prepar" in c.lower()]
    # Counts print as whole numbers; a few reports really do give a fraction, and those stay as filed.
    for c in ("leaks_repaired", "leaks_waiting", "services"):
        d[c] = d[c].map(lambda v: v if pd.isna(v) or v % 1 else int(v)).astype(object)
    d.to_csv(OUT, index=False, encoding="utf-8", lineterminator="\n")
    print(OUT, len(d), "rows", round(OUT.stat().st_size / 1e6, 2), "MB")


if __name__ == "__main__":
    main(sys.argv[1])
