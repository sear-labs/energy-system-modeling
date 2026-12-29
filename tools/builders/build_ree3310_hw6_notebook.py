# -*- coding: utf-8 -*-
"""build_ree3310_hw6_notebook.py -> notebooks/ree3310/hw6_a_small_dashboard.ipynb

REE 3310 Homework 6, "A Small Dashboard": one HTML file, one or two charts, one control.

THE DESIGN. The worked page has to pass the ten-second test it sets: the answer is a sentence above the
chart, every region is drawn in gray and the chosen one in color. The four menu choices are written out,
and the loop that makes them comes last. It is saved with `write_html`, as on the slides, and the words
are then put around the chart. It is built on the gas pipeline table, with regions, so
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
   "Four lines, one color. `add_scatter` adds a line, and hovering over a point reads it. What does the gray "
   "do for the reader that four colors would not?"),
code("""
# alt: line chart of gas leaks repaired per 100 miles of pipe each year in four regions. Three lines
# are gray and the South is blue.
BLUE, GRAY = '#0064B1', '#B9C1C8'
page = go.Figure()
page.add_scatter(x=rate.index, y=rate['Midwest'], name='Midwest', line_color=GRAY)
page.add_scatter(x=rate.index, y=rate['Northeast'], name='Northeast', line_color=GRAY)
page.add_scatter(x=rate.index, y=rate['South'], name='South', line_color=BLUE)
page.add_scatter(x=rate.index, y=rate['West'], name='West', line_color=GRAY)
page.update_traces(mode='lines', line_width=3, hovertemplate='%{x}: %{y:.0f} leaks')
page.update_layout(title='South: leaks repaired per 100 miles', title_font_size=16, height=420,
                   template='simple_white', showlegend=False, margin=dict(l=40, r=15, t=110, b=40))
page.update_yaxes(rangemode='tozero')
page.show()
"""),
md("## One control",
   "",
   "Each choice in the menu gives four colors, one for each line, and a new title. Read two of them side by "
   "side. What would a fifth region need?"),
code("""
# alt: the same line chart with a menu above it to choose which region is blue. It opens on the South.
words = ': leaks repaired per 100 miles'
menu = [
    dict(label='Midwest', method='update',
         args=[{'line.color': [BLUE, GRAY, GRAY, GRAY]}, {'title.text': 'Midwest' + words}]),
    dict(label='Northeast', method='update',
         args=[{'line.color': [GRAY, BLUE, GRAY, GRAY]}, {'title.text': 'Northeast' + words}]),
    dict(label='South', method='update',
         args=[{'line.color': [GRAY, GRAY, BLUE, GRAY]}, {'title.text': 'South' + words}]),
    dict(label='West', method='update',
         args=[{'line.color': [GRAY, GRAY, GRAY, BLUE]}, {'title.text': 'West' + words}]),
]
page.update_layout(updatemenus=[dict(buttons=menu, active=2, x=0, xanchor='left', y=1.02, yanchor='bottom')])
page.show()
"""),
md("## One file",
   "",
   "`write_html` saves the chart and everything it needs. In Colab, open the folder icon on the left, find "
   "`example.html` in `energy-system-modeling/notebooks/ree3310`, download it and double-click it. What does "
   "a stranger still not know?"),
code("""
page.write_html('example.html', div_id='chart')
with open('example.html', encoding='utf-8') as f:
    saved = f.read()
print(f'example.html, {len(saved) / 1e6:.1f} MB')
"""),
md("## The words around it",
   "",
   "A question, one sentence with a number in it, and the source. The first line below makes the page fit a "
   "phone. Open the file again and give it ten seconds. What do you know now?"),
code("""
top = rate.loc[2024].idxmax()
question = 'Where are gas leaks repaired most often?'
answer = f'In 2024 it was the {top}: {rate.loc[2024, top]:.0f} repairs for every 100 miles of pipe.'
source = 'PHMSA gas distribution annual reports, 2010 to 2024.'

html = saved.replace('<head>', '<head><meta name="viewport" content="width=device-width">', 1)
html = html.replace('<html>', '<html lang="en">', 1)
html = html.replace('<body>', '<body style="font-family:Arial;font-size:18px;max-width:900px;margin:auto;padding:0 12px">'
                    f'<h1>{question}</h1><p>{answer} Choose a region to see its history.</p>', 1)
html = html.replace('</body>', f'<p>Source: {source}</p></body>', 1)
with open('example.html', 'w', encoding='utf-8') as f:
    f.write(html)
print(answer)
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
   "The menu and the words as two functions, so your second page takes a few lines. Both are checked against "
   "the steps above."),
code("""
def choice(name, names, words):
    colors = [BLUE if other == name else GRAY for other in names]
    return dict(label=name, method='update', args=[{'line.color': colors}, {'title.text': name + words}])

def with_words(text, question, answer, source):
    for old, new in [('<head>', '<head><meta name="viewport" content="width=device-width">'),
                     ('<html>', '<html lang="en">'),
                     ('<body>', '<body style="font-family:Arial;font-size:18px;max-width:900px;margin:auto;padding:0 12px">'
                                f'<h1>{question}</h1><p>{answer}</p>'),
                     ('</body>', f'<p>Source: {source}</p></body>')]:
        text = text.replace(old, new, 1)
    return text

assert [choice(r, rate.columns, words) for r in rate.columns] == menu, 'the menus disagree'
again = with_words(saved, question, answer + ' Choose a region to see its history.', source)
gap = relative(len(again), len(html))
assert gap < AGREEMENT_RTOL, 'the functions and the steps disagree'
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
