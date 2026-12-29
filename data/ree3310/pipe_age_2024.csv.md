# pipe_age_2024.csv — sidecar

    derived from    Gas Distribution Annual Reports, form PHMSA F 7100.1-1, 2024
    source URL      https://www.phmsa.dot.gov/data-and-statistics/pipeline/gas-distribution-gas-gathering-gas-transmission-hazardous-liquids
    authors         Pipeline and Hazardous Materials Safety Administration, US DOT
    licence         a work of the US Government, not subject to copyright in the United States (17 U.S.C. 105)
    sha256          70cad88d81fd564939865c963b36af7730fa1ae237e3e65fd3a804a4a2982b7b
    rows            15,774: one report, one decade (1,434 reports, 11 decades)

## What this is

Miles of main by the decade it was laid, for every 2024 report in `gas_pipelines.csv`, joined on
`report_number`. Every decade is kept, zeros included. **It has not been cleaned, on purpose:** the
decades do not always add up to a report's `miles_total`, and one value is blank, as filed. The
form's own total column is left out.

Regenerate it with:

    python tools/build_ree3310_join_data.py <folder holding annual_gas_distribution_2024.xlsx>
