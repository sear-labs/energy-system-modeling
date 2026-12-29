# states.csv — sidecar

    derived from    Census Regions and Divisions of the United States
    source URL      https://www2.census.gov/geo/pdfs/maps-data/maps/reference/us_regdiv.pdf
    authors         US Census Bureau
    licence         a work of the US Government, not subject to copyright in the United States (17 U.S.C. 105)
    sha256          346ea99a1f91d5177bd163e089805ac091275eaf4dd6a2664689868093c6ecb5
    rows            51: the fifty states and the District of Columbia

## What this is

State abbreviation, name and Census region. The Census Bureau puts no territory in a region, so
Puerto Rico, which does file gas reports, has no row here.

Regenerate it with:

    python tools/build_ree3310_join_data.py <folder holding annual_gas_distribution_2024.xlsx>
