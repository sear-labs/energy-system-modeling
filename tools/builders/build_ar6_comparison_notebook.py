# -*- coding: utf-8 -*-
"""build_ar6_comparison_notebook.py -> notebooks/graduate/ipcc_ar6_comparison.ipynb

An optional graduate exercise: one Texas capacity-expansion result, written in
the IAMC format the IPCC's AR6 scenario database uses, and set beside the AR6
scenarios for the United States.

WHERE IT CAME FROM. The course chat built it on 11 Dec 2026 at Jones's request
("go ahead and build the exercise ... a optional exercise"); on 12 Dec he asked
for it here, graduate only. The idea came from the HPC coordinator chat: IAMC
v1.0 of the variable template, and pyam, which reads it. The course folder keeps
its own earlier copy (Tools/build_iamc_notebook.py); THIS builder is the one that
is published, per this repository's CLAUDE.md ("the course folder keeps its own
copy of everything that crossed").

THE DESIGN
  Part 1  a one-node Texas model for 2050 with no carbon price, built step by
          step: TX-123BT 2021 profiles (data/vendor, CC BY 4.0) and
          technology-data v0.15.0 costs for 2050 (GPL-3.0, read, not vendored).
  Part 2  the result as a pyam IamDataFrame, in IAMC variable names and EJ/yr.
  Part 3  AR6 United States scenarios for 2050, read anonymously with
          pyam.read_iiasa("ar6-public"), grouped by climate category C1-C8.
          The comparison is a share, so a Texas model can sit beside a national
          one without a scale argument.
  Part 4  "Now the streamlined version": the only function and the only loop,
          scaling wind, solar and battery capital costs by 1, 1.25, 1.5 and 2.

WHY A COST MULTIPLIER AND NOT A CARBON PRICE. The course copy first read
technology-data master (11 Dec 2026), and its 2050 costs built 97% wind and solar at
every carbon price from $0 to $200/t, so a carbon sweep showed nothing. Here the
costs are pinned to v0.15.0, as 1N pins them, and the answer moves to:
- x1: 55% (gas, wind and solar 178.5, 37.9 and 178.5 TWh)
- x1.25: 45%
- x1.5: 40%
- x2: 3%
The cliff is still there, later. A one-node least-cost LP falls off a cliff that the
AR6 scenarios, spread across their range, do not. That contrast is the question the
notebook asks, and it does not answer it.
The gap between master and v0.15.0 is itself the reason for the pin.

THE AGREEMENT CHECK compares total system cost (the LP objective), not the share.
The objective of an LP is unique, while its generation mix need not be, so an
assertion on the share would hold only because HiGHS is deterministic -- the
trap this repository's CLAUDE.md names.

DATA ODDITIES THE NOTEBOOK SHOWS RATHER THAN HIDES: four AR6 US scenarios report a
wind+solar share above 1 (WITCH 5.0 at 47; two IMAGE 3.2 at 1.01-1.04). They are
printed, then dropped. read_iiasa(..., year=2050) returned every year, so the
notebook filters locally.

ENVIRONMENT. pyam-iamc 4.1 caps numpy below 2.5; the esm environment has 2.5.3.
So this notebook runs on its own kernel, esm-ar6 (tools/execute_notebooks.py,
KERNEL_FOR), and what ran is requirements-lock-ar6.txt.

    python tools/builders/build_ar6_comparison_notebook.py
    python tools/sync_setup_cells.py
    python tools/add_colab_badges.py
    python tools/execute_notebooks.py ipcc_ar6 --inplace
    python tools/check_notebooks.py graduate
"""
import json
import os
import uuid

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "notebooks", "graduate", "ipcc_ar6_comparison.ipynb")

TWH_PER_EJ = 1 / 0.0036          # 1 EJ = 277.78 TWh
MMBTU_PER_MWH = 3.412142
US = "United States of America"


def md(*lines):
    return {"cell_type": "markdown", "id": uuid.uuid4().hex[:8], "metadata": {},
            "source": "\n".join(lines)}


def code(*lines):
    return {"cell_type": "code", "id": uuid.uuid4().hex[:8], "execution_count": None,
            "metadata": {}, "outputs": [], "source": "\n".join(lines)}


