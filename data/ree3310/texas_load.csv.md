# texas_load.csv — sidecar

    derived from    ERCOT Hourly Load Data Archives, native load, 2021-2025
    source URL      https://www.ercot.com/gridinfo/load/load_hist
    authors         Electric Reliability Council of Texas (ERCOT)
    licence         public data; ERCOT Terms of Use, section 5 (https://www.ercot.com/help/terms), allow its raw public data to be
                    redistributed. Do not use ERCOT's name or logo as branding.
    sha256          966addde807dd2003a8bdd177aeda9c4040d5b4e1468c50a77c4a596dd34ff00
    rows            43,824: one hour, eight weather zones and the total

## What this is

Average megawatts in each hour, rounded to 1 MW, used by REE 3310 Homework 3. `hour` is the hour ending, 1 to 24.
The extra hour in November and the missing hour in March are left as filed. On 17 and 18 May 2021 the zones
add up to about 3 percent less than the total; that is in ERCOT's file.

Regenerate it with:

    python tools/build_ree3310_load_data.py <folder holding native_load_YYYY.zip>
