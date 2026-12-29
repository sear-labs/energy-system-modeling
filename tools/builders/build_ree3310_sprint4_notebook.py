# -*- coding: utf-8 -*-
"""build_ree3310_sprint4_notebook.py -> notebooks/ree3310/sprint4_example.ipynb

REE 3310 Sprint 4 worked example: a weather-adjusted before-and-after, with a quiet year as the test of
the method. The report uses other buildings (retrofit_energy.csv).

The data are invented (see the sidecars in data/ree3310). The prose asks and does not tell.
"""
import json
import os
import uuid

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "notebooks", "ree3310", "sprint4_example.ipynb")


def md(*lines):
    return {"cell_type": "markdown", "id": uuid.uuid4().hex[:8], "metadata": {},
            "source": "\n".join(lines)}


def code(*lines):
    return {"cell_type": "code", "id": uuid.uuid4().hex[:8], "execution_count": None,
            "metadata": {}, "outputs": [], "source": "\n".join(lines)}


C = [
md("# Did It Work, or Was It the Weather?",
   "",
   "*REE 3310, Sprint 4 example.* A library got new lighting and cooling controls at the end of 2024. "
   "Its use went down the next year. The reader is the city manager, who has nine more libraries and "
   "wants to know whether to do the same there.",
   "",
   "The library and the city are invented. Before you go on, write down what would convince you."),
code("import matplotlib.pyplot as plt",
     "import numpy as np",
     "import pandas as pd",
     "from esm.tolerance import AGREEMENT_RTOL, relative"),
md("## What the bills say",
   "",
   "Yearly totals, and the change after the project. If you stopped here, what would you tell the "
   "city manager?"),
code("lib = pd.read_csv('../../data/ree3310/library_energy.csv')",
     "lib['year'] = lib['month'].str[:4].astype(int)",
     "by_year = lib.groupby('year')['kwh'].sum()",
     "bills = by_year[2025] / by_year[2024] - 1",
     "print(by_year.to_string())",
     "print(f'2025 against 2024: {bills:.1%}')"),
md("## What the weather did",
   "",
   "Degree days for the same three years. Was 2025 a fair year to compare with?"),
code("w = pd.read_csv('../../data/ree3310/example_city_temperature.csv', parse_dates=['date'])",
     "w['month'] = w['date'].dt.strftime('%Y-%m')",
     "w['cdd'] = (w['avg_temp_f'] - 65).clip(lower=0)",
     "w['hdd'] = (65 - w['avg_temp_f']).clip(lower=0)",
     "t = lib.merge(w.groupby('month')[['cdd', 'hdd']].sum(), on='month', validate='one_to_one')",
     "t.groupby('year')[['cdd', 'hdd']].sum().round()"),
md("## Draw it, then fit it",
   "",
   "The two years before the project, one dot for each month. Would you put a line through these? "
   "Which months would it miss?"),
code("# alt: scatter plot with one dot for each month of 2023 and 2024: the library's cooling degree",
     "# days across, and its electricity use up.",
     "before, after = t[t['year'] < 2025], t[t['year'] == 2025]",
     "plt.scatter(before['cdd'], before['kwh'])",
     "plt.xlabel('cooling degree days in the month')",
     "plt.ylabel('kWh in the month')",
     "plt.ylim(0)",
     "plt.show()"),
md("## Learn from before",
   "",
   "Cooling and heating each get a slope, from the same two years. Why leave 2025 out? Look at R² and "
   "the usual miss before you go on: would you trust this fit to stand in for the old library?"),
code("X = np.column_stack([np.ones(len(before)), before['cdd'], before['hdd']])",
     "b, *_ = np.linalg.lstsq(X, before['kwh'], rcond=None)",
     "miss = before['kwh'] - X @ b",
     "r2 = 1 - (miss**2).sum() / ((before['kwh'] - before['kwh'].mean())**2).sum()",
     "print('base, per cooling, per heating degree day:', b.round(1))",
     "print(f'R2: {r2:.2f}')",
     "print(f'usual monthly miss: {miss.std():,.0f} kWh of {before[\"kwh\"].mean():,.0f}')"),
md("## What would 2025 have been?",
   "",
   "Give the old library the new year's weather. The gap between that and the meter is the change the "
   "weather does not explain. Is that the same as what the project saved?"),
code("X25 = np.column_stack([np.ones(len(after)), after['cdd'], after['hdd']])",
     "expected = pd.Series(X25 @ b, index=after['month'])",
     "actual = after.set_index('month')['kwh']",
     "adjusted = actual.sum() / expected.sum() - 1",
     "print(f'bills alone: {bills:.1%}')",
     "print(f'after weather: {adjusted:.1%}')"),
md("## Try it on a year when nothing happened",
   "",
   "Learn from 2023 alone, then predict 2024. There was no project, so the right answer is zero. How "
   "far off is it, and what does that say about the number above?"),
code("y23, y24 = t[t['year'] == 2023], t[t['year'] == 2024]",
     "X23 = np.column_stack([np.ones(12), y23['cdd'], y23['hdd']])",
     "X24 = np.column_stack([np.ones(12), y24['cdd'], y24['hdd']])",
     "b23, *_ = np.linalg.lstsq(X23, y23['kwh'], rcond=None)",
     "quiet = y24['kwh'].sum() / (X24 @ b23).sum() - 1",
     "print(f'2024, no project: {quiet:.1%}')"),
md("## The figure you would defend",
   "",
   "Which months carry the result? What could someone else say caused the gap? The title below only names "
   "the building; write one that says what you would tell the city manager."),
code("# alt: two lines for the twelve months of 2025. The dashed line is the use expected from the",
     "# weather; the solid line is the meter.",
     "plt.figure(figsize=(9, 4))",
     "plt.plot(range(1, 13), expected, '--', label='expected from the weather')",
     "plt.plot(range(1, 13), actual, label='metered')",
     "plt.ylim(0)",
     "plt.xlabel('month of 2025')",
     "plt.ylabel('kWh')",
     "plt.title('The library, 2025')           # change this",
     "plt.legend()",
     "plt.show()"),
md("## Now the streamlined version",
   "",
   "The whole comparison as a function, checked against the steps.",
   "",
   "Your report uses a different building, from `retrofit_energy.csv`. Read what its owner reported in "
   "`retrofit_projects.csv` first. What would you tell the owner to do next, and what would change your "
   "mind?"),
code("def change_after_weather(table, learn, judge):",
     "    a, z = table[table['year'].isin(learn)], table[table['year'].isin(judge)]",
     "    X = np.column_stack([np.ones(len(a)), a['cdd'], a['hdd']])",
     "    b, *_ = np.linalg.lstsq(X, a['kwh'], rcond=None)",
     "    expected = b[0] + b[1] * z['cdd'] + b[2] * z['hdd']",
     "    return z['kwh'].sum() / expected.sum() - 1",
     "",
     "gap = relative(change_after_weather(t, [2023, 2024], [2025]), adjusted)",
     "assert gap < AGREEMENT_RTOL, 'the function and the steps disagree'"),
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