C = [
md("# Your Model Beside the IPCC",
   "",
   "*Optional graduate exercise.* Your capacity-expansion model gives one answer for one place. "
   "For its Sixth Assessment Report (AR6), the IPCC collected about a thousand scenarios from "
   "dozens of models, every one written in the same format. This notebook puts a Texas answer "
   "beside them."),
code("import pandas as pd",
     "import matplotlib.pyplot as plt",
     "import pypsa",
     "import pyam",
     "from esm.tolerance import AGREEMENT_RTOL, relative"),
md("## Part 1: Texas in 2050, one node",
   "",
   "Costs for 2050 come from PyPSA's technology-data, a pinned release. They are in euros, and "
   "we treat them as dollars. Each cost becomes an annual payment per megawatt with the capital "
   "recovery factor. The gas price is yours to set: replace it with a forecast you can cite."),
code("GAS_USD_PER_MMBTU = 3.50     # replace, and cite your source",
     "RATE = 0.07",
     "TECH_DATA_VERSION = 'v0.15.0'",
     "c = pd.read_csv(f'https://raw.githubusercontent.com/PyPSA/technology-data/'",
     "                f'{TECH_DATA_VERSION}/outputs/costs_2050.csv', index_col=[0, 1])['value'].unstack()",
     "",
     "t = c.loc[['CCGT', 'onwind', 'solar-utility', 'battery inverter', 'battery storage']]",
     "crf = RATE / (1 - (1 + RATE) ** -t['lifetime'])",
     "annual = (crf + t['FOM'].fillna(0) / 100) * t['investment'] * 1000   # $/MW-yr ($/MWh-yr for storage)",
     "",
     "gas_marginal = (GAS_USD_PER_MMBTU * %.4f / c.loc['CCGT', 'efficiency']" % MMBTU_PER_MWH,
     "                + c.loc['CCGT', 'VOM'])",
     "print(f'gas at ${GAS_USD_PER_MMBTU}/MMBtu: CCGT runs at ${gas_marginal:.2f}/MWh')",
     "annual.round(0)"),
md("Hourly Texas load, and wind and solar output as a fraction of each one's peak, from the "
   "TX-123BT synthetic test case, one weather year, kept every third hour so the solve is quick."),
code("ts = pd.read_csv('../../data/vendor/tx123bt_profiles_2021.csv')",
     "ts.index = pd.date_range('2050-01-01', periods=len(ts), freq='h')",
     "ts = ts.iloc[::3]",
     "print(f'{len(ts)} snapshots; mean load {ts.load_mw.mean():,.0f} MW; '",
     "      f'wind {ts.wind_pu.mean():.2f}, solar {ts.solar_pu.mean():.2f} of peak on average')"),
md("One bus, Texas load, and four things the model may build: gas combined cycle, onshore wind, "
   "utility solar, and a four-hour battery. Nothing exists yet; it builds the cheapest system that "
   "serves every hour.",
   "",
   "**Before you solve, predict:** what share of Texas electricity in 2050 will wind and solar "
   "supply? Write the number down."),
code("n = pypsa.Network()",
     "n.set_snapshots(ts.index)",
     "n.snapshot_weightings.loc[:, :] = 3",
     "n.add('Bus', 'TX')",
     "n.add('Load', 'demand', bus='TX', p_set=ts.load_mw)",
     "n.add('Generator', 'gas', bus='TX', p_nom_extendable=True,",
     "      capital_cost=annual['CCGT'], marginal_cost=gas_marginal)",
     "n.add('Generator', 'wind', bus='TX', p_nom_extendable=True,",
     "      capital_cost=annual['onwind'], p_max_pu=ts.wind_pu)",
     "n.add('Generator', 'solar', bus='TX', p_nom_extendable=True,",
     "      capital_cost=annual['solar-utility'], p_max_pu=ts.solar_pu)",
     "n.add('StorageUnit', 'battery', bus='TX', p_nom_extendable=True, max_hours=4,",
     "      capital_cost=annual['battery inverter'] + 4 * annual['battery storage'],",
     "      efficiency_store=0.96, efficiency_dispatch=0.96)",
     "n.optimize(solver_name='highs')"),
md("Read the answer off the solve: energy by technology over the year, and the share from wind "
   "and solar."),
code("gen = n.generators_t.p.multiply(n.snapshot_weightings.generators, axis=0).sum() / 1e6   # TWh",
     "share = (gen['wind'] + gen['solar']) / gen.sum()",
     "system_cost = n.objective",
     "print(gen.round(1).to_string())",
     "print(f'wind + solar share: {share:.0%}; total system cost ${system_cost / 1e9:.1f} billion a year')"),
md("## Part 2: Your result in the IPCC's format",
   "",
   "Every AR6 number is one row: model, scenario, region, variable, unit, year, value. Variable "
   "names come from a shared template (`Secondary Energy|Electricity|Wind` is wind generation), "
   "and energy is in exajoules per year."),
code("TWH_PER_EJ = %.4f" % TWH_PER_EJ,
     "names = {'gas': 'Gas', 'wind': 'Wind', 'solar': 'Solar'}",
     "rows = [['ESM one-node', 'costs x1', 'Texas', f'Secondary Energy|Electricity|{names[g]}',",
     "         'EJ/yr', 2050, gen[g] / TWH_PER_EJ] for g in names]",
     "rows.append(['ESM one-node', 'costs x1', 'Texas', 'Secondary Energy|Electricity',",
     "             'EJ/yr', 2050, gen.sum() / TWH_PER_EJ])",
     "mine = pyam.IamDataFrame(pd.DataFrame(rows, columns=pyam.IAMC_IDX + ['year', 'value']))",
     "mine.timeseries()"),
md("## Part 3: The AR6 scenarios",
   "",
   "The AR6 Scenarios Database is public, and pyam reads it without a login. Each scenario "
   "carries a climate category, from C1 (warming held near 1.5 °C) to C8 (above 4 °C). The read "
   "takes about half a minute. Some scenarios report impossible values; the cell prints them "
   "before dropping them."),
code("V = ['Secondary Energy|Electricity', 'Secondary Energy|Electricity|Solar',",
     "     'Secondary Energy|Electricity|Wind']",
     "ar6 = pyam.read_iiasa('ar6-public', region='%s', variable=V, meta=['Category'])" % US,
     "ar6 = ar6.filter(year=2050, region='%s')   # the read returns every year; keep 2050" % US,
     "",
     "w = ar6.data.pivot_table(index=['model', 'scenario'], columns='variable', values='value').dropna()",
     "ar6_share = (w[V[1]] + w[V[2]]) / w[V[0]]",
     "cat = ar6.meta['Category'].reindex(ar6_share.index)",
     "keep = cat.str.match(r'C\\d$')",
     "ar6_share, cat = ar6_share[keep], cat[keep]",
     "odd = ~ar6_share.between(0, 1)",
     "print(f'{len(ar6_share)} scenarios with a climate category; {odd.sum()} report a share outside 0-1:')",
     "print(ar6_share[odd].round(2).to_string())",
     "ar6_share, cat = ar6_share[~odd], cat[~odd]",
     "ar6_share.groupby(cat).describe()[['count', '25%', '50%', '75%']].round(2)"),
md("Your number beside theirs."),
code("# alt: box plot of the share of United States electricity from wind and solar in 2050 across",
     "# AR6 scenarios, one box per climate category from C1 to C8, with a dashed horizontal line",
     "# at the Texas model's share.",
     "order = sorted(cat.unique())",
     "plt.figure(figsize=(8, 4))",
     "plt.boxplot([ar6_share[cat == k] for k in order], tick_labels=order)",
     "plt.axhline(share, ls='--', color='C1', label=f'Texas model: {share:.0%}')",
     "plt.ylim(0, 1)",
     "plt.legend(loc='lower left')",
     "plt.ylabel('wind + solar share of electricity, 2050')",
     "plt.xlabel('AR6 climate category (C1 = 1.5 °C ... C8 = above 4 °C)')",
     "plt.title('United States, AR6 scenarios, beside a Texas model')",
     "plt.tight_layout()",
     "plt.show()"),
md("**Questions.**",
   "",
   "1. Which categories does the Texas number sit inside? Is that where your prediction put it?",
   "2. Name two things an AR6 model contains that this one leaves out. For each, which way would "
   "it move the share?",
   "3. Is a Texas share supposed to match a national one? What would you need to know to say?"),
md("## Now the streamlined version: how sure are those costs?",
   "",
   "The same model as a function. It scales the capital cost of wind, solar and the battery, then "
   "solves again. At a scale of one it must reproduce Part 1's total system cost."),
code("base = {'wind': annual['onwind'], 'solar': annual['solar-utility']}",
     "battery = annual['battery inverter'] + 4 * annual['battery storage']",
     "",
     "def texas_share(multiplier):",
     "    # re-solves Part 1's network (PyPSA will not copy a solved one)",
     "    for g in base:",
     "        n.generators.loc[g, 'capital_cost'] = base[g] * multiplier",
     "    n.storage_units.loc['battery', 'capital_cost'] = battery * multiplier",
     "    n.optimize(solver_name='highs')",
     "    g = n.generators_t.p.multiply(n.snapshot_weightings.generators, axis=0).sum()",
     "    return (g['wind'] + g['solar']) / g.sum(), n.objective",
     "",
     "results = {m: texas_share(m) for m in [1, 1.25, 1.5, 2]}",
     "",
     "# Agreement on total cost, which every optimum shares, not on the share, which",
     "# a tie could move.",
     "gap = relative(results[1][1], system_cost)",
     "assert gap < AGREEMENT_RTOL, (results[1][1], system_cost)",
     "print({f'costs x{m}': f'{s:.0%}' for m, (s, _) in results.items()})"),
md("Every multiplier on the same axes."),
code("# alt: the same AR6 box plot by climate category, with one dashed horizontal line for each",
     "# capital-cost multiplier applied to the Texas model's wind, solar and battery costs.",
     "plt.figure(figsize=(8, 4))",
     "plt.boxplot([ar6_share[cat == k] for k in order], tick_labels=order)",
     "for i, (m, (s, _)) in enumerate(results.items()):",
     "    plt.axhline(s, ls='--', lw=1.5, color=f'C{i + 1}', label=f'costs x{m}: {s:.0%}')",
     "plt.ylim(0, 1)",
     "plt.legend(loc='lower left', fontsize=8)",
     "plt.ylabel('wind + solar share of electricity, 2050')",
     "plt.xlabel('AR6 climate category')",
     "plt.tight_layout()",
     "plt.show()"),
md("**Before class:** the Texas model moves from one answer to the other within a narrow range of "
   "costs, while the AR6 scenarios spread across the whole range. What do those models contain "
   "that would keep them from jumping? And how far off would the 2050 cost projections have to be "
   "to put Texas in the middle of C3?",
   "",
   "*Sources:*",
   "- E. Byers et al. (2022), AR6 Scenarios Database, v1.1, IIASA, `doi:10.5281/zenodo.5886911`.",
   "- J. Lu and X. Li, TX-123BT, `doi:10.6084/m9.figshare.22144616.v6`, CC BY 4.0.",
   "- PyPSA technology-data, GPL-3.0.",
   "- pyam, `pyam-iamc.readthedocs.io`."),
]


