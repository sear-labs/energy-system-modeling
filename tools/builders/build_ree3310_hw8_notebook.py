# -*- coding: utf-8 -*-
"""build_ree3310_hw8_notebook.py -> notebooks/ree3310/hw8_sorting_high_users.ipynb

REE 3310 Homework 8: a classifier, its mistakes and what they cost. One fact is worked on one split;
the team uses all three on its own split, so its numbers are its own. Needs scikit-learn (Colab has it).
The last cell prints one line, REE3310-HW8 {json}, for the checker. The keys are fixed.

The data are invented (see the sidecars in data/ree3310). The prose asks and does not tell.
"""
import json
import os
import uuid

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "notebooks", "ree3310", "hw8_sorting_high_users.ipynb")


def md(*lines):
    return {"cell_type": "markdown", "id": uuid.uuid4().hex[:8], "metadata": {},
            "source": "\n".join(lines)}


def code(*lines):
    return {"cell_type": "code", "id": uuid.uuid4().hex[:8], "execution_count": None,
            "metadata": {}, "outputs": [], "source": "\n".join(lines)}


C = [
md("# Sorting High Users from Low",
   "",
   "*REE 3310, Homework 8.* A utility can send a free energy advisor to some homes, but not all. It "
   "knows three things about each: the home's age, how many people live there, and whether it has solar "
   "panels. Can you tell which homes use a lot?",
   "",
   "The 200 homes are invented."),
code("import json",
     "import pandas as pd",
     "from sklearn.linear_model import LogisticRegression",
     "from sklearn.model_selection import train_test_split",
     "from sklearn.tree import DecisionTreeClassifier, export_text",
     "from esm.tolerance import AGREEMENT_RTOL, relative"),
md("## The table",
   "",
   "`high_use` is 1 for a high user. Before you go on, write down which of the three facts "
   "you expect to matter most."),
code("homes = pd.read_csv('../../data/ree3310/homes_200.csv')",
     "print('high users:', homes['high_use'].sum(), 'of', len(homes))",
     "homes.groupby('solar')['high_use'].agg(['count', 'mean']).round(2)"),
md("## Hold some homes back",
   "",
   "A model should be judged on homes it has not seen, so 50 are set aside. The split is random, and "
   "`random_state` makes it repeatable."),
code("facts = ['age_years', 'people', 'solar']",
     "train, test = train_test_split(homes, test_size=50, random_state=0)",
     "print(len(train), 'to learn from,', len(test), 'to check')"),
md("## One fact",
   "",
   "Worked with the home's age alone. The model gives each home a probability; above one half, call "
   "it high. The table counts what it said against what was true."),
code("one = LogisticRegression().fit(train[['age_years']], train['high_use'])",
     "said = (one.predict_proba(test[['age_years']])[:, 1] > 0.5).astype(int)",
     "print(f'right: {(said == test[\"high_use\"]).mean():.0%}')",
     "pd.crosstab(test['high_use'], said, rownames=['true'], colnames=['said'])"),
md("What would you score by calling every home a high user? Is this model better than that?"),
code("print(f'call them all high: {test[\"high_use\"].mean():.0%}')"),
md("## Your team's split",
   "",
   "Use your own number, from 1 to 99, so your held-back homes are yours. Then fit all three facts. "
   "Leave the cutoff at one half for now."),
code("SPLIT = 1                   # change this",
     "my_train, my_test = train_test_split(homes, test_size=50, random_state=SPLIT)",
     "",
     "always_high = None          # percent right if you call every held-back home high",
     "percent_right = None        # percent right with all three facts",
     "false_high = None           # called high, but it is not",
     "false_low = None            # called low, but it is high"),
md("## Look at the ones it got wrong",
   "",
   "Print them. Pick one and look at its three facts. Why might the model have been fooled, and what "
   "fourth fact would you ask for?"),
code("wrong_home = None           # its number in the `home` column",
     "wrong_why = ''              # why it fooled the model, and the fact you would ask for"),
md("## Which mistake costs more?",
   "",
   "Suppose a visit to a home that is not a high user wastes $150, and missing a high user gives up "
   "$400 of savings. Add up the cost of your mistakes at a cutoff of 0.5. Then try every cutoff from "
   "0.1 to 0.9 in steps of 0.1. If two tie, take the lower."),
code("cost_at_half = None         # dollars, cutoff 0.5",
     "best_cutoff = None          # the cutoff with the lowest cost",
     "cost_at_best = None         # dollars, at that cutoff",
     "who_pays = ''               # who pays for each kind of mistake? do you agree with $150 and $400?"),
md("## A tree instead",
   "",
   "A decision tree asks one yes-or-no question at a time. This one is worked on the first split. "
   "Could you explain it to a homeowner?"),
code("tree = DecisionTreeClassifier(max_depth=2, random_state=0).fit(train[facts], train['high_use'])",
     "print(export_text(tree, feature_names=facts, show_weights=True))"),
md("**Your split.** Grow the same size of tree. Is it better than your first model, and is the "
   "difference more than a home or two?"),
code("tree_right = None           # percent right on your held-back homes, depth 2",
     "use_it = ''                 # would you send the advisor by either model? which, and why?"),
md("## Now the streamlined version",
   "",
   "The cost as a function you can point at any model, checked on the worked one."),
code("def cost(model, table, columns, cutoff, waste=150, missed=400):",
     "    said = model.predict_proba(table[columns])[:, 1] > cutoff",
     "    high = table['high_use'] == 1",
     "    return waste * (said & ~high).sum() + missed * (~said & high).sum()",
     "",
     "by_hand = 150 * ((said == 1) & (test['high_use'] == 0)).sum()",
     "by_hand += 400 * ((said == 0) & (test['high_use'] == 1)).sum()",
     "gap = relative(cost(one, test, ['age_years'], 0.5), by_hand)",
     "assert gap < AGREEMENT_RTOL, 'the function and the steps disagree'"),
md("## Before you submit",
   "",
   "Percents are numbers from 0 to 100. Choose Run All from the top, check that nothing is listed as "
   "blank, and submit this notebook."),
code("answers = {'split': SPLIT, 'always_high': always_high, 'percent_right': percent_right,",
     "           'false_high': false_high, 'false_low': false_low, 'wrong_home': wrong_home,",
     "           'wrong_why': wrong_why, 'cost_at_half': cost_at_half, 'best_cutoff': best_cutoff,",
     "           'cost_at_best': cost_at_best, 'who_pays': who_pays, 'tree_right': tree_right,",
     "           'use_it': use_it}",
     "print('Still blank:', [k for k in answers if answers[k] in (None, '')] or 'nothing')",
     "print('REE3310-HW8', json.dumps(answers, default=float))"),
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
