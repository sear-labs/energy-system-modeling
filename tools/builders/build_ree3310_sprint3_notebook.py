# -*- coding: utf-8 -*-
"""build_ree3310_sprint3_notebook.py -> notebooks/ree3310/sprint3_example.ipynb

REE 3310 Sprint 3, a worked example: the Louisiana solar finding from the Sprint 1 example, told to
someone who would never have read the first version, then a one-file dashboard.

THE DESIGN. The reader is named before anything is drawn, and every later choice is checked against
that reader. The first chart is the honest exploratory one, kept so the two can be compared. The
notebook does not say which cuts were fair; it asks. It ends with the page a team could hand over,
because the assignment asks for one.

THE CODE COLUMN. The dashboard is a single Plotly figure with a menu of three choices, written out; the
function at the end makes all six. It is saved with `write_html`, the way the slides and Homework 6 do
it, with the library
inside the file (about 5 MB), so it opens without the internet and without Python.

    python tools/builders/build_ree3310_sprint3_notebook.py
    python tools/sync_setup_cells.py
    python tools/add_colab_badges.py
    python tools/execute_notebooks.py ree3310/sprint3 --inplace
    python tools/check_notebooks.py ree3310
"""
import json
import os
import uuid

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "notebooks", "ree3310", "sprint3_example.ipynb")


def md(*lines):
    return {"cell_type": "markdown", "id": uuid.uuid4().hex[:8], "metadata": {},
            "source": "\n".join(lines)}


def code(text):
    return {"cell_type": "code", "id": uuid.uuid4().hex[:8], "execution_count": None,
            "metadata": {}, "outputs": [], "source": text.strip("\n")}