def verify():
    assert abs(TWH_PER_EJ - 277.7778) < 1e-3
    assert abs(400 / TWH_PER_EJ - 1.44) < 1e-9          # 400 TWh = 1.44 EJ
    src = "\n".join(c["source"] for c in C if c["cell_type"] == "code")
    assert "ar6.filter(year=2050" in src, "the AR6 read returns every year; keep the filter"
    assert "between(0, 1)" in src, "four AR6 US scenarios report a share above 1"
    assert "gap = relative(results[1][1], system_cost)" in src
    assert "assert gap < AGREEMENT_RTOL" in src
    words = sum(len(c["source"].split()) for c in C if c["cell_type"] == "markdown")
    assert len(C) <= 25 and words <= 700, (len(C), words)
    print("verify ok: %d cells, %d words of prose" % (len(C), words))


if __name__ == "__main__":
    verify()
    for i, c in enumerate(C):
        if c["cell_type"] == "code":
            compile(c["source"], "<cell %d>" % i, "exec")
    nb = {"cells": C,
          "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python",
                                      "name": "python3"},
                       "language_info": {"name": "python"}},
          "nbformat": 4, "nbformat_minor": 5}
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(nb, f, indent=1, ensure_ascii=False)
    print("wrote", os.path.relpath(OUT, ROOT))
