# generators_2024.csv — sidecar

    derived from    Form EIA-860 (capacity) and Form EIA-923 (generation), final 2024 files
    source URL      https://www.eia.gov/electricity/data/eia860/ and https://www.eia.gov/electricity/data/eia923/
    authors         US Energy Information Administration
    licence         a work of the US Government, not subject to copyright in the United States (17 U.S.C. 105)
    sha256          78cac513c762311c222774de6875b1aaa633b17cce2c4aa86fafb5b755b19a5c
    rows            4,893: one plant and one kind of generator, 10 MW or more

## What this is

Used by REE 3310 Homework 4. Capacity is nameplate, every operable unit added together. **Not cleaned, on purpose:**
plants that opened during 2024, plants on standby, blank generation and plants above 100 percent are all in. Coal and gas
units that burn a second fuel are counted with their main one.

Regenerate it with:

    python tools/build_ree3310_generator_data.py <folder holding f923_2024.zip> <folder holding eia8602024.zip>
