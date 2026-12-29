# louisiana_power.csv — sidecar

    derived from    Form EIA-923, Power Plant Operations Report, final files for 2019-2025
    source URL      https://www.eia.gov/electricity/data/eia923/
    authors         US Energy Information Administration
    licence         a work of the US Government, not subject to copyright in the United States (17 U.S.C. 105)
    sha256          39a407a0e3ba6eff4713acd10dcc6ba8512d35433acc0330c1b488a94bac8073
    rows            10,704: one plant, one fuel, one month, Louisiana

## What this is

Net generation in megawatt-hours, used by the REE 3310 Sprint 1 example. **It has not been cleaned, on
purpose:** empty months are blank, negative months stay (a plant can use more than it makes), and plant
names change as filed. Plant 99999 is not a plant: it is EIA's estimate for plants that did not answer.

`reports` is EIA's code: M reports every month, A reports once a year. EIA's file layout does not
define AM. Most gas plants coded A share exactly the same monthly percentages, so their months are a
yearly total spread out by EIA; none coded M or AM do. AM/A is a plant with generators under both.

Regenerate it with:

    python tools/build_ree3310_power_data.py <folder holding f923_YYYY.zip>
