# owners_2024.csv — sidecar

    derived from    Gas Distribution Annual Reports, form PHMSA F 7100.1-1, 2024
    source URL      https://www.phmsa.dot.gov/data-and-statistics/pipeline/gas-distribution-gas-gathering-gas-transmission-hazardous-liquids
    authors         Pipeline and Hazardous Materials Safety Administration, US DOT
    licence         a work of the US Government, not subject to copyright in the United States (17 U.S.C. 105)
    sha256          19907f531d60b6adda27071ef25440773e5c12b38bbe5414ee6201a484d8f11e
    rows            1,434: one report

## What this is

Who owns the company behind each 2024 report in `gas_pipelines.csv`: a city, investors, a private
owner or a cooperative. These are the form's four operator types, shortened.

Regenerate it with:

    python tools/build_ree3310_join_data.py <folder holding annual_gas_distribution_2024.xlsx>
