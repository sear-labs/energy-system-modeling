# state_power_2024.csv — sidecar

    derived from    Form EIA-923, Power Plant Operations Report, final file for 2024
    source URL      https://www.eia.gov/electricity/data/eia923/
    authors         US Energy Information Administration; CO2 calculated by the script below
    licence         a work of the US Government, not subject to copyright in the United States (17 U.S.C. 105)
    sha256          f0260f2a43b4fc67477e6a2539bb14bfbc1a9afb5a30496c87132b6eefd40aca
    rows            368: one state (or the District of Columbia), one fuel, one year

## What this is

Net generation in megawatt-hours, and metric tons of CO2 from the fuel burned to make it. **The CO2 is
calculated, not measured:** heat in the fuel times the standard factor for that fuel (40 CFR Part 98,
Table C-1, checked against the table on ecfr.gov). Refined coal, waste coal, coal synfuel and gas made from
coal are not in that table and borrow bituminous coal's factor; gas made from petroleum coke borrows
petroleum coke's. Biomass counts as zero. Methane leaks and building the plants are not counted. For Texas
the total is within 1 percent of what EPA's stack monitors recorded for 2024.

It covers power MADE in a state, which is not the same as power USED there.

**Against EPA's eGRID (2023, a year earlier):** the country and most large states are within about 10 percent.
A few differ more: Delaware, Maine and Alaska are higher here, Colorado and Wyoming lower. For one of those,
use eGRID's own rate and say so. eGRID also gives non-baseload rates, which are closer to what a new customer
adds than the average is.

Regenerate it with:

    python tools/build_ree3310_emissions_data.py <folder holding f923_2024.zip>
