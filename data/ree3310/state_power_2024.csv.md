# state_power_2024.csv — sidecar

    derived from    Form EIA-923, Power Plant Operations Report, final file for 2024
    source URL      https://www.eia.gov/electricity/data/eia923/
    authors         US Energy Information Administration; CO2 calculated by the script below
    licence         a work of the US Government, not subject to copyright in the United States (17 U.S.C. 105)
    sha256          9fa62737510176e8cd4460407cc74fce3c179472f220d54d7bc57043dd5aeeca
    rows            368: one state (or the District of Columbia), one fuel, one year

## What this is

Net generation in megawatt-hours, and metric tons of CO2 from the fuel burned to make it. **The CO2 is
calculated, not measured:** heat in the fuel times the standard factor for that fuel (40 CFR Part 98,
Table C-1). Biomass counts as zero. Methane leaks and building the plants are not counted. For Texas
the total is within 1 percent of what EPA's stack monitors recorded for 2024.

It covers power MADE in a state, which is not the same as power USED there.

Regenerate it with:

    python tools/build_ree3310_emissions_data.py <folder holding f923_2024.zip>
