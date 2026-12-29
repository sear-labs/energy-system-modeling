# -*- coding: utf-8 -*-
"""build_ree3310_hw4_notebook.py -> notebooks/ree3310/hw4_comparing_generators.ipynb

REE 3310 Homework 4, "Comparing Generators": capacity factor for two kinds of generator, and whether the
difference is real or a few odd plants.

THE DESIGN. Wind and solar are worked for the whole country, including a shuffle test, because it needs no
formula (one numpy call deals a thousand shuffles, so there is no loop above the streamlined section): if the labels did not matter, how often would shuffling them
give a gap this big? The team compares two other kinds in its own state. The data are left as filed, so
some plants are over 100 percent (EIA-860 and EIA-923 do not always count the same units), some opened
during 2024 and look weak, and some have no generation. The notebook asks about them and does not say.
Median plant and group total are both asked for because they answer different questions.

Blanks are None or an empty string, so Run All works as shipped. The shuffle result is random, so it is
recorded and not scored exactly.

THE LAST CELL prints REE3310-HW4 {json} for the instructor's checker. The keys are fixed.

    python tools/builders/build_ree3310_hw4_notebook.py     (then sync, badges, execute, check, as in hw2)
"""
import json
import os
import uuid

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "notebooks", "ree3310", "hw4_comparing_generators.ipynb")


def md(*lines):
    return {"cell_type": "markdown", "id": uuid.uuid4().hex[:8], "metadata": {}, "source": "\n".join(lines)}


def code(*lines):
    return {"cell_type": "code", "id": uuid.uuid4().hex[:8], "execution_count": None,
            "metadata": {}, "outputs": [], "source": "\n".join(lines)}


