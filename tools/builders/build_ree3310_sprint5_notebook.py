# -*- coding: utf-8 -*-
"""build_ree3310_sprint5_notebook.py -> notebooks/ree3310/sprint5_example.ipynb

REE 3310 Sprint 5 example, "Charge Now or Charge Later?": a two-scenario comparison for a named reader,
on a small question so it does not answer the capstone's.

THE DESIGN. A school district has 40 electric buses. They charge as soon as they park, or overnight.
Energy is the same in both; the highest hour is not. The yearly emissions table gives both the same CO2,
and the notebook asks why instead of saying. Then the break-even is found, and one assumption at a
time is changed. Every assumption is invented and labelled so, and every low and high is a case where each
bus can still fill up overnight (the notebook stops if not). It ends with what the comparison cannot say.

    python tools/builders/build_ree3310_sprint5_notebook.py     then sync, badge, execute, check
"""
import json
import os
import uuid

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "notebooks", "ree3310", "sprint5_example.ipynb")


def md(*lines):
    return {"cell_type": "markdown", "id": uuid.uuid4().hex[:8], "metadata": {}, "source": "\n".join(lines)}


def code(*lines):
    return {"cell_type": "code", "id": uuid.uuid4().hex[:8], "execution_count": None, "metadata": {},
            "outputs": [], "source": "\n".join(lines)}


