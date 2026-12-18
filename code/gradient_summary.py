"""Summary of the income gradient across specifications (main-text Tables 5-6).
    python code/gradient_summary.py   ->  output/gradient_summary.xlsx
"""
import os
import sys

import numpy as np
import pandas as pd
from scipy.stats import norm

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import (CONTROLS, GOOD, GROUPS, GSHORT, H_MAIN, LABEL, OUTCOMES, fe_ols,
                    growth_by_group, load_data, sample_for)

df, reg, fc, _ = load_data()
C = np.array([-3, -1, 1, 3])


def p2(z):
    return float(2 * (1 - norm.cdf(abs(z))))


def spec_grouped(d, o, **kw):
    res, used, gvars, est, p_tr = growth_by_group(d, o, **kw)
    b = res.params[gvars].values
    V = res.cov_params().loc[gvars, gvars].values
    diff = b[3] - b[0]
    se_d = np.sqrt(V[3, 3] + V[0, 0] - 2 * V[0, 3])
    return b, est, p_tr, diff, p2(diff / se_d), [res.pvalues[v] for v in gvars]


def spec_separate(d, o):
    d0 = sample_for(d, o)
    b, se, p = [], [], []
    for g in GROUPS:
        r, _ = fe_ols(d0[d0["grp2000"] == g], f"d{H_MAIN}_{o}", ["growth", "lngdppc", o] + CONTROLS)
        b.append(r.params["growth"]); se.append(r.bse["growth"]); p.append(r.pvalues["growth"])
    b, se = np.array(b), np.array(se)
    c = C * GOOD[o]
    est = c @ b
    p_tr = p2(est / np.sqrt((c ** 2 * se ** 2).sum()))
    diff = b[3] - b[0]
    return b, est, p_tr, diff, p2(diff / np.sqrt(se[3] ** 2 + se[0] ** 2)), p


SPECS = {
    "Baseline (2000 groups)": lambda o: spec_grouped(reg, o),
    "Time-varying quartiles": lambda o: spec_grouped(reg, o, gcol="grp_tv", tv=True),
    "Separate by group": lambda o: spec_separate(reg, o),
    "Without current level": lambda o: spec_grouped(reg, o, own_level=False),
    "Origins 2000-2024": lambda o: spec_grouped(reg[reg["Year"] >= 2000], o),
}
rows = []
for o in OUTCOMES:
    for name, f in SPECS.items():
        b, est, p_tr, diff, p_diff, ps = f(o)
        rows.append({"Indicator": LABEL[o], "Spec": name,
                     **{f"{GSHORT[g]} b": b[i] for i, g in enumerate(GROUPS)},
                     **{f"{GSHORT[g]} p": ps[i] for i, g in enumerate(GROUPS)},
                     "Contrast": est, "Contrast p": p_tr,
                     "Stronger in": ("richer" if est > 0 else "poorer") if p_tr < 0.05 else "n.s.",
                     "High-Low": diff, "High-Low p": p_diff})
out = pd.DataFrame(rows)
out.to_excel("output/gradient_summary.xlsx", index=False)
print(out.pivot(index="Indicator", columns="Spec", values="Stronger in").loc[[LABEL[o] for o in OUTCOMES]].to_string())
u = out[out["Indicator"] == "Unemployment, total"]
print(u[["Spec", "Low b", "Low p", "High b", "High p", "High-Low", "High-Low p"]].round(3).to_string(index=False))