C = [
md("# Comparing Generators",
   "",
   "*REE 3310, Homework 4.* Some power plants run almost every hour of the year. Others wait. Here is every "
   "plant in the country with at least 10 megawatts, and what it made in 2024.",
   "",
   "Wind and solar are worked for the whole country. You compare two other kinds, in your state."),
code("import json",
     "import matplotlib.pyplot as plt",
     "import numpy as np",
     "import pandas as pd",
     "from esm.tolerance import AGREEMENT_RTOL, relative"),
md("## The table",
   "",
   "One row is one kind of generator at one plant. `capacity_mw` is the most it is built to make. `mwh` is what "
   "it made all year. `opened` is the year its first unit started. Nobody has cleaned it."),
code("d = pd.read_csv('../../data/ree3310/generators_2024.csv')",
     "print(len(d), 'rows')",
     "print(d['type'].value_counts())",
     "d.head()"),
md("## Capacity factor",
   "",
   "What a plant made, as a percent of what it would have made running flat out all year. 2024 was a leap year. "
   "Before you run it, which kind do you expect at the top, and what number?"),
code("HOURS = 8784",
     "d['cf'] = 100 * d['mwh'] / (d['capacity_mw'] * HOURS)",
     "d.groupby('type')['cf'].agg(['count', 'min', 'median', 'max']).round(1)"),
md("Look at the smallest and largest values. Could each of them be true?"),
code("d[(d['cf'] > 100) | (d['cf'] < 0)].sort_values('cf').tail(8)"),
md("**Your state.** Count the rows that cannot be right or cannot be used: over 100 percent, below zero, or "
   "blank. Then count the ones that opened in 2024. What would you do with each?"),
code("STATE = 'TX'                # change this: a state with at least 5 plants of each kind you compare",
     "mine = d[d['state'] == STATE]",
     "",
     "strange_rows = None         # over 100, below 0, or blank",
     "opened_2024 = None          # rows that opened in 2024"),
md("## Two kinds, side by side",
   "",
   "The median is the plant in the middle. The group total is everything the group made over everything it could "
   "have made. When would they disagree?"),
code("# alt: two overlapping histograms of capacity factor in 2024, one for wind plants and one for solar.",
     "wind = d[(d['type'] == 'wind') & d['cf'].between(0, 100)]",
     "solar = d[(d['type'] == 'solar') & d['cf'].between(0, 100)]",
     "wind_total = 100 * wind['mwh'].sum() / (wind['capacity_mw'].sum() * HOURS)",
     "solar_total = 100 * solar['mwh'].sum() / (solar['capacity_mw'].sum() * HOURS)",
     "print(len(wind), 'wind plants: median', round(wind['cf'].median(), 1), 'group total', round(wind_total, 1))",
     "print(len(solar), 'solar plants: median', round(solar['cf'].median(), 1), 'group total', round(solar_total, 1))",
     "plt.hist(wind['cf'], bins=range(0, 70, 2), alpha=0.6, label='wind')",
     "plt.hist(solar['cf'], bins=range(0, 70, 2), alpha=0.6, label='solar')",
     "plt.xlabel('capacity factor, percent')",
     "plt.ylabel('plants')",
     "plt.legend()",
     "plt.show()"),
md("**Your state.** Choose two kinds other than wind and solar together. Keep only the plants between 0 and 100 "
   "percent, as above."),
code("TYPE_A = ''                 # for example 'gas turbine'",
     "TYPE_B = ''",
     "",
     "plants_a = None",
     "plants_b = None",
     "median_a = None",
     "median_b = None",
     "total_a = None              # group total, percent",
     "total_b = None"),
md("## Real, or a few odd plants?",
   "",
   "Suppose the names meant nothing. Mix the plants up, deal them into two groups of the same sizes, and see how "
   "big a gap luck gives you. Do it a thousand times: each row of `deals` is one shuffle of all the plants."),
code("SEED = 3310",
     "rng = np.random.default_rng(SEED)",
     "gap = wind['cf'].median() - solar['cf'].median()",
     "everyone = np.concatenate([wind['cf'], solar['cf']])",
     "deals = rng.permuted(np.tile(everyone, (1000, 1)), axis=1)",
     "luck = np.median(deals[:, :len(wind)], axis=1) - np.median(deals[:, len(wind):], axis=1)",
     "as_big = (np.abs(luck) >= abs(gap)).sum()",
     "print(f'gap: {gap:.1f} points; luck did that well in', as_big or 'fewer than 1', 'of 1,000 shuffles, seed', SEED)"),
md("**Your two kinds.** Run the same shuffle. Then find the plant that fits its group worst and look it up. Would "
   "your answer survive without it?"),
code("luck_pct = None             # percent of shuffles with a gap as big as yours; 0 means fewer than 1 in 1,000",
     "real_why = ''               # a sentence or two: is the difference real? how do you know?",
     "odd_plant = None            # its plant_id",
     "odd_why = ''                # what is going on there?"),
md("## Now the streamlined version",
   "",
   "The group total as a function, checked against the steps above. Try it on your two kinds."),
code("def group_total(g):",
     "    return 100 * g['mwh'].sum() / (g['capacity_mw'].sum() * HOURS)",
     "",
     "gap = relative(group_total(solar), solar_total)",
     "assert gap < AGREEMENT_RTOL, 'the function and the steps disagree'",
     "print(round(group_total(wind), 1), round(group_total(solar), 1))"),
md("## Before you submit",
   "",
   "Write one sentence a grid planner could use, with a number in it. A plant that hardly runs: is it a waste of "
   "money, or is it there for a few hours? Then choose Run All from the top, check that nothing is listed as blank, and submit this notebook."),
code("finding = ''                # one sentence, with a number",
     "",
     "answers = {'state': STATE, 'strange_rows': strange_rows, 'opened_2024': opened_2024, 'type_a': TYPE_A,",
     "           'type_b': TYPE_B, 'plants_a': plants_a, 'plants_b': plants_b, 'median_a': median_a,",
     "           'median_b': median_b, 'total_a': total_a, 'total_b': total_b, 'luck_pct': luck_pct,",
     "           'real_why': real_why, 'odd_plant': odd_plant, 'odd_why': odd_why, 'finding': finding}",
     "print('Still blank:', [k for k in answers if answers[k] in (None, '')] or 'nothing')",
     "print('REE3310-HW4', json.dumps(answers, default=float))"),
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
