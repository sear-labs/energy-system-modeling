# wind_by_month_2024.csv — sidecar

    derived from    Form EIA-860 (capacity) and Form EIA-923 (generation), final 2024 files
    source URL      https://www.eia.gov/electricity/data/eia860/ and https://www.eia.gov/electricity/data/eia923/
    authors         US Energy Information Administration
    licence         a work of the US Government, not subject to copyright in the United States (17 U.S.C. 105)
    sha256          1a0b21ff058517e5193101b764935f13a191a5d7869db5562c23cc943211a32f
    rows            5,496: one wind farm, one month, in CA, IA, NM, OK and TX

## What this is

Used by the REE 3310 Sprint 2 example. Farms of 10 MW or more whose newest unit opened before 2024. A blank month was
blank in EIA-923.

Regenerate it with:

    python tools/build_ree3310_generator_data.py <folder holding f923_2024.zip> <folder holding eia8602024.zip>
