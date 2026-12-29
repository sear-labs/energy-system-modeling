# -*- coding: utf-8 -*-
"""build_ree3310_hw10_notebook.py -> notebooks/ree3310/hw10_reading_a_bill.ipynb

REE 3310 Homework 10, "Reading a Bill": same energy, different bills.

THE DESIGN. Six invented customers each use exactly 36,000 kWh in a month. The tariff is invented too,
and says so: a fixed charge, an energy charge, and a demand charge on the customer's OWN highest hour.
The cold store is worked. The team bills two others, then trims the dearer one's peak without changing
its energy. The notebook does not name the reason; it asks for it.

Blanks are None or an empty string, so Run All works as shipped. The last cell prints one line,
REE3310-HW10 {json}, which the instructor's checker reads. The keys are fixed.

    python tools/builders/build_ree3310_hw10_notebook.py     then sync, badge, execute, check
"""
import json
import os
import uuid

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "notebooks", "ree3310", "hw10_reading_a_bill.ipynb")


def md(*lines):
    return {"cell_type": "markdown", "id": uuid.uuid4().hex[:8], "metadata": {}, "source": "\n".join(lines)}


def code(*lines):
    return {"cell_type": "code", "id": uuid.uuid4().hex[:8], "execution_count": None, "metadata": {},
            "outputs": [], "source": "\n".join(lines)}


C = [
md("# Reading a Bill",
   "",
   "*REE 3310, Homework 10.* Six customers of the same utility, on the same prices, each used 36,000 "
   "kilowatt-hours last month. Their bills are not the same. Why?",
   "",
   "The customers and the prices are invented. One customer is worked, and you do two."),
code("import json",
     "import matplotlib.pyplot as plt",
     "import pandas as pd",
     "from esm.tolerance import AGREEMENT_RTOL, relative"),
md("## The table",
   "",
   "One row is one customer in one hour, for 30 days. Day 1 is a Monday. Does every customer really "
   "use the same amount?"),
code("d = pd.read_csv('../../data/ree3310/six_customers.csv')",
     "print(d.groupby('customer')['kwh'].sum().round(1))",
     "d.head()"),
md("## The prices",
   "",
   "Three charges. The last one is for the single highest hour of the month. Average power over one "
   "hour, in kilowatts, is the same number as that hour's kilowatt-hours."),
code("FIXED = 40.00               # dollars a month",
     "ENERGY = 0.08               # dollars per kWh",
     "DEMAND = 15.00              # dollars per kW of the highest hour"),
md("## One bill, worked",
   "",
   "The cold store keeps food frozen all day and all night."),
code("cold = d[d['customer'] == 'cold store']",
     "cold_kwh = cold['kwh'].sum()",
     "cold_peak = cold['kwh'].max()",
     "cold_bill = FIXED + ENERGY * cold_kwh + DEMAND * cold_peak",
     "print(f'fixed {FIXED:.0f}, energy {ENERGY * cold_kwh:.0f}, demand {DEMAND * cold_peak:.0f}')",
     "print(f'bill {cold_bill:.0f} dollars, {100 * cold_bill / cold_kwh:.1f} cents per kWh')"),
md("**Your two customers.** Choose from bakery, laundry, office, machine shop and event hall. Guess "
   "which one pays more before you calculate."),
code("CUSTOMER_A = 'bakery'       # change this",
     "CUSTOMER_B = 'laundry'      # and this",
     "a = d[d['customer'] == CUSTOMER_A]",
     "b = d[d['customer'] == CUSTOMER_B]",
     "",
     "kwh_a = None                # energy for the month",
     "kwh_b = None",
     "peak_a = None               # highest hour, in kW",
     "peak_b = None",
     "bill_a = None               # dollars",
     "bill_b = None"),
md("## Look at the hours",
   "",
   "The cold store's first two weeks. Add your two customers to the chart. When does each one's "
   "highest hour come, and how often does it get near it?"),
code("# alt: line chart of the cold store's hourly use over two weeks, nearly flat at about 50 kilowatts.",
     "plt.figure(figsize=(9, 3.5))",
     "plt.plot(cold['kwh'].values[:336], label='cold store')",
     "# plt.plot(a['kwh'].values[:336], label=CUSTOMER_A)",
     "plt.ylim(0)",
     "plt.xlabel('hour')",
     "plt.ylabel('kW')",
     "plt.title('The first two weeks')",
     "plt.legend()",
     "plt.show()"),
md("## What could they do about it?",
   "",
   "Take the customer who pays more. Suppose no hour may go above 80 percent of its highest one, and "
   "whatever is cut moves to quieter hours, so the energy stays the same. How many hours have to "
   "change, and what does the month's bill drop by?"),
code("hours_to_change = None      # hours above 80 percent of the highest one",
     "saving = None               # dollars off this month's bill"),
md("Now say it in words, for the owner. What is that business doing in those hours, and could it?"),
code("why_different = ''          # why the two bills differ",
     "what_to_do = ''             # one thing the owner could do, and what would stop them",
     "is_it_fair = ''             # what does the utility spend money on that this charge pays for?"),
md("## Now the streamlined version",
   "",
   "The bill as a function, checked against the steps. Run it on all six."),
code("def bill(kwh):",
     "    return FIXED + ENERGY * kwh.sum() + DEMAND * kwh.max()",
     "",
     "gap = relative(bill(cold['kwh']), cold_bill)",
     "assert gap < AGREEMENT_RTOL, 'the function and the steps disagree'",
     "print(f\"{bill(cold['kwh']):.0f} dollars\")"),
md("## Before you submit",
   "",
   "Choose Run All from the top, check that nothing is listed as blank, and submit this notebook."),
code("answers = {'customer_a': CUSTOMER_A, 'customer_b': CUSTOMER_B, 'kwh_a': kwh_a, 'kwh_b': kwh_b,",
     "           'peak_a': peak_a, 'peak_b': peak_b, 'bill_a': bill_a, 'bill_b': bill_b,",
     "           'hours_to_change': hours_to_change, 'saving': saving, 'why_different': why_different,",
     "           'what_to_do': what_to_do, 'is_it_fair': is_it_fair}",
     "print('Still blank:', [k for k in answers if answers[k] in (None, '')] or 'nothing')",
     "print('REE3310-HW10', json.dumps(answers, default=float))"),
]


def verify():
    prose = " ".join(c["source"] for c in C if c["cell_type"] == "markdown")
    src = "\n".join(c["source"] for c in C if c["cell_type"] == "code")
    assert len(C) + 1 <= 25 and len(prose.split()) < 700, (len(C), len(prose.split()))
    for i, c in enumerate(C):
        if c["cell_type"] == "code":
            assert C[i - 1]["cell_type"] == "markdown", i
            compile(c["source"], f"cell {i}", "exec")
    assert "solution" not in prose + src and "answer key" not in prose + src
    print(len(C), "cells,", len(prose.split()), "words of prose")


if __name__ == "__main__":
    verify()
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        json.dump({"cells": C, "metadata": {"kernelspec": {"display_name": "Python 3",
                   "language": "python", "name": "python3"}, "language_info": {"name": "python"}},
                   "nbformat": 4, "nbformat_minor": 5}, f, indent=1, ensure_ascii=False)
        f.write("\n")
    print(OUT)