C = [
md("# Charge Now or Charge Later?",
   "",
   "*REE 3310, Sprint 5 example.* A school district runs 40 electric buses. They can charge as soon as "
   "they park at 4 p.m., or wait and charge overnight. The reader is the district's transportation "
   "director, who has to pay for the software that makes them wait.",
   "",
   "Two scenarios, everything else the same. Before you go on: which of cost, peak and emissions do you "
   "expect to change?"),
code("import matplotlib.pyplot as plt",
     "import numpy as np",
     "import pandas as pd",
     "from esm.tolerance import AGREEMENT_RTOL, relative"),
md("## Write the assumptions down first",
   "",
   "All invented, in one place, each with a low and a high. Which one do you trust least?"),
code("table = pd.read_csv('../../data/ree3310/bus_depot.csv').set_index('assumption')",
     "x = table['base']",
     "table"),
md("## What stays the same",
   "",
   "The buses need the same energy either way. The depot building has its own load."),
code("per_bus = x['miles'] * x['kwh_per_mile']",
     "energy = x['buses'] * per_bus",
     "hour = np.arange(24)                                    # 0 is midnight to 1 a.m.",
     "building = np.where((hour >= 6) & (hour < 18), 120, 40)",
     "print(f'{per_bus:.0f} kWh per bus, {energy:,.0f} kWh a night for all of them')"),
md("## What changes",
   "",
   "Now: every bus draws full power from 4 p.m. until it is full. Later: the same energy, spread evenly "
   "from 10 p.m. to 6 a.m. The first line checks that a bus can fill up in those eight hours."),
code("assert per_bus <= 8 * x['charger_kw'], 'a bus cannot fill up overnight'",
     "full = x['buses'] * x['charger_kw']                      # all the buses at once, kW",
     "after = np.clip(energy - full * np.arange(24), 0, full)   # hour by hour after plugging in",
     "now = building + np.roll(after, 16)",
     "later = building + np.where((hour >= 22) | (hour < 6), energy / 8, 0)",
     "print(f'highest hour: {now.max():.0f} kW now, {later.max():.0f} kW later')"),
md("## Look at it",
   "",
   "What do the two shapes have in common?"),
code("# alt: two step lines of the depot's load in each hour of one day, one for charging now and one",
     "# for charging later.",
     "plt.figure(figsize=(9, 3.5))",
     "plt.step(hour, now, where='post', label='charge now')",
     "plt.step(hour, later, where='post', label='charge later', linestyle='--')",
     "plt.ylim(0)",
     "plt.xlabel('hour of the day')",
     "plt.ylabel('kW')",
     "plt.title('The depot, hour by hour')",
     "plt.legend()",
     "plt.show()"),
md("## Cost and emissions",
   "",
   "Prices are invented. The emissions rate is the Texas average for 2024, from the Homework 9 table. "
   "The last two lines compare the buses alone, without the building, with the same miles on diesel."),
code("grid = pd.read_csv('../../data/ree3310/state_power_2024.csv').query(\"state == 'TX'\")",
     "kg_per_mwh = 1000 * grid['co2_tons'].sum() / grid['mwh'].sum()",
     "",
     "loads = pd.DataFrame({'now': now, 'later': later})",
     "kwh = loads.sum() * x['days']",
     "result = pd.DataFrame({'peak, kW': loads.max(), 'energy, $': kwh * x['energy_price'],",
     "                       'demand, $': loads.max() * x['demand_price'],",
     "                       'CO2, tons': kwh / 1000 * kg_per_mwh / 1000}).T",
     "result['difference'] = result['later'] - result['now']",
     "diesel_tons = x['buses'] * x['miles'] / x['diesel_mpg'] * x['days'] * 10.21 / 1000",
     "bus_tons = energy * x['days'] / 1000 * kg_per_mwh / 1000",
     "print(f'buses only, electric: {bus_tons:.1f} tons of CO2 a month')",
     "print(f'buses only, diesel:   {diesel_tons:.1f} tons of CO2 a month')",
     "result.round(1)"),
md("Look at the difference in the CO2 row. Is that about the buses, or about the table we used?"),
md("## What would have to be true?",
   "",
   "The software costs 1,500 dollars a month. How low could the demand charge go before waiting stops "
   "paying for itself?"),
code("SOFTWARE = 1500",
     "break_even = SOFTWARE / (now.max() - later.max())",
     "print(f'{break_even:.2f} dollars per kW, against {x[\"demand_price\"]:.0f} assumed (software {SOFTWARE:,} dollars)')"),
md("## Now the streamlined version: change one thing at a time",
   "",
   "The same comparison as a function, checked against the steps. How much the director saves each month if one assumption goes to its low or high value and the rest "
   "stay put. In which cases would the software still pay for itself?"),
code("def saving(v):",
     "    each = v['miles'] * v['kwh_per_mile']",
     "    assert each <= 8 * v['charger_kw'], 'a bus cannot fill up overnight'",
     "    total, full = v['buses'] * each, v['buses'] * v['charger_kw']",
     "    after = [min(max(total - full * i, 0), full) for i in range(24)]",
     "    a = building + np.roll(after, 16)",
     "    b = building + np.where((hour >= 22) | (hour < 6), total / 8, 0)",
     "    return (a.max() - b.max()) * v['demand_price']",
     "",
     "gap = relative(saving(x), -result.loc['demand, $', 'difference'])",
     "assert gap < AGREEMENT_RTOL, 'the function and the steps disagree'",
     "rows = {}",
     "for name in ['miles', 'kwh_per_mile', 'charger_kw', 'demand_price']:",
     "    rows[name] = [saving(x.where(x.index != name, table[side])) for side in ('low', 'high')]",
     "print(f'base: {saving(x):,.0f} dollars a month')",
     "pd.DataFrame(rows, index=['low', 'high']).T.round()"),
md("## What it cannot say",
   "",
   "Write three things this comparison leaves out that the director would care about. Then write the "
   "recommendation in one sentence, with a number and a condition. Your capstone needs both."),
]


def verify():
    prose = " ".join(c["source"] for c in C if c["cell_type"] == "markdown")
    src = "\n".join(c["source"] for c in C if c["cell_type"] == "code")
    assert len(C) + 1 <= 25 and len(prose.split()) < 700, (len(C), len(prose.split()))
    for i, c in enumerate(C):
        if c["cell_type"] == "code":
            assert C[i - 1]["cell_type"] == "markdown", i
            compile(c["source"], f"cell {i}", "exec")
    assert "solution" not in prose + src and "answer key" not in prose + src
    print(len(C), "cells,", len(prose.split()), "words of prose")


if __name__ == "__main__":
    verify()
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        json.dump({"cells": C, "metadata": {"kernelspec": {"display_name": "Python 3",
                   "language": "python", "name": "python3"}, "language_info": {"name": "python"}},
                   "nbformat": 4, "nbformat_minor": 5}, f, indent=1, ensure_ascii=False)
        f.write("\n")
    print(OUT)
