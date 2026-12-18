# %% [markdown]
# # Revision analyses (response to supervisor comments C4-C22)
# Run after / independently of gdp_social_analysis.py:
#     python code/robustness_revision.py
# Writes output/revision_results.xlsx (one sheet per check).
#
#   R1  C14  Table 4 with standard errors and 95% CIs
#   R2  C8   Eq. (1) estimated separately in each income group (fully interacted)
#   R3  C13/C22  group coefficients without the current level + High/Low ratio with bootstrap CI
#   R4  C9   wild cluster bootstrap (restricted, Rademacher) p-values
#   R5  C6   origins 2000-2024 only
#   R6  C5   education: only country-years with gross ratio <= 100% at t and t+3
#   R7  C16  coefficients with time-varying income quartiles
#   R8  C7   number of interpolated values by indicator
#   R9  C4   why the regression samples have fewer countries than the dataset
#   R10 C10  forecasting results excluding target years 2020-2021 (COVID)
#   R11 C19  DM test: random forest vs historical means for future growth

# %% setup
import os
import sys
import time

import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy.stats import norm
from statsmodels.stats.multitest import multipletests
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import Ridge
from sklearn.ensemble import RandomForestRegressor, HistGradientBoostingRegressor
from sklearn.neural_network import MLPRegressor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import (CONTROLS, CORE6, EDU, GOOD, GROUPS, GSHORT, H_MAIN, LABEL, OUTCOMES,
                    TEST_START, TRAIN_END, UNEMP, add_group_slopes, design, fe_ols,
                    growth_by_group, growth_pooled, load_data, sample_for, stars)

OUT = "output"
os.makedirs(OUT, exist_ok=True)
B_WILD = 999        # wild-bootstrap replications
B_PAIRS = 999       # country (pairs) bootstrap replications for the ratio CI
rng = np.random.default_rng(42)
t0 = time.time()

df, reg, fc, INTERP_VARS = load_data()
xl = {}
GS = [GSHORT[g] for g in GROUPS]


def group_table(d, own_level=True, gcol="grp2000", tv=False, outcomes=OUTCOMES, label=""):
    """Eq. (1) by group: coefficient, SE, 95% CI and p for every indicator."""
    rows = []
    for o in outcomes:
        rp, up = (None, None)
        try:
            rp, up = growth_pooled(d, o, own_level=own_level)
        except Exception:
            pass
        rg, ug, gvars, est, p_tr = growth_by_group(d, o, gcol=gcol, own_level=own_level, tv=tv)
        row = {"Spec": label, "Indicator": LABEL[o], "N": int(rg.nobs), "Countries": ug["cc"].nunique()}
        if rp is not None:
            row.update({"All b": rp.params["growth"], "All se": rp.bse["growth"], "All p": rp.pvalues["growth"]})
        for s, v in zip(GS, gvars):
            ci = rg.conf_int().loc[v]
            row.update({f"{s} b": rg.params[v], f"{s} se": rg.bse[v],
                        f"{s} lo": ci[0], f"{s} hi": ci[1], f"{s} p": rg.pvalues[v]})
        row.update({"Trend contrast": est, "Trend p": p_tr,
                    "Stronger in": ("richer" if est > 0 else "poorer") if p_tr < 0.05 else "n.s."})
        rows.append(row)
    return pd.DataFrame(rows)


def pretty(t):
    """Compact 'b (se)***' version of a group table."""
    out = pd.DataFrame({"Indicator": t["Indicator"], "N": t["N"]})
    if "All b" in t:
        out["All"] = [f"{b:.3f}{stars(p)} ({s:.3f})" for b, s, p in zip(t["All b"], t["All se"], t["All p"])]
    for g in GS:
        out[g] = [f"{b:.3f}{stars(p)} ({s:.3f})" for b, s, p in zip(t[f"{g} b"], t[f"{g} se"], t[f"{g} p"])]
    out["Stronger in"] = t["Stronger in"]
    return out


# %% R1 (C14) baseline Table 4 with SEs and CIs ------------------------------------
base_tab = group_table(reg, label="baseline")
xl["R1_table4_with_se"] = pretty(base_tab)
xl["R1_table4_full"] = base_tab.round(4)
print("R1 done", round(time.time() - t0))

