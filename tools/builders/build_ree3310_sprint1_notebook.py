# -*- coding: utf-8 -*-
"""build_ree3310_sprint1_notebook.py -> notebooks/ree3310/sprint1_example.ipynb

REE 3310 Sprint 1, a worked example of the path the sprint report takes: check a table, summarize
it, find a trend and an oddity, and draw the figure to defend.

THE DESIGN. It uses Louisiana's power plants, which no homework touches, so it shows the shape of a
report without doing anyone's. It draws both findings side by side and stops: which one deserves
attention first is the report's question, and it is asked, not answered. Nor does it name what
happened in September 2021 or say which plants on the list do not fit that story. Those are for the
room; the instructor's guide has them.

THE CODE COLUMN. Some monthly figures are a yearly total EIA spread out (see the data's sidecar), so
the check that the oddity is real repeats it with only the plants that report every month.

    python tools/builders/build_ree3310_sprint1_notebook.py
    python tools/sync_setup_cells.py
    python tools/add_colab_badges.py
    python tools/execute_notebooks.py ree3310/sprint1 --inplace
    python tools/check_notebooks.py ree3310
"""
import json
import os
import uuid

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "notebooks", "ree3310", "sprint1_example.ipynb")


def md(*lines):
    return {"cell_type": "markdown", "id": uuid.uuid4().hex[:8], "metadata": {},
            "source": "\n".join(lines)}


def code(*lines):
    return {"cell_type": "code", "id": uuid.uuid4().hex[:8], "execution_count": None,
            "metadata": {}, "outputs": [], "source": "\n".join(lines)}


