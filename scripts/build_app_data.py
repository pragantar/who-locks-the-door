"""Build the small aggregated CSV files the app reads, from the Global Findex 2025 microdata.

Run from the analysis folder (it needs common.py and data/analysis.pkl made by step1_prepare.py):
    python scripts/build_app_data.py <path-to-analysis-folder> <output-data-folder>
The microdata itself is never copied into the app; only weighted rates and counts are written.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

src, out = Path(sys.argv[1]), Path(sys.argv[2])
sys.path.insert(0, str(src))
from common import rescale_weights  # noqa: E402

CONTROLS = ["female", "age", "age2", "inc_q2", "inc_q3", "inc_q4", "inc_q5", "employed", "rural"]
MEDIATORS = ["internet_use", "account", "smartphone"]
OUTCOMES = ["protection", "pin_change", "exposure", "victim"]

d = pd.read_pickle(src / "data" / "analysis.pkl")


def sample(outcome):
    m = d[outcome].notna() & d["educ"].notna() & d[CONTROLS + MEDIATORS].notna().all(axis=1) & d["wgt"].notna()
    if outcome == "victim":
        m &= d["exposure"].eq(1)
    if outcome == "pin_change":
        m &= d["protection"].eq(1)
    s = d[m].copy()
    keep = s.groupby("economy")[outcome].transform(lambda x: x.nunique() > 1)
    s = s[keep].copy()
    s["w"] = rescale_weights(s)
    return s


def wmean(x, w):
    return float(np.average(x, weights=w)) * 100 if len(x) else np.nan


rows = []
overall = []
for o in OUTCOMES:
    s = sample(o)
    for (eco, code, reg), g in s.groupby(["economy", "economycode", "region"]):
        for e in (1, 2, 3):
            ge = g[g.educ == e]
            rows.append(dict(economy=eco, iso3=code, region=reg, outcome=o, educ=e,
                             rate=wmean(ge[o], ge.w) if len(ge) else np.nan, n=len(ge)))
        rows.append(dict(economy=eco, iso3=code, region=reg, outcome=o, educ=0, rate=wmean(g[o], g.w), n=len(g)))
    for e in (1, 2, 3):
        ge = s[s.educ == e]
        overall.append(dict(outcome=o, educ=e, rate=wmean(ge[o], ge.w), n=len(ge)))
    overall.append(dict(outcome=o, educ=0, rate=wmean(s[o], s.w), n=len(s)))

rates = pd.DataFrame(rows)
rates["rate"] = rates["rate"].round(2)
rates.to_csv(out / "economy_rates.csv", index=False)
pd.DataFrame(overall).round(2).to_csv(out / "overall_rates.csv", index=False)

# economy profile: access shares among phone owners in the locking sample
s = sample("protection")
prof = []
for (eco, code, reg), g in s.groupby(["economy", "economycode", "region"]):
    r = dict(economy=eco, iso3=code, region=reg, n=len(g))
    for v in MEDIATORS:
        r[f"{v}_share"] = round(wmean(g[v], g.w), 2)
    low = g[g.educ == 1]
    high = g[g.educ >= 2]
    r["lock_primary"] = round(wmean(low["protection"], low.w), 2) if len(low) else np.nan
    r["lock_secondary_plus"] = round(wmean(high["protection"], high.w), 2) if len(high) else np.nan
    r["n_primary"], r["n_secondary_plus"] = len(low), len(high)
    prof.append(r)
pd.DataFrame(prof).to_csv(out / "economy_profile.csv", index=False)
print(len(rates), "rate rows;", rates.economy.nunique(), "economies")