# %% R2 (C8) separate regressions in each group (fully interacted) ----------------
rows = []
for o in OUTCOMES:
    d0 = sample_for(reg, o)
    row = {"Indicator": LABEL[o]}
    for gname in GROUPS:
        s = GSHORT[gname]
        r, u = fe_ols(d0[d0["grp2000"] == gname], f"d{H_MAIN}_{o}", ["growth", "lngdppc", o] + CONTROLS)
        row.update({f"{s} b": r.params["growth"], f"{s} se": r.bse["growth"], f"{s} p": r.pvalues["growth"],
                    f"{s} N": int(r.nobs), f"{s} countries": u["cc"].nunique()})
    rows.append(row)
sep = pd.DataFrame(rows)
xl["R2_separate_by_group"] = sep.round(4)
xl["R2_separate_pretty"] = pd.DataFrame(
    {"Indicator": sep["Indicator"],
     **{g: [f"{b:.3f}{stars(p)} ({s_:.3f})" for b, s_, p in zip(sep[f"{g} b"], sep[f"{g} se"], sep[f"{g} p"])]
        for g in GS}})
print("R2 done", round(time.time() - t0))

# %% R3 (C13, C22) without current level + ratio High/Low ---------------------------
nolvl_tab = group_table(reg, own_level=False, label="no current level")
xl["R3_no_level_by_group"] = pretty(nolvl_tab)
xl["R3_no_level_full"] = nolvl_tab.round(4)


def fast_fe_by_group(sub, y, xvars):
    """Fast numpy version of fe_ols (point estimates only) for bootstrap replications.
    `sub` must contain column 'cid' (cluster/country id, may be duplicated by resampling)."""
    cid = pd.factorize(sub["cid"])[0]
    yr = pd.factorize(sub["Year"])[0]
    n = len(sub)
    C = np.zeros((n, cid.max() + 1)); C[np.arange(n), cid] = 1
    Y = np.zeros((n, yr.max() + 1)); Y[np.arange(n), yr] = 1
    X = np.column_stack([sub[xvars].to_numpy(float), C, Y[:, 1:]])
    beta = np.linalg.lstsq(X, sub[y].to_numpy(float), rcond=None)[0]
    return beta[:len(xvars)]


rows = []
for o in UNEMP:
    for own_level in (True, False):
        d, gvars = add_group_slopes(sample_for(reg, o))
        xv = gvars + ["lngdppc"] + ([o] if own_level else []) + CONTROLS
        yv = f"d{H_MAIN}_{o}"
        used = d[[yv] + xv + ["cc", "Year"]].dropna().reset_index(drop=True)
        res, _ = fe_ols(used, yv, xv)
        bH, bL = res.params["g_x_High"], res.params["g_x_Low"]
        ratio = bH / bL
        idx = {c: np.where(used["cc"].to_numpy() == c)[0] for c in used["cc"].unique()}
        ccs = np.array(list(idx))
        draws = []
        for b in range(B_PAIRS):
            pick = rng.choice(ccs, size=len(ccs), replace=True)
            parts = [used.iloc[idx[c]].assign(cid=k) for k, c in enumerate(pick)]
            sub = pd.concat(parts, ignore_index=True)
            bb = fast_fe_by_group(sub, yv, xv)
            draws.append(bb[xv.index("g_x_High")] / bb[xv.index("g_x_Low")])
        draws = np.array(draws)
        lo, hi = np.percentile(draws, [2.5, 97.5])
        rows.append({"Indicator": LABEL[o], "Current level included": own_level,
                     "High b": bH, "High p": res.pvalues["g_x_High"],
                     "Low b": bL, "Low p": res.pvalues["g_x_Low"],
                     "Ratio High/Low": ratio, "Bootstrap 95% CI lo": lo, "Bootstrap 95% CI hi": hi,
                     "Share of draws with Low b of wrong sign (ratio<0)": float((draws < 0).mean()),
                     "Difference High-Low": bH - bL,
                     "Difference p": float(2 * (1 - norm.cdf(abs((bH - bL) / np.sqrt(
                         res.cov_params().loc["g_x_High", "g_x_High"] + res.cov_params().loc["g_x_Low", "g_x_Low"]
                         - 2 * res.cov_params().loc["g_x_High", "g_x_Low"])))))})
ratio_tab = pd.DataFrame(rows)
xl["R3_ratio_high_low"] = ratio_tab.round(4)
print("R3 done", round(time.time() - t0))


