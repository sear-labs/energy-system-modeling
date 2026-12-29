# -*- coding: utf-8 -*-
"""build_ree3310_hw5_notebook.py -> notebooks/ree3310/hw5_one_chart_one_reader.ipynb

REE 3310 Homework 5, "One Chart, One Reader": a team rebuilds a chart it already made for one named
reader.

THE DESIGN. The worked chart is New Jersey's cast-iron pipe from Homework 1's table, drawn twice: one
state, because the worked reader is deciding about their own street. The
team then brings its own chart, so there is no shared right answer. What can be checked is whether the
number in the title can be found in the data: `key_number` is calculated in the notebook, and
`headline` has to contain it. The rest is read by the instructor.

THE LAST CELL prints one line, REE3310-HW5 {json}, which the instructor's checker reads. The keys are
fixed: change them here and the checker stops finding them.

    python tools/builders/build_ree3310_hw5_notebook.py
    python tools/sync_setup_cells.py
    python tools/add_colab_badges.py
    python tools/execute_notebooks.py ree3310/hw5 --inplace
    python tools/check_notebooks.py ree3310
"""
import json
import os
import uuid

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "notebooks", "ree3310", "hw5_one_chart_one_reader.ipynb")


def md(*lines):
    return {"cell_type": "markdown", "id": uuid.uuid4().hex[:8], "metadata": {},
            "source": "\n".join(lines)}


def code(text):
    return {"cell_type": "code", "id": uuid.uuid4().hex[:8], "execution_count": None,
            "metadata": {}, "outputs": [], "source": text.strip("\n")}


C = [
md("# One Chart, One Reader",
   "",
   "*REE 3310, Homework 5.* A chart that helped you find something is rarely the chart that helps someone "
   "else see it. Take one your team already made, in Sprint 1 or Sprint 2, and rebuild it for one person.",
   "",
   "One example is worked first, on the gas pipeline table from Homework 1. Then it is your turn."),
code("""
import json
import matplotlib.pyplot as plt
import pandas as pd
from esm.tolerance import AGREEMENT_RTOL, relative
"""),
md("## A chart for ourselves",
   "",
   "Every kind of pipe in New Jersey, every year. What is it good for? What would a homeowner make of it?"),
code("""
# alt: line chart of miles of gas pipe in New Jersey from 2010 to 2024 with four lines: total,
# plastic, cast iron and bare steel. The last two are close to the axis.
d = pd.read_csv('../../data/ree3310/gas_pipelines.csv')
d = d[d['state'] == 'NJ']
kinds = ['miles_total', 'miles_plastic', 'miles_cast_iron', 'miles_bare_steel']
by_year = d.groupby('year')[kinds].sum()
by_year.plot(figsize=(9, 4), title='NJ miles by material')
plt.show()
"""),
md("## Name the reader",
   "",
   "Say who, and what they have to decide. Here: the chair of a neighborhood group in an old part of Newark, "
   "who has been told the gas company will dig up the street and wants to know whether to object. What do "
   "they already know? What would they not care about?"),
code("""
iron = by_year['miles_cast_iron']
fell = 100 * (iron[2010] - iron[2024]) / iron[2010]
print(f'{iron[2010]:,.0f} miles in 2010, {iron[2024]:,.0f} in 2024: down {fell:.0f}%')
"""),
md("## Rebuild it",
   "",
   "Compare the two charts. List every difference you can find. Which one mattered most for this reader?"),
code("""
# alt: line chart of cast-iron gas pipe in New Jersey, falling steadily from 2010 to 2024. The
# first and last values are written on the line and the title states the drop.
fig, ax = plt.subplots(figsize=(9, 4.5))
ax.plot(iron.index, iron, color='#DE6B1A', lw=3)
ax.text(2010, iron[2010] + 200, f'{iron[2010]:,.0f} miles', ha='center', fontsize=12)
ax.text(2024, iron[2024] + 450, f'{iron[2024]:,.0f} miles', ha='center', fontsize=12)
ax.set_title(f'New Jersey is replacing its oldest gas pipe: {fell:.0f}% is gone since 2010',
             loc='left', fontsize=15, fontweight='bold')
ax.set_ylim(0, iron.max() * 1.15)
ax.set_xlim(2009, 2025)
ax.set_yticks([])
ax.spines[['top', 'right', 'left']].set_visible(False)
ax.annotate('Cast-iron gas pipe under New Jersey streets. Source: PHMSA annual reports.',
            (0, -0.14), xycoords='axes fraction', fontsize=10)
fig.tight_layout()
plt.show()
"""),
md("## Your first version",
   "",
   "Bring your own chart: paste the code that made it below, and load your data the way you did then. Leave "
   "it as ugly as it was."),
code("""
# your original chart here

chart_from = ''             # which assignment it came from, and what it shows
"""),
md("## Your reader",
   "",
   "One person, not \"the public\". A job or a role, a place, and a decision they have to make."),
code("""
reader = ''                 # who, and where
reader_decides = ''         # what they have to decide
"""),
md("## Your sentence",
   "",
   "Calculate the one number this reader needs, in the cell, from your data. Then write the title around it. "
   "The number has to appear in the title. Would the reader know what it means without asking?"),
code("""
key_number = None           # calculated from your data, not typed
headline = ''               # the title of your new chart, with that number in it
"""),
md("## Your second version",
   "",
   "Draw it. Then cover everything but the title. Does the picture still say the same thing?"),
code("""
# your new chart here

changed = ''                # one sentence: what you changed and why
left_out = ''               # what the first chart showed that this one does not
"""),
md("## Ten seconds",
   "",
   "Show the new chart to someone who is not in this class. Take it away after ten seconds and ask what it "
   "said. Write down their words, not yours."),
code("""
tester_said = ''            # their words
"""),
md("## Now the streamlined version",
   "",
   "The percent change as a function, checked against the worked example. Does your own title survive if you "
   "start one year later?"),
code("""
def percent_drop(series, first, last):
    return 100 * (series[first] - series[last]) / series[first]

gap = relative(percent_drop(iron, 2010, 2024), fell)
assert gap < AGREEMENT_RTOL, 'the function and the steps disagree'
print(f'{percent_drop(iron, 2011, 2024):.0f}% if you start in 2011')
"""),
md("## Before you submit",
   "",
   "Choose Run All from the top, check that nothing is listed as blank and that both of your charts show, "
   "and submit this notebook."),
code("""
answers = {'chart_from': chart_from, 'reader': reader, 'reader_decides': reader_decides,
           'key_number': key_number, 'headline': headline, 'changed': changed,
           'left_out': left_out, 'tester_said': tester_said}
print('Still blank:', [k for k in answers if answers[k] in (None, '')] or 'nothing')
print('REE3310-HW5', json.dumps(answers, default=float))
"""),
]


def verify():
    """The shape this notebook promises, checked before it is written."""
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
