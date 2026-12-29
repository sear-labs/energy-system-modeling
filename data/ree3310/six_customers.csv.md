# six_customers.csv — sidecar

    derived from    nothing: SYNTHETIC, invented for teaching
    authors         this repository
    licence         same as the repository
    sha256          eff6e285648f72b1a03864bcfab59cf21e010dc8520375a0479896e11ad80bf2
    rows            4,320: one customer, one hour, for 30 days

## What this is

Hourly electricity use for six invented customers. Each uses exactly 36,000 kWh in the month. Day 1 is
a Monday, and `hour` is the hour ending then. No real meter is in it.

Regenerate it with:

    python tools/build_ree3310_bill_data.py