C = [
md("# From a Finding to a Story",
   "",
   "*REE 3310, Sprint 3 example.* The Sprint 1 example found that Louisiana's solar power is growing. "
   "It was written for someone who runs a power system. Now the reader is a member of a parish council, "
   "the elected board of a Louisiana county, who votes next month on a permit for a solar farm.",
   "",
   "Before you go on: what does that person want to know, and what would they skip?"),
code("""
import matplotlib.pyplot as plt
import pandas as pd
import plotly.graph_objects as go
from esm.tolerance import AGREEMENT_RTOL, relative
"""),
md("## The chart we had",
   "",
   "Same table as before, added up by year. This chart is correct. Give it to the council member for ten "
   "seconds: what would they say it shows?"),
code("""
# alt: line chart of Louisiana generation by fuel, 2019 to 2025, with six lines and a legend. Gas is
# far above the rest at about 70 million megawatt-hours; the other five are crowded near the bottom.
d = pd.read_csv('../../data/ree3310/louisiana_power.csv', parse_dates=['month'])
d['year'] = d['month'].dt.year
by_year = d.pivot_table(index='year', columns='fuel', values='mwh', aggfunc='sum') / 1e6
by_year.plot(figsize=(9, 4), title='LA net generation by fuel, 2019-2025', ylabel='TWh')
plt.show()
"""),
md("## Write the sentence first",
   "",
   "A chart for a reader starts as a sentence they could repeat to someone else. Which of these numbers "
   "would mean something to a person who has never seen a megawatt-hour?"),
code("""
total = by_year.sum(axis=1)
share = 100 * by_year['solar'] / total
print(f"solar in 2025: {by_year['solar'][2025]:.2f} million MWh")
print(f"share of the state's power: {share[2025]:.1f}%")
print(f"one unit in every {100 / share[2025]:.0f}")
print(f"compared with 2023: {by_year['solar'][2025] / by_year['solar'][2023]:.0f} times as much")
"""),
md("## Two true sentences",
   "",
   "*Solar power in Louisiana grew eightfold in two years.* *Solar makes about one of every 43 units of "
   "the state's electricity.* Both come from the cell above. Who would use the first one alone? Who "
   "would use the second? What does this reader need?"),
code("""
story = pd.DataFrame({'solar, million MWh': by_year['solar'], 'share of all power, %': share})
story.round(2)
"""),
md("## The chart for this reader",
   "",
   "One idea, a title that says it, numbers on the bars, no legend and no code words. The second sentence "
   "goes under the title, where it cannot be missed. What else would you add, and what would you have to "
   "remove to make room?"),
code("""
# alt: bar chart of solar's share of Louisiana electricity each year. The bars are near zero through
# 2023, then 1.2 percent in 2024 and 2.3 percent in 2025, the last one highlighted.
fig, ax = plt.subplots(figsize=(9, 4.5))
colors = ['0.75'] * (len(share) - 1) + ['#DE6B1A']
bars = ax.bar(share.index.astype(str), share, color=colors)
ax.bar_label(bars, fmt='%.1f%%', fontsize=12, padding=3)
fig.suptitle('Solar is growing fast in Louisiana, from almost nothing', x=0.02, ha='left',
             fontsize=16, fontweight='bold')
ax.set_title('Share of the electricity made in the state each year. In 2025 it was about 1 unit in '
             f'{100 / share[2025]:.0f}.', loc='left', fontsize=11)
ax.set_yticks([])
ax.spines[['top', 'right', 'left']].set_visible(False)
ax.annotate('Source: U.S. Energy Information Administration, Form EIA-923', (0, -0.14),
            xycoords='axes fraction', fontsize=9)
fig.tight_layout()
plt.show()
"""),
md("## The same bars on a bigger scale",
   "",
   "Nothing about the numbers changes here except where the axis stops. Which version is honest for this "
   "reader? Is there a reader for whom you would choose the other one?"),
code("""
# alt: the same solar shares drawn on an axis from 0 to 100 percent. The bars are barely visible.
fig, ax = plt.subplots(figsize=(9, 2.8))
ax.bar(share.index.astype(str), share, color=colors)
ax.set_ylim(0, 100)
ax.set_ylabel('% of all power')
ax.set_title('The same numbers, on a scale from 0 to 100%', loc='left')
plt.show()
"""),
md("## What was left out",
   "",
   "Write it down, so that someone can ask for it. Which line here would a council member be annoyed to "
   "learn about later?"),
code("""
left_out = pd.DataFrame([
    ['the other five fuels', 'gas makes most of the power; solar is the question here'],
    ['the months', 'solar makes more in summer than in winter'],
    ['a few estimated numbers', 'some small plants file once a year'],
    ['cost, land and jobs', 'not in this table at all'],
], columns=['left out', 'why, or what it would have shown'])
left_out
"""),
md("## Let them explore it",
   "",
   "A dashboard is for the questions you did not think of. One chart and one menu: choose a fuel and see "
   "its years. Why does it open on solar? How would you add coal?"),
code("""
# alt: bar chart of yearly generation for one fuel, with a menu to choose solar, gas or nuclear. It
# opens on solar, which rises from almost nothing in 2019 to about 2.4 million megawatt-hours in 2025.
page = go.Figure()
page.add_bar(x=by_year.index, y=by_year['solar'], marker_color='#DE6B1A',
             hovertemplate='%{x}: %{y:.1f} million MWh<extra></extra>')
words = ', million megawatt-hours a year'
menu = [
    dict(label='solar', method='update',
         args=[{'y': [by_year['solar'].tolist()]}, {'title.text': 'solar' + words}]),
    dict(label='gas', method='update',
         args=[{'y': [by_year['gas'].tolist()]}, {'title.text': 'gas' + words}]),
    dict(label='nuclear', method='update',
         args=[{'y': [by_year['nuclear'].tolist()]}, {'title.text': 'nuclear' + words}]),
]
page.update_layout(title='solar' + words, title_font_size=18, font_size=18, height=300,
                   template='simple_white', margin=dict(l=45, r=15, t=90, b=35),
                   updatemenus=[dict(buttons=menu, x=0, xanchor='left', y=1.02, yanchor='bottom')])
page.show()
"""),
md("## One file, no Python needed",
   "",
   "`write_html` saves the chart and everything it needs. Then put a sentence above it and the source below. "
   "In Colab, find the file in the folder on the left, download it and double-click it. In ten seconds, what "
   "can you find out?"),
code("""
page.write_html('louisiana_power.html', div_id='chart')
with open('louisiana_power.html', encoding='utf-8') as f:
    html = f.read()
top = ('<h1>Is Louisiana building solar power?</h1><p>Yes, quickly, but from almost nothing: about one unit '
       f'in {100 / share[2025]:.0f} in 2025. Use the menu to compare it with other fuels.</p>')
bottom = '<p>Source: U.S. Energy Information Administration, Form EIA-923.</p>'
style = 'font-family:Arial;font-size:18px;max-width:900px;margin:auto;padding:0 12px'
html = html.replace('<head>', '<head><meta name="viewport" content="width=device-width">', 1)
html = html.replace('<html>', '<html lang="en">', 1)
html = html.replace('<body>', f'<body style="{style}">{top}', 1).replace('</body>', f'{bottom}</body>', 1)
with open('louisiana_power.html', 'w', encoding='utf-8') as f:
    f.write(html)
print(f'louisiana_power.html, {len(html) / 1e6:.1f} MB')
"""),
md("## Now the streamlined version",
   "",
   "The share of any fuel as a function, checked against the steps above, and a menu with all six fuels.",
   "",
   "Your report needs its own reader and its own finding. Show your chart to someone outside the class for "
   "ten seconds, take it away, and ask what it said. Was it your sentence?"),
code("""
def share_of(table, fuel):
    by = table.pivot_table(index='year', columns='fuel', values='mwh', aggfunc='sum')
    return 100 * by[fuel] / by.sum(axis=1)

check = relative(share_of(d, 'solar')[2025], share[2025])
assert check < AGREEMENT_RTOL, 'the function and the steps disagree'

def choice(fuel):
    return dict(label=fuel, method='update',
                args=[{'y': [by_year[fuel].tolist()]}, {'title.text': fuel + words}])

all_six = [choice(fuel) for fuel in by_year.columns]
assert choice('gas') == menu[1], 'the function and the menu disagree'
print(share_of(d, 'gas').round(1).to_dict())
print(len(all_six), 'choices instead of', len(menu))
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
