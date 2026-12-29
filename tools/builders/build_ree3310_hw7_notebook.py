# -*- coding: utf-8 -*-
"""build_ree3310_hw7_notebook.py -> notebooks/ree3310/hw7_energy_use_and_weather.ipynb

REE 3310 Homework 7: degree days and a fitted line. The office is worked with cooling only; the team
builds the heating column and repeats it for its own building. The buildings differ on purpose.
The last cell prints one line, REE3310-HW7 {json}, for the checker. The keys are fixed.

The data are invented (see the sidecars in data/ree3310). The prose asks and does not tell.
"""
import json
import os
import uuid

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "notebooks", "ree3310", "hw7_energy_use_and_weather.ipynb")


def md(*lines):
    return {"cell_type": "markdown", "id": uuid.uuid4().hex[:8], "metadata": {},
            "source": "\n".join(lines)}


def code(*lines):
    return {"cell_type": "code", "id": uuid.uuid4().hex[:8], "execution_count": None,
            "metadata": {}, "outputs": [], "source": "\n".join(lines)}


C = [
md("# Energy Use and Weather",
   "",
   "*REE 3310, Homework 7.* Eight buildings in one city, three years of monthly electricity use, "
   "and the city's temperature every day. How much of each building's use does the weather explain?",
   "",
   "The city and the buildings are invented. Each step is worked for the office. You repeat it for "
   "a building you choose."),
code("import json",
     "import matplotlib.pyplot as plt",
     "import numpy as np",
     "import pandas as pd",
     "from esm.tolerance import AGREEMENT_RTOL, relative"),
md("## The tables",
   "",
   "One table has a row for each day. The other has a row for each building and month. What has to "
   "happen before they can be joined?"),
code("weather = pd.read_csv('../../data/ree3310/example_city_temperature.csv', parse_dates=['date'])",
     "use = pd.read_csv('../../data/ree3310/building_energy.csv')",
     "print(use['building'].unique())",
     "weather.head(3)"),
md("## Your building and your guess",
   "",
   "Choose a building other than the office. Before you calculate anything, guess: what percent of "
   "the month-to-month change in its use does the weather explain? The guess is not graded; leave "
   "it as it was."),
code("BUILDING = 'Clinic'         # change this",
     "guess_percent = None        # your guess, before any fitting"),
md("## Degree days",
   "",
   "A day averaging 80 °F has 15 cooling degree days: 80 minus 65. A day at 60 °F has none. Add them "
   "up over a month and you have one number for how much cooling the weather asked for."),
code("weather['cdd'] = (weather['avg_temp_f'] - 65).clip(lower=0)",
     "weather['month'] = weather['date'].dt.strftime('%Y-%m')",
     "monthly = weather.groupby('month')[['cdd']].sum()",
     "monthly.loc['2024-01':'2024-12'].round()"),
md("**Heating.** Make a column `hdd` in `weather` the same way, for days colder than 65 °F, and add "
   "it to `monthly`. Then add up 2024."),
code("hdd_2024 = None             # heating degree days in all of 2024"),
md("## Look before you fit",
   "",
   "The office, one dot for each month. Does a line look like a fair description?"),
code("# alt: scatter of the office's monthly electricity use against cooling degree days. The dots",
     "# rise from lower left to upper right and lie close to one straight line.",
     "office = use[use['building'] == 'Office'].merge(monthly, on='month', validate='one_to_one')",
     "plt.scatter(office['cdd'], office['kwh'])",
     "plt.xlabel('cooling degree days in the month')",
     "plt.ylabel('kWh in the month')",
     "plt.ylim(0)",
     "plt.show()"),
md("## Fit a line",
   "",
   "The slope is the extra use for each cooling degree day. The base is what the building would use in "
   "a month with none. R² is the share of the variation that the line accounts for."),
code("slope, base = np.polyfit(office['cdd'], office['kwh'], 1)",
     "miss = office['kwh'] - (base + slope * office['cdd'])",
     "r2 = 1 - (miss**2).sum() / ((office['kwh'] - office['kwh'].mean())**2).sum()",
     "print(f'base {base:,.0f} kWh, slope {slope:.1f} kWh per degree day, R2 {r2:.2f}')"),
md("**Your building.** Draw it first, then fit it. If the line looks wrong, say so; do not fix it yet."),
code("mean_kwh = None             # average use in a month",
     "base_kwh = None             # the line at zero cooling degree days",
     "kwh_per_cdd = None          # the slope",
     "r2_cooling = None           # R2 with cooling only",
     "slope_means = ''            # what the slope tells the building manager, in a sentence"),
md("## Add the cold",
   "",
   "Two kinds of weather, so two slopes. Here it is for the office, with a stand-in column of zeros; "
   "use your `hdd` column in its place for your building. How much did R² change?"),
code("X = np.column_stack([np.ones(len(office)), office['cdd'], np.zeros(len(office))])",
     "b, *_ = np.linalg.lstsq(X, office['kwh'], rcond=None)",
     "print('base, per cooling degree day, per heating degree day:', b.round(1))"),
md("**Your building.** Use both columns. Then ask your model for a month with 500 cooling degree "
   "days and no heating, and find the month it misses by the most."),
code("r2_both = None              # R2 with cooling and heating",
     "kwh_at_500 = None           # use in a month with 500 cooling and 0 heating degree days",
     "worst_month = ''            # like '2023-07'",
     "why_miss = ''               # what could have happened that month?",
     "not_weather = ''            # what else decides this building's use, and how would you find out?"),
md("## Now the streamlined version",
   "",
   "The line as a function, checked against the steps. Try it on every building. Which two are least "
   "alike?"),
code("def fit_cooling(table):",
     "    slope, base = np.polyfit(table['cdd'], table['kwh'], 1)",
     "    r2 = np.corrcoef(table['cdd'], table['kwh'])[0, 1]**2",
     "    return base, slope, r2",
     "",
     "gap = relative(fit_cooling(office)[2], r2)",
     "assert gap < AGREEMENT_RTOL, 'the function and the steps disagree'"),
md("## Before you submit",
   "",
   "Choose Run All from the top, check that nothing is listed as blank, and submit this notebook."),
code("answers = {'building': BUILDING, 'guess_percent': guess_percent, 'hdd_2024': hdd_2024,",
     "           'mean_kwh': mean_kwh, 'base_kwh': base_kwh, 'kwh_per_cdd': kwh_per_cdd,",
     "           'r2_cooling': r2_cooling, 'slope_means': slope_means, 'r2_both': r2_both,",
     "           'kwh_at_500': kwh_at_500, 'worst_month': worst_month,",
     "           'why_miss': why_miss, 'not_weather': not_weather}",
     "print('Still blank:', [k for k in answers if answers[k] in (None, '')] or 'nothing')",
     "print('REE3310-HW7', json.dumps(answers, default=float))"),
]


def verify():
    """The shape this notebook promises, checked before it is written."""
    prose = " ".join(c["source"] for c in C if c["cell_type"] == "markdown")
    src = "\n".join(c["source"] for c in C if c["cell_type"] == "code")
    assert len(C) + 1 <= 25, len(C)      # + the setup pair, - the import cell it absorbs
    assert len(prose.split()) < 700, len(prose.split())
    assert "invented" in prose.lower()
    for i, c in enumerate(C):
        if c["cell_type"] == "code":
            assert C[i - 1]["cell_type"] == "markdown", i
            compile(c["source"], f"cell {i}", "exec")
    for word in ("solution", "answer key"):
        assert word not in prose + src, word
    print(len(C), "cells,", len(prose.split()), "words of prose")


if __name__ == "__main__":
    verify()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        json.dump({"cells": C, "metadata": {"kernelspec": {"display_name": "Python 3",
                   "language": "python", "name": "python3"}, "language_info": {"name": "python"}},
                   "nbformat": 4, "nbformat_minor": 5}, f, indent=1, ensure_ascii=False)
        f.write("\n")
    print(OUT)
