# -*- coding: utf-8 -*-
"""build_ree3310_hw2_notebook.py -> notebooks/ree3310/hw2_joining_and_summarizing.ipynb

REE 3310 Homework 2, "Joining and Summarizing": two joins and two summaries on the 2024 gas
pipeline reports from Homework 1.

THE DESIGN. The country is worked with a many-to-one join (reports to states) and a summary by
region. The team does the other kind, one-to-many (reports to decades of pipe), for its own state,
so the worked cells show the shape and not the trap: a column that was right before the join adds
up to too much after it. The notebook asks what happened; it does not say. Nor does it say which
report the inner join lost, or that groupby drops it again.

Blanks for the team are None or an empty string, so Run All works on the notebook as shipped. The
predicted row count is recorded and never scored.

THE LAST CELL prints one line, REE3310-HW2 {json}, which the instructor's checker reads from the
submitted file. The keys are fixed: change them here and the checker stops finding them.

    python tools/builders/build_ree3310_hw2_notebook.py
    python tools/sync_setup_cells.py
    python tools/add_colab_badges.py
    python tools/execute_notebooks.py ree3310 --inplace
    python tools/check_notebooks.py ree3310
"""
import json
import os
import uuid

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "notebooks", "ree3310", "hw2_joining_and_summarizing.ipynb")


def md(*lines):
    return {"cell_type": "markdown", "id": uuid.uuid4().hex[:8], "metadata": {},
            "source": "\n".join(lines)}


def code(*lines):
    return {"cell_type": "code", "id": uuid.uuid4().hex[:8], "execution_count": None,
            "metadata": {}, "outputs": [], "source": "\n".join(lines)}


C = [
md("# Joining and Summarizing",
   "",
   "*REE 3310, Homework 2.* The gas pipeline reports from Homework 1 say how much pipe a company "
   "has. They do not say how old it is, who owns the company, or what part of the country it is "
   "in. Other tables do.",
   "",
   "Joins are worked for the whole country. You then answer a question about your state."),
code("import json",
     "import pandas as pd",
     "from esm.tolerance import AGREEMENT_RTOL, relative"),
md("## The tables",
   "",
   "`reports` is the 2024 part of the Homework 1 table. `states` gives each state's region. `age` "
   "gives the miles of pipe laid in each decade. `owners` says who owns each company. For each "
   "one, what is a row?"),
code("d = pd.read_csv('../../data/ree3310/gas_pipelines.csv')",
     "reports = d[d['year'] == 2024]",
     "states = pd.read_csv('../../data/ree3310/states.csv')",
     "age = pd.read_csv('../../data/ree3310/pipe_age_2024.csv')",
     "owners = pd.read_csv('../../data/ree3310/owners_2024.csv')",
     "print(len(reports), 'reports,', len(states), 'states,', len(age), 'ages,', len(owners), 'owners')",
     "print(list(age.columns), list(owners.columns))",
     "states.head()"),
md("## Many reports, one state",
   "",
   "Every report has a state, and each state is in `states` once. How many rows should come out? "
   "Decide before you run it. `validate` stops the join if a state is listed twice."),
code("joined = reports.merge(states, on='state', how='inner', validate='many_to_one')",
     "print('before:', len(reports), ' after:', len(joined))"),
md("Was that your number? A left join keeps every report, and `indicator` marks the ones that "
   "found no match."),
code("kept = reports.merge(states, on='state', how='left', validate='many_to_one', indicator=True)",
     "kept.loc[kept['_merge'] == 'left_only', ['state', 'operator', 'miles_total', 'region']]"),
md("## Summarize by region",
   "",
   "Split the reports by region, add up each group, and combine. Do the four regions add up to "
   "the country?"),
code("by_region = kept.groupby('region')[['miles_total', 'leaks_repaired']].sum()",
     "by_region['leaks_per_100'] = 100 * by_region['leaks_repaired'] / by_region['miles_total']",
     "print('all reports:', round(kept['miles_total'].sum()))",
     "print('four regions:', round(by_region['miles_total'].sum()))",
     "by_region.round(1)"),
md("## Your state: one report, many decades",
   "",
   "Use the state you chose in Homework 1. Look at a few rows of `age`, then write down how many "
   "rows you expect from joining your reports to it. Your guess is not graded; leave it as it was.",
   "",
   "Then join them on `report_number` with a left join. What should `validate` say this time?"),
code("STATE = 'TX'                # change this",
     "mine = reports[reports['state'] == STATE]",
     "expected_rows = None        # your guess, before the join",
     "both = None                 # mine joined to age",
     "",
     "reports_2024 = None         # reports in your state",
     "joined_rows = None          # rows after the join"),
md("## Did the join change anything?",
   "",
   "Add up `miles_total` in `mine`, then in `both`. Add up `miles` in `both` too. Which of the "
   "three would you put in a report?"),
code("miles_before = None         # miles_total, added up in mine",
     "miles_after = None          # miles_total, added up in both",
     "miles_by_age = None         # miles, added up in both",
     "why_changed = ''            # a sentence or two: what happened, and which would you use?"),
md("## How old is the pipe?",
   "",
   "Worked for the whole country. `sort=False` keeps the decades in the order of the table."),
code("us_age = age.groupby('decade', sort=False)['miles'].sum()",
     "us_age.round()"),
md("**Your state.** How much of your pipe was in the ground before 1970? Some of it has no date. "
   "What would you do with those miles, and would it change your percentage much?"),
code("miles_pre_1970 = None       # miles laid before 1970",
     "miles_unknown = None        # miles with no known date",
     "pct_pre_1970 = None         # percent of your state's pipe laid before 1970",
     "unknown_why = ''            # what you did with the undated miles, and why"),
md("## A group you choose",
   "",
   "Now ask your own question. Group by company, by decade, or join `owners` and group by who owns "
   "the pipe. Leave the table you make in the cell, and write what it says in one sentence a "
   "utility manager would understand, with a number in it."),
code("# your summary here",
     "",
     "group_used = ''             # the column you grouped by",
     "finding = ''                # one sentence, with a number"),
md("## Now the streamlined version",
   "",
   "The same join as a function that reports on itself, checked against the step-by-step answer. "
   "Try it on yours."),
code("def join_and_say(left, right, on, how='left'):",
     "    out = left.merge(right, on=on, how=how, indicator=True)",
     "    lost = (out['_merge'] == 'left_only').sum()",
     "    print(f'{len(left)} rows in, {len(out)} rows out, {lost} with no match')",
     "    return out.drop(columns='_merge')",
     "",
     "again = join_and_say(reports, states, 'state')",
     "gap = relative(again['miles_total'].sum(), kept['miles_total'].sum())",
     "assert gap < AGREEMENT_RTOL, 'the function and the steps disagree'"),
md("## Before you submit",
   "",
   "Choose Run All from the top, check that nothing is listed as blank, and submit this notebook."),
code("answers = {'state': STATE, 'expected_rows': expected_rows, 'reports_2024': reports_2024,",
     "           'joined_rows': joined_rows, 'miles_before': miles_before,",
     "           'miles_after': miles_after, 'miles_by_age': miles_by_age,",
     "           'why_changed': why_changed, 'miles_pre_1970': miles_pre_1970,",
     "           'miles_unknown': miles_unknown, 'pct_pre_1970': pct_pre_1970,",
     "           'unknown_why': unknown_why, 'group_used': group_used, 'finding': finding}",
     "print('Still blank:', [k for k in answers if answers[k] in (None, '')] or 'nothing')",
     "print('REE3310-HW2', json.dumps(answers, default=float))"),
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
