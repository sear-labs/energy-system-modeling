# -*- coding: utf-8 -*-
"""build_ree3310_hw6_notebook.py -> notebooks/ree3310/hw6_a_small_dashboard.ipynb

REE 3310 Homework 6, "A Small Dashboard": one HTML file, one or two charts, one control.

THE DESIGN. The worked page is built in four small steps on the gas pipeline table, with regions, so
no state's homework answer is on it. The team builds its own from its own Sprint 1 or 2 data. The last
part opens the team's file and reports what is in it (charts, menu or slider, a source line, size), so
the instructor's check and the team's check are the same one.

The page carries the Plotly library inside it (about 5 MB), so it opens in any browser, offline.

THE LAST CELL prints one line, REE3310-HW6 {json}, which the instructor's checker reads. The keys are
fixed: change them here and the checker stops finding them.

    python tools/builders/build_ree3310_hw6_notebook.py
    python tools/sync_setup_cells.py
    python tools/add_colab_badges.py
    python tools/execute_notebooks.py ree3310/hw6 --inplace
    python tools/check_notebooks.py ree3310
"""
import json
import os
import uuid

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "notebooks", "ree3310", "hw6_a_small_dashboard.ipynb")


def md(*lines):
    return {"cell_type": "markdown", "id": uuid.uuid4().hex[:8], "metadata": {},
            "source": "\n".join(lines)}


def code(text):
    return {"cell_type": "code", "id": uuid.uuid4().hex[:8], "execution_count": None,
            "metadata": {}, "outputs": [], "source": text.strip("\n")}


