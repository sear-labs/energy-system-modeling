# -*- coding: utf-8 -*-
"""build_ree3310_hw9_notebook.py -> notebooks/ree3310/hw9_counting_emissions.ipynb

REE 3310 Homework 9, "Counting Emissions": the same 100,000 MWh a year in two states.

THE DESIGN. The country is worked; the team does two states of its own. The first answer uses the
state's average rate. The second uses only the plants that burn something, because those are the ones
that can turn up when somebody new arrives. It is a rough stand-in for the marginal rate, and says so: it
averages every plant that burns something, not the ones with room. The order of the two sites can change between the two
answers. The notebook asks which rate the question needs; it does not say.

Blanks are None or an empty string, so Run All works as shipped. The last cell prints one line,
REE3310-HW9 {json}, which the instructor's checker reads. The keys are fixed.

    python tools/builders/build_ree3310_hw9_notebook.py     then sync, badge, execute, check
"""
import json
import os
import uuid

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "notebooks", "ree3310", "hw9_counting_emissions.ipynb")


def md(*lines):
    return {"cell_type": "markdown", "id": uuid.uuid4().hex[:8], "metadata": {}, "source": "\n".join(lines)}


def code(*lines):
    return {"cell_type": "code", "id": uuid.uuid4().hex[:8], "execution_count": None, "metadata": {},
            "outputs": [], "source": "\n".join(lines)}


C = [
md("# Counting Emissions",
   "",
   "*REE 3310, Homework 9.* A company will build the same factory in one of two states. Either way "
   "it uses 100,000 megawatt-hours of electricity a year. Which site puts less carbon dioxide in "
   "the air?",
   "",
   "Each step is worked for the whole country. You repeat it for two states."),
code("import json",
     "import pandas as pd",
     "from esm.tolerance import AGREEMENT_RTOL, relative"),
md("## The table",
   "",
   "One row is one state and one fuel in 2024. `mwh` is electricity made there. `co2_tons` is metric "
   "tons of CO2, calculated from the fuel burned. Nobody stood at the chimney. What is left out?"),
code("d = pd.read_csv('../../data/ree3310/state_power_2024.csv')",
     "USE_MWH = 100_000",
     "print(d['state'].nunique(), 'states (with DC),', d['fuel'].nunique(), 'fuels')",
     "print(f'the factory: {USE_MWH:,} MWh a year')",
     "d.head(8)"),
md("## Where does the CO2 come from?",
   "",
   "Percent of the country's electricity and of its CO2, by fuel."),
code("us = d.groupby('fuel')[['mwh', 'co2_tons']].sum()",
     "(100 * us / us.sum()).round(1).sort_values('mwh', ascending=False)"),
md("## The average rate",
   "",
   "Kilograms of CO2 for each megawatt-hour made, then the tons for one factory. Check the units: "
   "where does the thousand come from?"),
code("us_rate = 1000 * us['co2_tons'].sum() / us['mwh'].sum()",
     "us_tons = us_rate * USE_MWH / 1000",
     "print(f'{us_rate:.0f} kg per MWh, {us_tons:,.0f} tons a year')"),
md("**Your two states.** Choose two that each make at least 20 million MWh and burn some coal or gas. "
   "Before you calculate, look at their fuels and guess which site is lower."),
code("STATE_A = 'TX'              # change this",
     "STATE_B = 'OH'              # and this",
     "a = d[d['state'] == STATE_A]",
     "b = d[d['state'] == STATE_B]",
     "",
     "rate_a = None               # kg of CO2 per MWh, state A",
     "rate_b = None               # the same for state B",
     "tons_a = None               # tons a year for the factory in state A",
     "tons_b = None               # the same for state B"),
md("## Who turns up?",
   "",
   "The average counts every plant. But the wind does not blow harder because a factory opened. Suppose "
   "only the plants that burn coal, gas or oil can make more. Counting all of them is a rough stand-in: "
   "nobody can say exactly which would run. Here is the country again."),
code("BURNS = ['coal', 'gas', 'oil']",
     "burning = us.loc[BURNS]",
     "us_burn_rate = 1000 * burning['co2_tons'].sum() / burning['mwh'].sum()",
     "print(f'{us_burn_rate:.0f} kg per MWh from the plants that burn something')"),
md("**Your two states.** Same calculation. Does the better site change? Does the gap?"),
code("burn_rate_a = None          # kg per MWh, only coal, gas and oil plants, state A",
     "burn_rate_b = None          # the same for state B",
     "burn_tons_a = None          # tons a year for the factory in state A",
     "burn_tons_b = None          # the same for state B"),
md("## What did you assume?",
   "",
   "Power crosses state lines, plants change every year, and a factory can run at noon or at midnight. "
   "Write what you assumed, how much the answer moved, and which rate you would show the company."),
code("assumed = ''                # the assumption that matters most, and why",
     "how_much = ''               # how far the answer moved, with numbers",
     "would_show = ''             # which rate you would show the company, and why"),
md("## Now the streamlined version",
   "",
   "Both rates as one function, checked against the steps. Try it on a third state."),
code("def kg_per_mwh(table, fuels=None):",
     "    t = table if fuels is None else table[table['fuel'].isin(fuels)]",
     "    return 1000 * t['co2_tons'].sum() / t['mwh'].sum()",
     "",
     "gap = relative(kg_per_mwh(d), us_rate) + relative(kg_per_mwh(d, BURNS), us_burn_rate)",
     "assert gap < AGREEMENT_RTOL, 'the function and the steps disagree'",
     "print(round(kg_per_mwh(d)), round(kg_per_mwh(d, BURNS)))"),
md("## Before you submit",
   "",
   "Choose Run All from the top, check that nothing is listed as blank, and submit this notebook."),
code("answers = {'state_a': STATE_A, 'state_b': STATE_B, 'rate_a': rate_a, 'rate_b': rate_b,",
     "           'tons_a': tons_a, 'tons_b': tons_b, 'burn_rate_a': burn_rate_a,",
     "           'burn_rate_b': burn_rate_b, 'burn_tons_a': burn_tons_a, 'burn_tons_b': burn_tons_b,",
     "           'assumed': assumed, 'how_much': how_much, 'would_show': would_show}",
     "print('Still blank:', [k for k in answers if answers[k] in (None, '')] or 'nothing')",
     "print('REE3310-HW9', json.dumps(answers, default=float))"),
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
