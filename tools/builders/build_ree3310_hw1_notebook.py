# -*- coding: utf-8 -*-
"""build_ree3310_hw1_notebook.py -> notebooks/ree3310/hw1_reading_a_dataset.ipynb

REE 3310 Homework 1, "Reading a Dataset": a first look at fifteen years of federal gas pipeline
reports, once in Excel and once in Python.

THE DESIGN. Every step is worked on the whole country; the team then repeats it for one state, so
the example shows the shape and no team can copy its answer from it. Blanks for the team are None
or an empty string, so Run All works on the notebook as shipped. The oddities in the table are not
pointed out: finding them is the homework (data/ree3310 is uncleaned on purpose).

AT LEAST 100 REPORTS. In states with one or two operators (HI, DC, PR, RI) nothing is blank and an
average of rates equals the rate of the totals, so half the homework disappears.

THE LAST CELL prints one line, REE3310-HW1 {json}, which the instructor's checker reads from the
submitted file. The keys are fixed: change them here and the checker stops finding them.

    python tools/builders/build_ree3310_hw1_notebook.py
    python tools/sync_setup_cells.py
    python tools/add_colab_badges.py
    python tools/execute_notebooks.py ree3310 --inplace
    python tools/check_notebooks.py ree3310
"""
import json
import os
import uuid

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "notebooks", "ree3310", "hw1_reading_a_dataset.ipynb")


def md(*lines):
    return {"cell_type": "markdown", "id": uuid.uuid4().hex[:8], "metadata": {},
            "source": "\n".join(lines)}


def code(*lines):
    return {"cell_type": "code", "id": uuid.uuid4().hex[:8], "execution_count": None,
            "metadata": {}, "outputs": [], "source": "\n".join(lines)}


C = [
md("# Reading a Dataset",
   "",
   "*REE 3310, Homework 1.* Every company that delivers natural gas to homes and businesses files "
   "a report each year with the federal pipeline safety agency, PHMSA: how many miles of pipe, "
   "made of what, and how many leaks were repaired. Here are fifteen years of those reports, as "
   "they were filed. Nobody has checked them.",
   "",
   "Each step is worked for the whole country. You repeat it for one state."),
code("import json",
     "import pandas as pd",
     "from esm.tolerance import AGREEMENT_RTOL, relative"),
md("## The table",
   "",
   "One row is one report: one company, one state, one year. `miles` are miles of pipe under the "
   "street, `services` are the lines running to each building, and `unaccounted_gas_pct` is the "
   "share of gas that went in and was never measured coming out. The counts are for the whole "
   "country, with companies counted by name and then by ID number."),
code("d = pd.read_csv('../../data/ree3310/gas_pipelines.csv')",
     "print('reports:', len(d))",
     "print('company names:', d['operator'].nunique())",
     "print('company IDs:', d['operator_id'].nunique())",
     "d.head()"),
md("## First pass, in Excel",
   "",
   "Pick a state with at least 100 reports and change `STATE`. The cell saves that state's "
   "reports as `my_state.csv`, next to this notebook. In Colab, open the folder icon on the left, "
   "find the file in `energy-system-modeling/notebooks/ree3310`, and download it.",
   "",
   "Scroll through it in Excel before you calculate anything. Then use Excel to count the reports "
   "and add up the miles of pipe in 2024. Type both here, and keep the workbook to submit."),
code("STATE = 'TX'                # change this",
     "mine = d[d['state'] == STATE]",
     "mine.to_csv('my_state.csv', index=False)",
     "",
     "excel_rows = None           # number of reports, from Excel",
     "excel_miles_2024 = None     # total miles of pipe in 2024, from Excel"),
md("## How much is here?",
   "",
   "**Your state.** Which of those two counts of companies would you trust, and why do they "
   "differ? Use that one. `mine` holds your state's reports. Does `rows` match Excel?"),
code("rows = None                 # reports in your state",
     "operators = None            # companies in your state"),
md("## What is missing?",
   "",
   "Blank cells in each column."),
code("d.isna().sum()"),
md("**Your state.** Cast iron is the oldest pipe still in the ground. How many of your reports "
   "leave it blank? Look at which companies and which years, and at what the same companies wrote "
   "in other years. Is a blank the same as zero miles?"),
code("cast_iron_blanks = None     # reports in your state with miles_cast_iron blank",
     "blank_or_zero = ''          # a sentence or two: is a blank a zero? how can you tell?"),
md("## What looks wrong?",
   "",
   "The smallest and largest value in each column. Could each of these be true?"),
code("d[['miles_total', 'miles_plastic', 'miles_cast_iron', 'services', 'leaks_repaired',",
     "   'unaccounted_gas_pct']].agg(['min', 'max'])"),
md("**Your state.** Count the reports with zero miles of pipe. Then find the one report you "
   "believe least, and say why. It does not have to be one of those."),
code("zero_mile_reports = None    # reports in your state with miles_total equal to 0",
     "odd_report = None           # its report_number",
     "odd_why = ''                # what makes you doubt it"),
md("## Is it getting better?",
   "",
   "More pipe means more leaks, so compare leaks per 100 miles. Before you run it, write down a "
   "guess: did the country's rate go up or down from 2010 to 2024?"),
code("first = d[d['year'] == 2010]",
     "last = d[d['year'] == 2024]",
     "us_first = 100 * first['leaks_repaired'].sum() / first['miles_total'].sum()",
     "us_last = 100 * last['leaks_repaired'].sum() / last['miles_total'].sum()",
     "print(f'leaks repaired per 100 miles: {us_first:.1f} in 2010, {us_last:.1f} in 2024')"),
md("**Your state.** Predict first, then calculate. If you had averaged every company's own rate "
   "instead, would you get the same number?"),
code("leaks_per_100_first = None  # your state, 2010",
     "leaks_per_100_last = None   # your state, 2024"),
md("## Now the streamlined version",
   "",
   "The same rate as a function, checked against the step-by-step answer. Try it on your state, "
   "and on a neighbor's."),
code("def leaks_per_100(table, year):",
     "    t = table[table['year'] == year]",
     "    return 100 * t['leaks_repaired'].sum() / t['miles_total'].sum()",
     "",
     "gap = relative(leaks_per_100(d, 2010), us_first)",
     "assert gap < AGREEMENT_RTOL, 'the function and the steps disagree'",
     "print(f'{leaks_per_100(d, 2010):.1f}')"),
md("## Before you submit",
   "",
   "Write the one question you would ask the person who sent this table. Then choose Run All from "
   "the top, check that nothing is listed as blank, and submit this notebook and your Excel "
   "workbook."),
code("ask_sender = ''             # your question",
     "",
     "answers = {'state': STATE, 'excel_rows': excel_rows, 'excel_miles_2024': excel_miles_2024,",
     "           'rows': rows, 'operators': operators, 'cast_iron_blanks': cast_iron_blanks,",
     "           'blank_or_zero': blank_or_zero, 'zero_mile_reports': zero_mile_reports,",
     "           'odd_report': odd_report, 'odd_why': odd_why,",
     "           'leaks_per_100_first': leaks_per_100_first,",
     "           'leaks_per_100_last': leaks_per_100_last, 'ask_sender': ask_sender}",
     "print('Still blank:', [k for k in answers if answers[k] in (None, '')] or 'nothing')",
     "print('REE3310-HW1', json.dumps(answers, default=float))"),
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
    for word in ("Jones", "solution", "answer key"):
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
