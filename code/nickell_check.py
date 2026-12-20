"""Nickell-bias check for Eq. (1): half-panel (split-panel) jackknife.

Dhaene and Jochmans (2015): with country fixed effects and the lagged level of
the dependent variable on the right-hand side, the fixed-effects estimator has a
bias of order 1/T.  Estimating the model on the first and second halves of the
time dimension and combining

    b_SPJ = 2 * b_full - (b_first + b_second) / 2

removes the leading bias term.  Standard errors come from a country (pairs)
bootstrap of the whole procedure.

Run from the repository root:
    python code/nickell_check.py   ->  output/nickell_check.xlsx
"""
import time

import numpy as np
import pandas as pd

from common import (CONTROLS, GROUPS, GSHORT, H_MAIN, LABEL, OUTCOMES,
                    add_group_slopes, load_data, sample_for)

B = int(__import__("os").environ.get("NB", 199))
SEED = 20261221
rng = np.random.default_rng(SEED)


def fe_params(d, y, xvars):
    """Two-way FE by within transformation (country and year dummies), OLS coefficients only."""
    d = d[[y] + xvars + ["cid", "Year"]].dropna()
    X = pd.concat([d[xvars].astype(float),
                   pd.get_dummies(d["cid"], prefix="c", drop_first=True, dtype=float),
                   pd.get_dummies(d["Year"], prefix="y", drop_first=True, dtype=float)], axis=1)
    X.insert(0, "const", 1.0)
    beta, *_ = np.linalg.lstsq(X.values, d[y].values.astype(float), rcond=None)
    return pd.Series(beta[1:1 + len(xvars)], index=xvars), d


def spj(d, o):
    """Full, half-panel and split-panel jackknife estimates of the four group slopes."""
    y = f"d{H_MAIN}_{o}"
    d, gvars = add_group_slopes(d)
    xv = gvars + ["lngdppc", o] + CONTROLS
    b_full, used = fe_params(d, y, xv)
    years = np.sort(used["Year"].unique())
    cut = years[len(years) // 2]
    b1, _ = fe_params(d[d["Year"] < cut], y, xv)
    b2, _ = fe_params(d[d["Year"] >= cut], y, xv)
    b_spj = 2 * b_full - (b1 + b2) / 2
    return b_full[gvars].values, b_spj[gvars].values, len(used), cut, years


def resample(d):
    ccs = d["cc"].unique()
    draw = rng.choice(ccs, size=len(ccs), replace=True)
    parts = [d[d["cc"] == c].assign(cid=f"{c}_{k}") for k, c in enumerate(draw)]
    return pd.concat(parts, ignore_index=True)


_, reg, _, _ = load_data()
reg["cid"] = reg["cc"]
t0 = time.time()
rows = []
for o in OUTCOMES:
    d = sample_for(reg, o)
    full, sp, n, cut, years = spj(d, o)
    boot_full, boot_spj = [], []
    for _ in range(B):
        db = resample(d)
        bf, bs, *_ = spj(db, o)
        boot_full.append(bf)
        boot_spj.append(bs)
    boot_full, boot_spj = np.array(boot_full), np.array(boot_spj)
    se_full, se_spj = boot_full.std(axis=0, ddof=1), boot_spj.std(axis=0, ddof=1)
    diff_full, diff_spj = full[3] - full[0], sp[3] - sp[0]
    se_dfull = (boot_full[:, 3] - boot_full[:, 0]).std(ddof=1)
    se_dspj = (boot_spj[:, 3] - boot_spj[:, 0]).std(ddof=1)
    row = {"Indicator": LABEL[o], "N": n, "Split year": int(cut),
           "Origins": f"{years.min()}-{years.max()}"}
    for k, g in enumerate(GROUPS):
        s = GSHORT[g]
        row[f"{s} FE"] = full[k]
        row[f"{s} SPJ"] = sp[k]
        row[f"{s} SPJ se"] = se_spj[k]
    row.update({"High-Low FE": diff_full, "High-Low FE se": se_dfull,
                "High-Low SPJ": diff_spj, "High-Low SPJ se": se_dspj,
                "High-Low SPJ p": float(2 * (1 - __import__("scipy.stats").stats.norm.cdf(abs(diff_spj / se_dspj)))),
                "Bias correction, High (%)": 100 * (sp[3] - full[3]) / abs(full[3])})
    rows.append(row)
    print(LABEL[o], round(time.time() - t0), "s")

out = pd.DataFrame(rows)
with pd.ExcelWriter("output/nickell_check.xlsx") as xl:
    out.round(4).to_excel(xl, sheet_name="SPJ", index=False)
    pd.DataFrame({"Setting": ["Bootstrap replications", "Seed", "Method"],
                  "Value": [B, SEED, "Half-panel jackknife (Dhaene and Jochmans 2015); country pairs bootstrap"]}
                 ).to_excel(xl, sheet_name="Settings", index=False)
print(out[["Indicator", "High FE", "High SPJ", "Low FE", "Low SPJ", "High-Low SPJ", "High-Low SPJ p",
           "Bias correction, High (%)"]].round(3).to_string())