# %% R4 (C9) wild cluster restricted bootstrap ----------------------------------------
def wild_p(yv_, X_, clusters, j, B=B_WILD):
    """WCR bootstrap p-value (Rademacher weights, null b_j = 0, CRV1 t-statistics)."""
    y = yv_.to_numpy(float)
    X = X_.to_numpy(float)
    cl = pd.factorize(clusters)[0]
    G = cl.max() + 1
    n, k = X.shape
    A = np.linalg.pinv(X)                                  # k x n
    Gm = np.zeros((n, G)); Gm[np.arange(n), cl] = 1

    def tstat(Ymat):
        bet = A @ Ymat
        E = Ymat - X @ bet
        S = Gm.T @ (A[j][:, None] * E)
        se = np.sqrt((S ** 2).sum(0))
        return bet[j] / se

    t_obs = tstat(y[:, None])[0]
    Xr = np.delete(X, j, axis=1)
    br = np.linalg.lstsq(Xr, y, rcond=None)[0]
    fit_r = Xr @ br
    e_r = y - fit_r
    W = rng.choice([-1.0, 1.0], size=(G, B))
    Ystar = fit_r[:, None] + e_r[:, None] * W[cl]
    t_b = tstat(Ystar)
    return float(np.mean(np.abs(t_b) >= abs(t_obs)))


rows = []
for o in OUTCOMES:
    d, gvars = add_group_slopes(sample_for(reg, o))
    xv = gvars + ["lngdppc", o] + CONTROLS
    yv, X, used = design(d, f"d{H_MAIN}_{o}", xv)
    res = sm.OLS(yv, X).fit(cov_type="cluster", cov_kwds={"groups": pd.factorize(used["cc"])[0]})
    row = {"Indicator": LABEL[o]}
    for s, v in zip(GS, gvars):
        row[f"{s} b"] = res.params[v]
        row[f"{s} p (cluster)"] = res.pvalues[v]
        row[f"{s} p (wild)"] = wild_p(yv, X, used["cc"], list(X.columns).index(v))
    # pooled coefficient
    yv2, X2, used2 = design(sample_for(reg, o), f"d{H_MAIN}_{o}", ["growth", "lngdppc", o] + CONTROLS)
    r2 = sm.OLS(yv2, X2).fit(cov_type="cluster", cov_kwds={"groups": pd.factorize(used2["cc"])[0]})
    row["All b"] = r2.params["growth"]
    row["All p (cluster)"] = r2.pvalues["growth"]
    row["All p (wild)"] = wild_p(yv2, X2, used2["cc"], list(X2.columns).index("growth"))
    rows.append(row)
wild = pd.DataFrame(rows)
xl["R4_wild_bootstrap"] = wild.round(4)
print("R4 done", round(time.time() - t0))

# %% R5 (C6) origins 2000-2024 only -----------------------------------------------------
t2000 = group_table(reg[reg["Year"] >= 2000], label="origins 2000-2024")
xl["R5_since_2000"] = pretty(t2000)
xl["R5_since_2000_full"] = t2000.round(4)

# %% R6 (C5) gross enrolment <= 100% --------------------------------------------------
rows = []
for o in EDU:
    d = reg.copy()
    keep = (d[o] <= 100) & (d[f"lead{H_MAIN}_{o}"] <= 100)
    t = group_table(d[keep], outcomes=[o], label="gross ratio <= 100 at t and t+3")
    rows.append(t)
le100 = pd.concat(rows, ignore_index=True)
xl["R6_gross_le100"] = pretty(le100)
xl["R6_gross_le100_full"] = le100.round(4)
share = {LABEL[o]: float((reg.loc[reg["edu_sample"] == "Yes", o] > 100).mean()
                         / reg.loc[reg["edu_sample"] == "Yes", o].notna().mean()) for o in EDU}
xl["R6_share_above100"] = pd.DataFrame({"Indicator": list(share), "Share of observations > 100%": list(share.values())}).round(3)
print("R5-R6 done", round(time.time() - t0))

# %% R7 (C16) time-varying quartiles: coefficients ------------------------------------
tv_tab = group_table(reg, gcol="grp_tv", tv=True, label="time-varying quartiles")
xl["R7_timevarying_coefs"] = pretty(tv_tab)
xl["R7_timevarying_full"] = tv_tab.round(4)

# %% R8 (C7) interpolated values --------------------------------------------------------
rows = []
for v in OUTCOMES + CONTROLS + ["growth", "lngdppc"]:
    base = df[df["edu_sample"] == "Yes"] if v in EDU else df
    r_ = reg.loc[base.index]
    n_orig = int(base[v].notna().sum())
    n_int = int((base[v].isna() & r_[v].notna()).sum())
    rows.append({"Variable": LABEL.get(v, v), "Observed": n_orig, "Interpolated": n_int,
                 "Interpolated, % of used": round(100 * n_int / (n_orig + n_int), 2)})