C = [
md("# From a Table to a Finding",
   "",
   "*REE 3310, Sprint 1 example.* This is the path your report takes, on data that is not yours: "
   "every power plant in Louisiana, every month, for seven years. The reader is someone who runs a "
   "power system and has not seen the table.",
   "",
   "What is changing, what looks wrong, and which deserves attention first? Before you go on, "
   "write down one guess for each."),
code("import matplotlib.pyplot as plt",
     "import pandas as pd",
     "from esm.tolerance import AGREEMENT_RTOL, relative"),
md("## The table",
   "",
   "One row is one plant, one fuel, one month. `mwh` is megawatt-hours sent out. `reports` says how "
   "often the plant files: M is every month, A is once a year. The agency's own guide does not say "
   "what AM means."),
code("d = pd.read_csv('../../data/ree3310/louisiana_power.csv', parse_dates=['month'])",
     "print(len(d), 'rows,', d['plant_id'].nunique(), 'plants')",
     "d.head()"),
md("## Check it before you use it",
   "",
   "Blanks, impossible values, and names. How can a power plant make less than nothing?"),
code("print('blank months:', d['mwh'].isna().sum())",
     "print('negative months:', (d['mwh'] < 0).sum())",
     "print('plant names:', d['plant'].nunique(), ' plant IDs:', d['plant_id'].nunique())",
     "by_code = d.groupby('reports', dropna=False)['mwh'].sum()",
     "(100 * by_code / by_code.sum()).round(1)"),
md("A plant that files once a year still has twelve monthly numbers here. Where did they come from? "
   "And who has no code at all?"),
code("d[d['reports'].isna()].groupby(['plant_id', 'plant'])['mwh'].agg(['count', 'sum']).round()"),
md("## Keep a log",
   "",
   "Every choice, how many rows it touched, and why. Would you have made the same ones?"),
code("log = pd.DataFrame([",
     "    ['blank month', 'left out', d['mwh'].isna().sum(), 'nothing was reported'],",
     "    ['negative month', 'kept', (d['mwh'] < 0).sum(), 'a plant can use more than it makes'],",
     "    ['row that is not a plant', 'kept', d['reports'].isna().sum(), 'the total needs it'],",
     "    ['plant that changed its name', 'grouped by ID', '', 'the ID stays the same'],",
     "], columns=['what I saw', 'what I did', 'rows', 'why'])",
     "clean = d.dropna(subset=['mwh'])",
     "log"),
md("## Where is it going?",
   "",
   "Add up each fuel by year, in millions of megawatt-hours. Which columns have a direction, and "
   "which only move around?"),
code("clean = clean.assign(year=clean['month'].dt.year)",
     "by_year = clean.pivot_table(index='year', columns='fuel', values='mwh', aggfunc='sum') / 1e6",
     "by_year['total'] = by_year.sum(axis=1)",
     "by_year.round(1)"),
md("## What repeats?",
   "",
   "The same total, month by month. What would you expect next July to look like?"),
code("# alt: line chart of Louisiana's electricity generation each month from 2019 to 2025. It peaks",
     "# every summer, falls every spring and fall, and has no clear direction over the seven years.",
     "total = clean.groupby('month')['mwh'].sum() / 1e6",
     "plt.figure(figsize=(9, 3.5))",
     "plt.plot(total)",
     "plt.ylim(0)",
     "plt.ylabel('million MWh a month')",
     "plt.title('All Louisiana power plants')",
     "plt.show()"),
md("## What does not fit?",
   "",
   "Take the pattern out: compare each month with the middle value of the same month over the seven "
   "years. Here are the five largest gaps. Which would you look into first?"),
code("typical = total.groupby(total.index.month).transform('median')",
     "gap = total - typical",
     "worst = gap.abs().sort_values(ascending=False).index[:5]",
     "pd.DataFrame({'made': total, 'typical': typical, 'gap': gap}).loc[worst].round(2)"),
md("## Mistake, event or change?",
   "",
   "Is it only the plants that file once a year? Repeat the check with the ones that report "
   "every month. Then look at the months on either side."),
code("measured = clean[clean['reports'] == 'M'].groupby('month')['mwh'].sum() / 1e6",
     "measured_gap = measured - measured.groupby(measured.index.month).transform('median')",
     "both = pd.DataFrame({'all plants': gap, 'monthly reports only': measured_gap})",
     "both.loc['2021-07':'2021-12'].round(2)"),
md("Which plants made less than usual that month? Look up where they are. What happened there, and "
   "does it explain every plant on the list?"),
code("september = clean[clean['month'].dt.month == 9]",
     "plants = september.pivot_table(index='plant_id', columns='year', values='mwh', aggfunc='sum') / 1e6",
     "plant_gap = (plants[2021] - plants.median(axis=1)).sort_values()",
     "names = clean.groupby('plant_id')['plant'].last()",
     "pd.DataFrame({'plant': names[plant_gap.index[:8]], 'gap': plant_gap[:8].round(2)})"),
md("## The figure you would defend",
   "",
   "Two findings, and each title says what its chart shows. A report leads with one. Which would "
   "you put first for this reader, and what would the other one have to do to change your mind?"),
code("# alt: two charts. Left, solar generation over the previous twelve months climbs from near zero",
     "# in 2020 to above two million megawatt-hours in 2025, most of it after 2023. Right, monthly",
     "# generation for each year, with 2021 below every other year in September.",
     "solar = clean[clean['fuel'] == 'solar'].groupby('month')['mwh'].sum().rolling(12).sum() / 1e6",
     "SEPT = '2021-09-01'",
     "drop = -100 * gap[SEPT] / typical[SEPT]",
     "fig, (left, right) = plt.subplots(1, 2, figsize=(11, 4))",
     "left.plot(solar)",
     "left.set_title(f'Solar went from {solar[\"2020-12-01\"]:.2f} to {solar.iloc[-1]:.1f} million MWh a year')",
     "left.set_ylabel('million MWh, previous 12 months')",
     "for year, t in total.groupby(total.index.year):",
     "    right.plot(t.index.month, t, color='C1' if year == 2021 else '0.8', lw=2.5 if year == 2021 else 1.2)",
     "right.annotate('2021', (9, total[SEPT]), xytext=(9.3, total[SEPT] - 0.7))",
     "right.set_title(f'September 2021 was {drop:.0f}% below a typical September')",
     "right.set_ylabel('million MWh a month')",
     "right.set_xlabel('month')",
     "right.set_ylim(0)",
     "left.set_ylim(0)",
     "plt.tight_layout()",
     "plt.show()"),
md("## Now the streamlined version",
   "",
   "The gap from a typical month, as a function you can point at another table. Checked against the "
   "steps above.",
   "",
   "Your report needs its own data, its own question and its own log. Say your first sentence out "
   "loud: could the reader act on it?"),
code("def gap_from_typical(series):",
     "    return series - series.groupby(series.index.month).transform('median')",
     "",
     "check = relative(gap_from_typical(total)[SEPT], gap[SEPT])",
     "assert check < AGREEMENT_RTOL, 'the function and the steps disagree'",
     "gas = clean[clean['fuel'] == 'gas'].groupby('month')['mwh'].sum() / 1e6",
     "print(f'gas only, September 2021: {gap_from_typical(gas)[SEPT]:.2f} million MWh')"),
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