C = [
md("# A Small Dashboard",
   "",
   "*REE 3310, Homework 6.* A report answers your question. A dashboard lets the reader ask their own. Here "
   "you make one as a single file that opens in any browser, with no Python and no account.",
   "",
   "A page is worked first, on the gas pipeline table. Then build yours, from your team's own data."),
code("""
import json
import os
import pandas as pd
import plotly.graph_objects as go
from esm.tolerance import AGREEMENT_RTOL, relative
"""),
md("## Start from a small table",
   "",
   "A dashboard draws a summary, not the raw file. One row a year, one column a region. What did the reader "
   "lose when all those reports became 60 numbers?"),
code("""
d = pd.read_csv('../../data/ree3310/gas_pipelines.csv')
states = pd.read_csv('../../data/ree3310/states.csv')
joined = d.merge(states, on='state', how='inner', validate='many_to_one')
sums = joined.groupby(['year', 'region'])[['leaks_repaired', 'miles_total']].sum()
rate = (100 * sums['leaks_repaired'] / sums['miles_total']).unstack()
print(len(d), 'reports to', rate.size, 'numbers')
rate.tail(3).round(1)
"""),
md("## One chart",
   "",
   "`add_scatter` adds one line. Hover over a point to read it. What does hovering let you leave off the "
   "chart?"),
code("""
# alt: line chart of leaks repaired per 100 miles of pipe each year for one region.
regions = list(rate.columns)
page = go.Figure()
for r in regions:
    page.add_scatter(x=rate.index, y=rate[r], name=r, mode='lines+markers', line_color='#0064B1',
                     visible=(r == regions[0]), hovertemplate='%{x}: %{y:.0f} leaks<extra></extra>')
page.update_layout(title=f'Leaks repaired for every 100 miles of gas pipe: {regions[0]}',
                   template='simple_white', showlegend=False)
page.update_yaxes(title='leaks per 100 miles', range=[0, rate.max().max() * 1.1])
print(len(page.data), 'lines, one showing')
"""),
md("## One control",
   "",
   "Each choice in the menu says which lines to show and what the title becomes. The vertical axis stays the "
   "same for every region. What would go wrong if it did not?"),
code("""
# alt: line chart of leaks repaired per 100 miles of pipe by year for one region, with a menu to
# choose the region. It opens on the first region in the list.
menu = []
for r in regions:
    show = [other == r for other in regions]
    title = f'Leaks repaired for every 100 miles of gas pipe: {r}'
    menu.append(dict(label=r, method='update', args=[{'visible': show}, {'title.text': title}]))
page.update_layout(updatemenus=[dict(buttons=menu, x=1, xanchor='right', y=1.18)])
print([m['label'] for m in menu])
"""),
md("## One file",
   "",
   "A question at the top, the source at the bottom, and the chart between them. In Colab, open the folder "
   "icon on the left, find `example.html` in `energy-system-modeling/notebooks/ree3310`, download it and "
   "double-click it."),
code("""
question = 'Where do gas pipes leak most?'
note = 'Choose a region.'
source = 'PHMSA gas distribution annual reports, 2010 to 2024.'
chart = page.to_html(full_html=False, include_plotlyjs=True, div_id='chart')
html = ('<html lang="en"><head><meta charset="utf-8">'
        f'<title>{question}</title></head>'
        '<body style="font-family:Arial;max-width:900px;margin:auto">'
        f'<h1>{question}</h1><p>{note}</p>{chart}<p>Source: {source}</p></body></html>')
with open('example.html', 'w', encoding='utf-8') as f:
    f.write(html)
print(f'example.html, {len(html) / 1e6:.1f} MB')
"""),
md("## Plan yours on paper",
   "",
   "Who opens it, and what do they want to find out in ten seconds? What should they be able to change? If a "
   "control does not help answer the question, leave it off."),
code("""
reader = ''                 # who opens it
our_question = ''           # the question at the top of the page
ten_seconds = ''            # what they can find out in ten seconds
"""),
md("## Build it",
   "",
   "Load your team's data, summarize it to a small table, and make one or two charts with one control. Save "
   "it as `our_dashboard.html`. Copy from the worked cells, then change what your reader needs changed."),
code("""
our_file = 'our_dashboard.html'
# your dashboard here; save it as our_file

control = ''                # what the reader can change, and why that
opens_on = ''               # what shows first, and why that
"""),
md("## Check the file",
   "",
   "This reads the page you saved. Then open it yourself, on a phone if you can. What broke?"),
code("""
found = {}
if os.path.exists(our_file):
    with open(our_file, encoding='utf-8') as f:
        text = f.read()
    drawn = text[text.rfind('Plotly.newPlot('):]
    found = {'size_mb': round(len(text) / 1e6, 1),
             'charts': text.count('class="plotly-graph-div"'),
             'has_control': '"updatemenus":[{' in text or '"sliders":[{' in text,
             'has_source': 'source' in drawn.lower()}
print(found or 'not saved yet')
"""),
md("## Ten seconds",
   "",
   "Give the file to someone outside your team. Say nothing. What did they find out, and what did they try to "
   "click that did nothing?"),
code("""
tester_said = ''            # their words
"""),
md("## Now the streamlined version",
   "",
   "The page as a function, so your second dashboard takes one line. Checked against the steps above."),
code("""
def page_html(figure, question, note, source):
    chart = figure.to_html(full_html=False, include_plotlyjs=True, div_id='chart')
    return ('<html lang="en"><head><meta charset="utf-8">'
            f'<title>{question}</title></head>'
            '<body style="font-family:Arial;max-width:900px;margin:auto">'
            f'<h1>{question}</h1><p>{note}</p>{chart}<p>Source: {source}</p></body></html>')

gap = relative(len(page_html(page, question, note, source)), len(html))
assert gap < AGREEMENT_RTOL, 'the function and the steps disagree'
print('same page both ways')
"""),
md("## Before you submit",
   "",
   "Choose Run All from the top, check that nothing is listed as blank, and submit this notebook and your "
   "HTML file."),
code("""
answers = {'reader': reader, 'question': our_question, 'ten_seconds': ten_seconds, 'control': control,
           'opens_on': opens_on, 'tester_said': tester_said, 'found': found}
print('Still blank:', [k for k in answers if answers[k] in (None, '', {})] or 'nothing')
print('REE3310-HW6', json.dumps(answers, default=float))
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