xl["R8_interpolation"] = pd.DataFrame(rows)
# share of regression observations whose 3-year change uses an interpolated value
rows = []
for o in OUTCOMES:
    res, used = growth_pooled(reg, o)
    lead_interp = df.groupby("cc")[o].shift(-H_MAIN).isna()
    now_interp = df[o].isna()
    touched = (lead_interp | now_interp).loc[used.index]
    rows.append({"Indicator": LABEL[o], "Regression N": len(used),
                 "N with interpolated y(t) or y(t+3)": int(touched.sum()),
                 "%": round(100 * touched.mean(), 2)})
xl["R8_interp_in_regressions"] = pd.DataFrame(rows)
# main table without any interpolated outcome values
rows = []
for o in OUTCOMES:
    d = reg.copy()
    d = d[df[o].notna() & df.groupby("cc")[o].shift(-H_MAIN).notna()]
    rows.append(group_table(d, outcomes=[o], label="no interpolated outcome values"))
noint = pd.concat(rows, ignore_index=True)
xl["R8_no_interpolated_y"] = pretty(noint)
xl["R8_no_interpolated_full"] = noint.round(4)
print("R7-R8 done", round(time.time() - t0))

# %% R9 (C4) sample attrition ----------------------------------------------------------
rows = []
for o in ["enr_secondary", "life_exp"]:
    base = sample_for(reg, o)
    need = {"3-year lead of outcome": f"d{H_MAIN}_{o}", "growth": "growth", "log GDP pc": "lngdppc",
            **{c: c for c in CONTROLS}}
    _, used = growth_pooled(reg, o)
    lost = sorted(set(base["cc"]) - set(used["cc"]))
    for c in lost:
        sub = base[base["cc"] == c]
        complete_by = {k: int(sub[v].notna().sum()) for k, v in need.items()}
        missing = [k for k, n in complete_by.items() if n == 0]
        rows.append({"Model": "education" if o in EDU else "other outcomes", "Country": sub["Country"].iloc[0],
                     "cc": c, "Income group": sub["grp2000"].iloc[0],
                     "Variables never observed": ", ".join(missing) if missing else "(no year with all variables jointly)"})
xl["R9_dropped_countries"] = pd.DataFrame(rows)
xl["R9_sample_sizes"] = pd.DataFrame([{"Model": m, "Countries in dataset": int(sample_for(reg, o)['cc'].nunique()), "Countries in regression": int(growth_pooled(reg, o)[1]['cc'].nunique())} for m, o in (("primary", "enr_primary"), ("secondary", "enr_secondary"), ("tertiary", "enr_tertiary"), ("other outcomes", "life_exp"))])

# %% R10 (C10) forecasting excluding COVID target years --------------------------------
def make_features(d, o):
    g = d.groupby("cc")
    f = pd.DataFrame(index=d.index)
    f["own_level"] = d[o]
    f["own_d1"] = d[o] - g[o].shift(1)
    f["own_d3"] = d[o] - g[o].shift(3)
    gdp = pd.DataFrame(index=d.index)
    gdp["g_t"] = d["growth"]
    gdp["g_t1"] = g["growth"].shift(1)
    gdp["g_t2"] = g["growth"].shift(2)
    gdp["g_avg3"] = (gdp["g_t"] + gdp["g_t1"] + gdp["g_t2"]) / 3
    gdp["lngdppc"] = d["lngdppc"]
    return f, gdp, d[CONTROLS].copy()


def models():
    return {
        "Ridge": make_pipeline(StandardScaler(), Ridge(alpha=1.0)),
        "RandomForest": RandomForestRegressor(n_estimators=200, min_samples_leaf=5,
                                              max_features=0.5, n_jobs=2, random_state=42),
        "GradBoost": HistGradientBoostingRegressor(max_iter=300, learning_rate=0.05,
                                                   max_leaf_nodes=15, random_state=42),
        "NeuralNet(MLP)": make_pipeline(StandardScaler(), MLPRegressor(
            hidden_layer_sizes=(64, 32), alpha=1e-3, early_stopping=True,
            max_iter=1000, random_state=42)),
    }


def dm_test(e_bench, e_model, clusters):
    d = e_bench ** 2 - e_model ** 2
    r = sm.OLS(d, np.ones(len(d))).fit(cov_type="cluster", cov_kwds={"groups": clusters})
    z = r.params[0] / r.bse[0]
    return z, 2 * (1 - norm.cdf(abs(z)))


