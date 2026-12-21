"""Eq. (1) without the remittance control (supervisor comment, round 3).

Remittances are never observed for some countries (Table S11), so those
countries drop out of the baseline regressions.  This script re-estimates
Eq. (1) without the remittance control, so that they re-enter, and compares
the group coefficients and the income gradient with the baseline.

Run from the repository root:
    python code/no_remit_check.py   ->  output/no_remit_check.xlsx
"""
import numpy as np
import pandas as pd
from scipy.stats import norm

from common import CONTROLS, GROUPS, GSHORT, LABEL, OUTCOMES, growth_by_group, load_data

_, reg, _, _ = load_data()
NO_REMIT = [c for c in CONTROLS if c != "remit"]

rows = []
for o in OUTCOMES:
    base_cc = None
    for spec, ctrl in [("Baseline", CONTROLS), ("Without remittances", NO_REMIT),
                       ("Without remittances, baseline countries", NO_REMIT)]:
        data = reg if spec != "Without remittances, baseline countries" else reg[reg["cc"].isin(base_cc)]
        res, used, gvars, est, p_trend = growth_by_group(data, o, controls=ctrl)
        if spec == "Baseline":
            base_cc = set(used["cc"])
        b = res.params[gvars]
        se = res.bse[gvars]
        V = res.cov_params().loc[gvars, gvars]
        diff = b.iloc[3] - b.iloc[0]
        se_diff = np.sqrt(V.iloc[3, 3] + V.iloc[0, 0] - 2 * V.iloc[3, 0])
        p_diff = 2 * (1 - norm.cdf(abs(diff / se_diff)))
        grp = used.merge(reg[["cc", "grp2000"]].drop_duplicates(), on="cc", how="left")
        row = {"Indicator": LABEL[o], "Specification": spec, "N": len(used),
               "Countries": used["cc"].nunique(),
               "High-income countries": grp.loc[grp["grp2000"] == GROUPS[3], "cc"].nunique()}
        for k, g in enumerate(GROUPS):
            row[f"{GSHORT[g]} b"] = b.iloc[k]
            row[f"{GSHORT[g]} se"] = se.iloc[k]
            row[f"{GSHORT[g]} p"] = res.pvalues[gvars[k]]
        row.update({"High-Low": diff, "High-Low se": se_diff, "High-Low p": p_diff,
                    "Trend contrast": est, "Trend p": p_trend,
                    "Stronger in": ("richer" if est > 0 else "poorer") if p_trend < 0.05 else "n.s."})
        rows.append(row)

out = pd.DataFrame(rows)
out.round(4).to_excel("output/no_remit_check.xlsx", index=False)
cols = ["Indicator", "Specification", "N", "Countries", "High-income countries", "Low b", "High b",
        "High-Low", "High-Low p", "Stronger in"]
print(out[cols].round(3).to_string())
