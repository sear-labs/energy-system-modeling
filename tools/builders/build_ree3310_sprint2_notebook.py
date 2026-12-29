# -*- coding: utf-8 -*-
"""build_ree3310_sprint2_notebook.py -> notebooks/ree3310/sprint2_example.ipynb

REE 3310 Sprint 2 example, "Two Methods, One Question": the path the Sprint 2 report takes, on a question
the report does not ask.

THE DESIGN. A city wants to buy wind power from one of five states. Over the whole
year New Mexico and Iowa tie, and a bootstrap calls it a coin flip. In its worst month Iowa makes far less
than New Mexico, and over the summer California, last for the year, comes first. The question decides the
method and the method decides the answer. The notebook shows the rankings and asks which one the reader
needs; it does not say.

    python tools/builders/build_ree3310_sprint2_notebook.py     (then sync, badges, execute, check, as in hw2)
"""
import json
import os
import uuid

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "notebooks", "ree3310", "sprint2_example.ipynb")


def md(*lines):
    return {"cell_type": "markdown", "id": uuid.uuid4().hex[:8], "metadata": {}, "source": "\n".join(lines)}


def code(*lines):
    return {"cell_type": "code", "id": uuid.uuid4().hex[:8], "execution_count": None,
            "metadata": {}, "outputs": [], "source": "\n".join(lines)}


C = [
md("# Two Methods, One Question",
   "",
   "*REE 3310, Sprint 2 example.* This is the path your report takes, on a question that is not yours. A city in "
   "Texas wants to sign a contract with a wind farm and can choose from five states. The reader is the person who "
   "signs. Which state?",
   "",
   "Before you go on, write down how you would measure it."),
code("import matplotlib.pyplot as plt",
     "import numpy as np",
     "import pandas as pd",
     "from esm.tolerance import AGREEMENT_RTOL, relative"),
md("## The table",
   "",
   "One row is one wind farm in one month of 2024. Only farms that opened before 2024 are here. Why leave the new "
   "ones out?"),
code("d = pd.read_csv('../../data/ree3310/wind_by_month_2024.csv')",
     "print(d.groupby('state')['plant_id'].nunique())",
     "print('blank months:', d['mwh'].isna().sum())",
     "d.head()"),
md("## Capacity factor, month by month",
   "",
   "What the farms made, as a percent of what they could have made. Months have different lengths, so each gets its "
   "own number of hours."),
code("clean = d.dropna(subset=['mwh']).copy()",
     "days = pd.to_datetime(dict(year=2024, month=clean['month'], day=1)).dt.days_in_month",
     "clean['could_make'] = clean['capacity_mw'] * days * 24",
     "clean[['mwh', 'could_make']].describe().round()"),
md("## Method 1: the year",
   "",
   "Everything a state's farms made over everything they could have made. This is the usual answer."),
code("year = clean.groupby('state')[['mwh', 'could_make']].sum()",
     "by_year = (100 * year['mwh'] / year['could_make']).sort_values(ascending=False)",
     "by_year.round(1)"),
md("## Method 2: the worst month",
   "",
   "The city needs power every month, so look at the month when each state made the least. Predict: will the order "
   "change?"),
code("month = clean.groupby(['state', 'month'])[['mwh', 'could_make']].sum()",
     "by_month = (100 * month['mwh'] / month['could_make']).unstack('state')",
     "pd.DataFrame({'worst month': by_month.idxmin(), 'percent': by_month.min().round(1)}).sort_values(",
     "    'percent', ascending=False)"),
md("Two states were level at the top of the first list. Where are they now? What is each method assuming about what "
   "the city needs?"),
code("# alt: line chart of wind capacity factor by month in 2024 for five states. Iowa is highest in spring",
     "# and falls to about 20 percent in July. New Mexico stays above 26 percent all year.",
     "plt.figure(figsize=(9, 4))",
     "for state in by_month:",
     "    bold = state in ('IA', 'NM')",
     "    plt.plot(by_month[state], linewidth=3 if bold else 1.2, color=None if bold else '#9AA5AD')",
     "    plt.text(12.5 if state == 'OK' else 12.1, by_month[state][12], state)",
     "plt.ylim(0, 60)",
     "plt.xticks(range(1, 13))",
     "plt.xlabel('month of 2024')",
     "plt.ylabel('capacity factor, percent')",
     "plt.title('The best state depends on the month')",
     "plt.show()"),
md("## How sure are you?",
   "",
   "One state has far more farms than the other. Suppose a few different farms had been built. Draw farms from each "
   "state again, with repeats allowed, and see how often each of the top two comes out ahead for the year."),
code("SEED = 3310",
     "rng = np.random.default_rng(SEED)",
     "farms = clean.groupby(['state', 'plant_id'])[['mwh', 'could_make']].sum()",
     "iowa, new_mexico = farms.loc['IA'].to_numpy(), farms.loc['NM'].to_numpy()",
     "ahead = 0",
     "for i in range(2000):",
     "    a = rng.choice(iowa, len(iowa)).sum(axis=0)",
     "    b = rng.choice(new_mexico, len(new_mexico)).sum(axis=0)",
     "    ahead += a[0] / a[1] > b[0] / b[1]",
     "print(f'Iowa ahead for the year in {100 * ahead / 2000:.0f} percent of redraws (seed {SEED})')"),
md("## What would change your mind?",
   "",
   "This is one year. The city uses the most power in August. Prices are not here, and neither are the wires "
   "between the farm and the city. Which of these could turn the answer around?"),
code("summer = clean[clean['month'].isin([6, 7, 8, 9])].groupby('state')[['mwh', 'could_make']].sum()",
     "(100 * summer['mwh'] / summer['could_make']).sort_values(ascending=False).round(1)"),
md("## Now the streamlined version",
   "",
   "One function for all three answers, checked against the steps above.",
   "",
   "Your report has its own question. Which method did you turn down, and would it have changed the answer?"),
code("def capacity_factor(table):",
     "    return 100 * table['mwh'].sum() / table['could_make'].sum()",
     "",
     "all_year = capacity_factor(clean[clean['state'] == 'IA'])",
     "gap = relative(all_year, by_year['IA'])",
     "assert gap < AGREEMENT_RTOL, 'the function and the steps disagree'",
     "print(f'Iowa, all year: {all_year:.1f} percent')"),
]


def verify():
    """The shape this homework promises, checked before it is written."""
    prose = " ".join(c["source"] for c in C if c["cell_type"] == "markdown")
    src = "\n".join(c["source"] for c in C if c["cell_type"] == "code")
    assert len(C) + 1 <= 25, len(C)      # + the setup pair, - the import cell it absorbs
    assert len(prose.split()) < 700, len(prose.split())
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