def rmse(e):
    return float(np.sqrt(np.mean(e ** 2)))


rows = []
for o in CORE6:
    base = fc[fc["edu_sample"] == "Yes"] if o in EDU else fc
    own, gdp, ctrl = make_features(base, o)
    for h in (1, 3, 5):
        y = base[f"d{h}_{o}"]
        tgt = base["Year"] + h
        ok = y.notna() & own.notna().all(axis=1) & gdp.notna().all(axis=1)
        tr = ok & (tgt <= TRAIN_END)
        te = ok & (base["Year"] >= TEST_START) & (tgt <= 2024)
        va = tr & (tgt > TRAIN_END - 5)
        tr_in = tr & ~va
        Xc = ctrl.fillna(ctrl[tr].median())
        X_own = pd.concat([own, Xc], axis=1)
        X_all = pd.concat([own, gdp, Xc], axis=1)
        trainlvl = base[base["Year"] <= TRAIN_END]
        slope = trainlvl.groupby("cc")[o].apply(
            lambda s: (s.dropna().iloc[-1] - s.dropna().iloc[0]) /
                      max(1, (trainlvl.loc[s.dropna().index, "Year"].iloc[-1] -
                              trainlvl.loc[s.dropna().index, "Year"].iloc[0])) if s.notna().sum() >= 2 else np.nan)
        naive = {"No change": pd.Series(0.0, index=base.index),
                 "Trend": own["own_d3"] / 3 * h,
                 "Average change": base["cc"].map(slope).fillna(slope.median()) * h}
        val = {}
        for fs, X in (("own", X_own), ("own+GDP", X_all)):
            for mname, m in models().items():
                m.fit(X[tr_in], y[tr_in])
                val[(mname, fs)] = rmse(y[va].values - m.predict(X[va]))
        best_m = min([k for k in val if k[1] == "own+GDP"], key=val.get)[0]
        preds = {}
        for fs, X in (("own", X_own), ("own+GDP", X_all)):
            m = models()[best_m]
            m.fit(X[tr], y[tr])
            preds[fs] = pd.Series(m.predict(X[te]), index=y[te].index)
        for sample_name, mask in (("all test years", te[te].index),
                                  ("excl. target years 2020-2021", te[te & ~tgt.isin([2020, 2021])].index)):
            yt = y.loc[mask].values
            cl = pd.factorize(base.loc[mask, "cc"])[0]
            en = {k: yt - v.loc[mask].values for k, v in naive.items()}
            bn = min(en, key=lambda k: rmse(en[k]))
            eb = yt - preds["own+GDP"].loc[mask].values
            eo = yt - preds["own"].loc[mask].values
            z1, p1 = dm_test(en["No change"], eb, cl)
            z2, p2 = dm_test(en[bn], eb, cl)
            z3, p3 = dm_test(eo, eb, cl)
            rows.append({"Sample": sample_name, "Indicator": LABEL[o], "h": h, "N test": len(yt),
                         "Best model (validation)": best_m,
                         "RMSE model": rmse(eb), "RMSE no change": rmse(en["No change"]),
                         "RMSE trend": rmse(en["Trend"]), "RMSE average change": rmse(en["Average change"]),
                         "RMSE model w/o GDP": rmse(eo), "Best naive": bn,
                         "Skill vs no change": 1 - rmse(eb) / rmse(en["No change"]),
                         "Skill vs best naive": 1 - rmse(eb) / rmse(en[bn]),
                         "DM vs no change": z1, "p vs no change": p1,
                         "DM vs best naive": z2, "p vs best naive": p2,
                         "DM GDP adds": z3, "p GDP adds": p3})
    print("  forecast", o, round(time.time() - t0))
