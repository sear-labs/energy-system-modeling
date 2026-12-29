# gas_pipelines.csv — sidecar

    derived from    Gas Distribution Annual Reports, form PHMSA F 7100.1-1, 2010-2024
    source URL      https://www.phmsa.dot.gov/data-and-statistics/pipeline/gas-distribution-gas-gathering-gas-transmission-hazardous-liquids
    authors         Pipeline and Hazardous Materials Safety Administration, US DOT
    licence         a work of the US Government, not subject to copyright in the United States (17 U.S.C. 105)
    sha256          d5947151aa2396bae8f3d4e8d812c826dd2af48f1e35f718ed12949a171cbd4a
    rows            22,034 reports: one operator, one state, one year

## What this is

Fourteen columns out of the full form, for all fifteen years, used by the REE 3310 homework.
**It has not been cleaned, on purpose:** blanks and unlikely values are as filed.
`leaks_repaired` is the one computed column: the form's leak causes added up, mains plus services,
blank where a report left every cause blank. The columns naming the person who filed are left out.

PHMSA revises old years as operators send corrections, so a fresh download will differ a little.

Regenerate it from the fifteen spreadsheets with:

    python tools/build_ree3310_gas_data.py <folder holding annual_gas_distribution_YYYY.xlsx>
