# -*- coding: utf-8 -*-
"""build_ree3310_hw3_notebook.py -> notebooks/ree3310/hw3_demand_patterns.ipynb

REE 3310 Homework 3, "Demand Patterns": the distribution of a year of hourly load, and the same hours
sorted from highest to lowest.

THE DESIGN. The whole Texas grid in 2023 is worked. The team repeats it for one weather zone and one
year, so 40 pairs are possible and two teams should not match. "Near the peak" is defined once, as at
or above 90 percent of the year's highest hour, so the count can be checked. The zones differ a lot on
purpose: Far West is flat (oil and gas work) and North Central is peaky, and the notebook asks why
without naming either. The second year is there because one year's count moves with the weather.

Blanks are None or an empty string, so Run All works as shipped. The guess is recorded, never scored.

THE LAST CELL prints REE3310-HW3 {json} for the instructor's checker. The keys are fixed.

    python tools/builders/build_ree3310_hw3_notebook.py     (then sync, badges, execute, check, as in hw2)
"""
import json
import os
import uuid

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "notebooks", "ree3310", "hw3_demand_patterns.ipynb")


def md(*lines):
    return {"cell_type": "markdown", "id": uuid.uuid4().hex[:8], "metadata": {}, "source": "\n".join(lines)}


def code(*lines):
    return {"cell_type": "code", "id": uuid.uuid4().hex[:8], "execution_count": None,
            "metadata": {}, "outputs": [], "source": "\n".join(lines)}


C = [
md("# Demand Patterns",
   "",
   "*REE 3310, Homework 3.* A power system is built for its busiest hour. How busy is it the rest of "
   "the time?",
   "",
   "The whole Texas grid is worked for 2023. You then do one part of Texas, in a year you choose."),
code("import json",
     "import matplotlib.pyplot as plt",
     "import pandas as pd",
     "from esm.tolerance import AGREEMENT_RTOL, relative"),
md("## The table",
   "",
   "One row is one hour, and `hour` is the hour ending. The numbers are average megawatts in that hour, "
   "for eight parts of Texas and the total. What would one column, added up, be in?"),
code("d = pd.read_csv('../../data/ree3310/texas_load.csv', parse_dates=['date'])",
     "d['year'] = d['date'].dt.year",
     "texas = d[d['year'] == 2023]['total']",
     "print(len(texas), 'hours in 2023')",
     "d.head()"),
md("## How is it spread out?",
   "",
   "Each bar counts the hours at that level. Before you run it, sketch what you expect. Would the average "
   "sit in the middle?"),
code("# alt: histogram of hourly load in Texas in 2023, bunched around 40 to 50 thousand megawatts with a",
     "# long tail to the right reaching 85 thousand. The average is to the right of the median.",
     "plt.figure(figsize=(8, 3.5))",
     "plt.hist(texas, bins=40, color='#0064B1')",
     "plt.axvline(texas.mean(), color='black', label='average')",
     "plt.axvline(texas.median(), color='black', linestyle='--', label='median')",
     "plt.xlabel('megawatts')",
     "plt.ylabel('hours')",
     "plt.legend()",
     "plt.show()"),
md("**Your part of Texas.** Pick a zone and a year. Then fill in the four numbers and draw the same chart."),
code("ZONE = 'coast'              # change this: any zone column in the table",
     "YEAR = 2024                 # change this: 2021 to 2025",
     "mine = d[d['year'] == YEAR][ZONE]",
     "",
     "hours = None                # rows in mine",
     "peak_mw = None              # the highest hour",
     "average_mw = None",
     "median_mw = None"),
md("Which is larger, your average or your median? What does that say about the shape? Your zone may not look "
   "like the whole state."),
code("# your histogram here",
     "",
     "shape_why = ''              # a sentence or two: what shape is it, and why might it be?"),
md("## Sort it",
   "",
   "Put the hours in order from highest to lowest and forget when they happened. This is a load duration "
   "curve. What can you read from it that the histogram hides? What did sorting throw away?"),
code("# alt: load duration curve for Texas in 2023. It starts at 85 thousand megawatts, falls steeply over",
     "# the first few hundred hours, slopes gently through the middle and ends near 33 thousand.",
     "ranked = texas.sort_values(ascending=False).reset_index(drop=True)",
     "plt.figure(figsize=(8, 3.5))",
     "plt.plot(ranked, color='#0064B1')",
     "plt.axhline(0.9 * texas.max(), color='black', linestyle='--', label='90 percent of the peak')",
     "plt.ylim(0)",
     "plt.xlabel('hours, from highest to lowest')",
     "plt.ylabel('megawatts')",
     "plt.legend()",
     "plt.show()"),
md("## How hard is it working?",
   "",
   "The load factor is the average as a percent of the peak. An hour is *near the peak* if it is at or above "
   "90 percent of the year's highest hour."),
code("load_factor = 100 * texas.mean() / texas.max()",
     "near_peak = (texas >= 0.9 * texas.max()).sum()",
     "print(f'load factor: {load_factor:.1f} percent')",
     "print(f'near the peak: {near_peak} of {len(texas)} hours')",
     "print(f'the top 100 hours use the last {ranked[0] - ranked[99]:,} megawatts')"),
md("**Your zone.** Guess first. The guess is not graded; leave it as it was."),
code("guess_hours = None          # your guess: hours a year near the peak",
     "",
     "load_factor_pct = None",
     "hours_near_peak = None      # at or above 90 percent of your zone's peak",
     "top_100_mw = None           # your peak minus your 100th highest hour"),
md("## Was it just that year?",
   "",
   "Do the same count for another year. If the two are far apart, which would you give someone who has to plan "
   "for next year?"),
code("OTHER_YEAR = None           # a different year",
     "hours_near_peak_other = None",
     "years_why = ''              # a sentence or two: how far apart are they, and what would you tell the planner?"),
md("## Now the streamlined version",
   "",
   "The count as a function, checked against the step-by-step answer. Try it on every zone. Which one is not "
   "like the others?"),
code("def hours_near(load, share=0.9):",
     "    return int((load >= share * load.max()).sum())",
     "",
     "gap = relative(hours_near(texas), near_peak)",
     "assert gap < AGREEMENT_RTOL, 'the function and the steps disagree'",
     "print(hours_near(texas), 'hours at 90 percent;', hours_near(texas, 0.8), 'at 80 percent')"),
md("## Before you submit",
   "",
   "Write one sentence for the person who has to build enough power plants for your zone, with a number in it. "
   "Then choose Run All from the top, check that nothing is listed as blank, and submit this notebook."),
code("finding = ''                # one sentence, with a number",
     "",
     "answers = {'zone': ZONE, 'year': YEAR, 'hours': hours, 'peak_mw': peak_mw, 'average_mw': average_mw,",
     "           'median_mw': median_mw, 'shape_why': shape_why, 'guess_hours': guess_hours,",
     "           'load_factor_pct': load_factor_pct, 'hours_near_peak': hours_near_peak,",
     "           'top_100_mw': top_100_mw, 'other_year': OTHER_YEAR,",
     "           'hours_near_peak_other': hours_near_peak_other, 'years_why': years_why, 'finding': finding}",
     "print('Still blank:', [k for k in answers if answers[k] in (None, '')] or 'nothing')",
     "print('REE3310-HW3', json.dumps(answers, default=float))"),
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
    for word in ("solution", "answer key", "Far West", "far_west"):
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