fcr = pd.DataFrame(rows)
summ = []
for sname, g in fcr.groupby("Sample", sort=False):
    g = g.copy()
    for c in ["p vs no change", "p vs best naive", "p GDP adds"]:
        g[c + " (BH)"] = multipletests(g[c], method="fdr_bh")[1]
    fcr.loc[g.index, [c + " (BH)" for c in ["p vs no change", "p vs best naive", "p GDP adds"]]] = \
        g[[c + " (BH)" for c in ["p vs no change", "p vs best naive", "p GDP adds"]]].values
    summ.append({"Sample": sname,
                 "Model RMSE below no change": int((g["Skill vs no change"] > 0).sum()),
                 "Better than no change (p<0.05)": int(((g["p vs no change"] < .05) & (g["DM vs no change"] > 0)).sum()),
                 "... after BH": int(((g["p vs no change (BH)"] < .05) & (g["DM vs no change"] > 0)).sum()),
                 "Worse than no change (p<0.05)": int(((g["p vs no change"] < .05) & (g["DM vs no change"] < 0)).sum()),
                 "Better than best naive (p<0.05)": int(((g["p vs best naive"] < .05) & (g["DM vs best naive"] > 0)).sum()),
                 "... after BH ": int(((g["p vs best naive (BH)"] < .05) & (g["DM vs best naive"] > 0)).sum()),
                 "GDP improves (p<0.05)": int(((g["p GDP adds"] < .05) & (g["DM GDP adds"] > 0)).sum()),
                 "GDP improves after BH": int(((g["p GDP adds (BH)"] < .05) & (g["DM GDP adds"] > 0)).sum()),
                 "GDP worsens (p<0.05)": int(((g["p GDP adds"] < .05) & (g["DM GDP adds"] < 0)).sum())})
xl["R10_forecast_summary_covid"] = pd.DataFrame(summ)
xl["R10_forecast_by_case_rmse"] = fcr.round(4)
print("R10 done", round(time.time() - t0))

# %% R11 (C19) DM test for the future-growth forecast ---------------------------------
REV_VARS = OUTCOMES + ["edu_spend", "fertility", "urban", "pop014", "pop65", "infl_slog", "remit", "agri_emp"]
fr = fc.copy()
g_ = fr.groupby("cc")["growth"]
fr["g_future3"] = (g_.shift(-1) + g_.shift(-2) + g_.shift(-3)) / 3
fr["g_t1"] = g_.shift(1)
feat = REV_VARS + ["growth", "g_t1", "lngdppc"]
ok = fr["g_future3"].notna() & fr[["growth", "lngdppc"]].notna().all(axis=1)
tr = ok & (fr["Year"] + 3 <= TRAIN_END)
te = ok & (fr["Year"] >= TEST_START) & (fr["Year"] + 3 <= 2024)
Xr = fr[feat].fillna(fr.loc[tr, feat].median())
rf = RandomForestRegressor(n_estimators=300, min_samples_leaf=5, max_features=0.5, n_jobs=2, random_state=42)
rf.fit(Xr[tr], fr.loc[tr, "g_future3"])
yte = fr.loc[te, "g_future3"].values
cl = pd.factorize(fr.loc[te, "cc"])[0]
e_rf = yte - rf.predict(Xr[te])
gmean = fr.loc[tr, "g_future3"].mean()
e_g = yte - gmean
cmean = fr[tr].groupby("cc")["g_future3"].mean()
e_c = yte - fr.loc[te, "cc"].map(cmean).fillna(gmean).values
rows = []
for name, e in (("Global historical mean (all countries, training period)", e_g),
                ("Country's own historical mean (training period)", e_c)):
    z, p = dm_test(e, e_rf, cl)
    rows.append({"Benchmark": name, "RMSE benchmark": rmse(e), "RMSE random forest": rmse(e_rf),
                 "Improvement %": 100 * (1 - rmse(e_rf) / rmse(e)), "DM stat (+ = RF better)": z, "p": p})
xl["R11_growth_forecast_dm"] = pd.DataFrame(rows).round(4)

# %% R12 (C4) education sample definition ------------------------------------------
rows = []
for name, thr, use_flag in (("Main rule: >= 20 obs of each ratio", 20, False),
                            ("Looser rule: >= 16 obs of each ratio", 16, False),
                            ("Original coverage flag in the Excel file", 20, True)):
    _, reg_alt, _, _ = load_data(edu_min_obs=thr)
    if use_flag:
        reg_alt["edu_sample"] = reg_alt["edu_flag_original"]
    t = group_table(reg_alt, outcomes=EDU, label=name)
    t.insert(1, "Countries in sample", reg_alt.loc[reg_alt["edu_sample"] == "Yes", "cc"].nunique())
    rows.append(t)
edu_alt = pd.concat(rows, ignore_index=True)
xl["R12_edu_sample_full"] = edu_alt.round(4)
print("R12 done", round(time.time() - t0))

# %% save -------------------------------------------------------------------------
with pd.ExcelWriter(f"{OUT}/revision_results.xlsx") as w:
    for name, t in xl.items():
        t.to_excel(w, sheet_name=name[:31], index=False)
print(f"Saved {OUT}/revision_results.xlsx in {round(time.time() - t0)} s")
