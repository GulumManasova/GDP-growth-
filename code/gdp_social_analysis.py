# %% [markdown]
# # Can GDP Growth Predict Future Social Development?
# Replication code. 155 countries, 1991-2024, World Bank WDI.
# Income groups: World Bank classification in 2000 (start of the period);
# robustness: time-varying groups (GDP-per-capita quartile in each year).
#
# Sections
#   0. Setup and preprocessing
#   1. Descriptive statistics (EDA)
#   2. Between vs within countries (Easterly-style check)
#   3. Main model: does growth predict the 3-year change? (two-way FE, growth x income group)
#   4. Effect in relative terms (1-SD growth shock as % of typical 3-year change)
#   5. Robustness (time-varying income groups, extra controls)
#   6. Out-of-time ML forecasting vs naive benchmarks (Diebold-Mariano + Benjamini-Hochberg)
#   7. Reverse direction: what predicts future growth?
#
# Run:  python gdp_social_analysis.py   (or cell by cell in Jupyter / VS Code)
# Needs: pandas numpy statsmodels scikit-learn scipy matplotlib openpyxl

# %% 0. Setup ---------------------------------------------------------------
import os
import warnings

import numpy as np
import pandas as pd
import statsmodels.api as sm
from statsmodels.stats.multitest import multipletests
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import Ridge
from sklearn.ensemble import RandomForestRegressor, HistGradientBoostingRegressor
from sklearn.neural_network import MLPRegressor
from sklearn.inspection import permutation_importance

warnings.filterwarnings("ignore")
np.random.seed(42)

DATA_PATH = "data/GDP_Social_Development_Dataset.xlsx"          # GDP_Social_Development_Dataset.xlsx (World Bank WDI extract)
OUT = "output"
os.makedirs(OUT, exist_ok=True)
H_MAIN = 3                                # main horizon (years)
TRAIN_END = 2015                          # last TARGET year used for training
TEST_START = 2016                         # first forecast ORIGIN in the test set

raw = pd.read_excel(DATA_PATH)
raw = raw.sort_values(["Country Code", "Year"]).reset_index(drop=True)

# short names
REN = {
    "Country Code": "cc", "Income Group (2000)": "grp2000",
    "GDP Growth (%)": "growth_raw", "GDP per Capita (constant 2015 USD)": "gdppc",
    "Primary Enrollment (% gross)": "enr_primary", "Secondary Enrollment (% gross)": "enr_secondary",
    "Tertiary Enrollment (% gross)": "enr_tertiary", "Gov. Education Spending (% of GDP)": "edu_spend",
    "Labor Force Participation Female (%)": "lfp_female", "Labor Force Participation Male (%)": "lfp_male",
    "Labor Force Participation Total (%)": "lfp_total", "Unemployment Total (%)": "unemp_total",
    "Unemployment Female (%)": "unemp_female", "Unemployment Male (%)": "unemp_male",
    "Employment in Agriculture (%)": "agri_emp", "Fertility Rate (births per woman)": "fertility",
    "Life Expectancy (years)": "life_exp", "Population Aged 0-14 (%)": "pop014",
    "Population Aged 65+ (%)": "pop65", "Urban Population (%)": "urban",
    "Population Total": "pop", "Inflation (%)": "inflation_raw",
    "Remittances (% of GDP)": "remit", "Education Sample": "edu_sample",
}
df = raw.rename(columns=REN)

# Education sample: countries with at least EDU_MIN_OBS annual observations (of 34)
# of EACH of the three gross enrolment ratios. Transparent, reproducible rule that
# replaces the coverage flag stored in the original Excel file.
EDU_MIN_OBS = 20
_edu_cnt = df.groupby("cc")[["enr_primary", "enr_secondary", "enr_tertiary"]].count().min(axis=1)
df["edu_flag_original"] = df["edu_sample"]
df["edu_sample"] = np.where(df["cc"].map(_edu_cnt) >= EDU_MIN_OBS, "Yes", "No")
print("Education sample:", int((_edu_cnt >= EDU_MIN_OBS).sum()), "countries")

OUTCOMES = ["enr_primary", "enr_secondary", "enr_tertiary", "life_exp",
            "lfp_female", "lfp_male", "lfp_total",
            "unemp_total", "unemp_female", "unemp_male"]
LABEL = {
    "enr_primary": "Primary enrolment", "enr_secondary": "Secondary enrolment",
    "enr_tertiary": "Tertiary enrolment", "life_exp": "Life expectancy",
    "lfp_female": "LFP, female", "lfp_male": "LFP, male", "lfp_total": "LFP, total",
    "unemp_total": "Unemployment, total", "unemp_female": "Unemployment, female",
    "unemp_male": "Unemployment, male",
}
EDU = ["enr_primary", "enr_secondary", "enr_tertiary"]
# +1 = higher is better, -1 = lower is better (used for "stronger effect" direction)
GOOD = {o: (-1 if o.startswith("unemp") else 1) for o in OUTCOMES}
CORE6 = ["enr_primary", "enr_secondary", "enr_tertiary", "life_exp", "lfp_female", "unemp_total"]
CONTROLS = ["fertility", "urban", "pop014", "infl_slog", "remit", "agri_emp"]
GROUPS = ["Low income", "Lower-middle income", "Upper-middle income", "High income"]
GSHORT = {"Low income": "Low", "Lower-middle income": "Lower-mid",
          "Upper-middle income": "Upper-mid", "High income": "High"}

# --- preprocessing -----------------------------------------------------------
lo, hi = df["growth_raw"].quantile([0.01, 0.99])
df["growth"] = df["growth_raw"].clip(lo, hi)                       # winsorise 1/99
df["lngdppc"] = np.log(df["gdppc"])
df["infl_slog"] = np.sign(df["inflation_raw"]) * np.log1p(df["inflation_raw"].abs())
df["lnpop"] = np.log(df["pop"])
print(f"Growth winsorised at [{lo:.2f}, {hi:.2f}]")


def interp_short(s, maxgap=2):
    """Linear interpolation of INTERIOR gaps of at most `maxgap` years."""
    na = s.isna()
    run_id = (na != na.shift()).cumsum()
    run_len = na.groupby(run_id).transform("sum")
    filled = s.interpolate(limit_area="inside")
    return s.where(~na, filled.where(run_len <= maxgap))


INTERP_VARS = OUTCOMES + CONTROLS + ["growth", "lngdppc", "edu_spend", "pop65", "lnpop"]
reg = df.copy()                                                     # regression data (interpolated)
for v in INTERP_VARS:
    reg[v] = reg.groupby("cc")[v].transform(interp_short)
fc = df.copy()                                                      # forecasting data (NOT interpolated)


def add_changes(d, h):
    g = d.groupby("cc")
    for o in OUTCOMES:
        d[f"d{h}_{o}"] = g[o].shift(-h) - d[o]
    return d


for h in (1, 3, 5):
    reg = add_changes(reg, h)
    fc = add_changes(fc, h)

# time-varying income group: GDP-per-capita quartile among countries in the same year
reg["grp_tv"] = reg.groupby("Year")["lngdppc"].transform(
    lambda s: pd.qcut(s, 4, labels=GROUPS) if s.notna().sum() >= 4 else np.nan)

xl = {}                                                             # tables for the Excel output

# %% 1. Descriptive statistics ------------------------------------------------
desc_vars = ["growth_raw", "gdppc"] + OUTCOMES + ["edu_spend", "agri_emp", "remit", "inflation_raw"]
desc = df[desc_vars].describe().T[["count", "mean", "std", "min", "50%", "max"]]
desc.index = [LABEL.get(v, v) for v in desc.index]
xl["1_descriptive"] = desc.round(2)

by_grp = df.groupby("grp2000")[["growth_raw", "gdppc"] + OUTCOMES].mean().T.reindex(columns=GROUPS)
by_grp.index = [LABEL.get(v, v) for v in by_grp.index]
xl["1_means_by_group"] = by_grp.round(2)
n_countries = df.drop_duplicates("cc")["grp2000"].value_counts().reindex(GROUPS)
print("\nCountries per 2000 income group:\n", n_countries.to_string())


# %% helpers: two-way fixed-effects OLS with country-clustered SE --------------
def fe_ols(d, y, xvars, country_fe=True, year_fe=True, extra_cat=None):
    cols = [y] + xvars + ["cc", "Year"] + ([extra_cat] if extra_cat else [])
    d = d[cols].dropna()
    X = d[xvars].astype(float)
    parts = [X]
    if country_fe:
        parts.append(pd.get_dummies(d["cc"], prefix="c", drop_first=True, dtype=float))
    if year_fe:
        parts.append(pd.get_dummies(d["Year"], prefix="y", drop_first=True, dtype=float))
    if extra_cat:
        parts.append(pd.get_dummies(d[extra_cat], prefix="g", drop_first=True, dtype=float))
    X = sm.add_constant(pd.concat(parts, axis=1))
    res = sm.OLS(d[y].astype(float), X).fit(
        cov_type="cluster", cov_kwds={"groups": pd.factorize(d["cc"])[0]})
    return res, d


def stars(p):
    return "***" if p < 0.01 else "**" if p < 0.05 else "*" if p < 0.1 else ""


# %% 2. Between vs within countries -------------------------------------------
rows = []
for o in CORE6:
    base = reg[reg["edu_sample"] == "Yes"] if o in EDU else reg
    # BETWEEN: country means 2015-2024, outcome on log GDP pc (HC1)
    cm = base[base["Year"].between(2015, 2024)].groupby("cc")[[o, "lngdppc"]].mean().dropna()
    rb = sm.OLS(cm[o], sm.add_constant(cm["lngdppc"])).fit(cov_type="HC1")
    # quadratic (diminishing returns)
    Xq = sm.add_constant(np.column_stack([cm["lngdppc"], cm["lngdppc"] ** 2]))
    rq = sm.OLS(cm[o].values, Xq).fit(cov_type="HC1")
    # WITHIN: levels on log GDP pc, two-way FE, without / with controls
    rw, _ = fe_ols(base, o, ["lngdppc"])
    rwc, _ = fe_ols(base, o, ["lngdppc"] + CONTROLS)
    k = np.log(1.1)
    rows.append({
        "Indicator": LABEL[o], "N countries (between)": len(cm),
        "Between: +10% richer": rb.params["lngdppc"] * k, "Between p": rb.pvalues["lngdppc"],
        "Between R2": rb.rsquared,
        "Quadratic term": rq.params[2], "Quadratic p": rq.pvalues[2],
        "Within (FE): +10% richer": rw.params["lngdppc"] * k, "Within p": rw.pvalues["lngdppc"],
        "Within+controls: +10% richer": rwc.params["lngdppc"] * k,
        "Within+controls p": rwc.pvalues["lngdppc"],
    })
bw = pd.DataFrame(rows)
xl["2_between_within"] = bw.round(4)
print("\n=== 2. Between vs within ===")
print(f"Between significant (p<0.05): {(bw['Between p'] < 0.05).sum()} of 6")
print(f"Within significant: {(bw['Within p'] < 0.05).sum()} of 6; "
      f"with controls: {(bw['Within+controls p'] < 0.05).sum()} of 6")

# income gradients WITHIN each income group (cross-section 2015-2024)
rows = []
for o in CORE6:
    base = reg[reg["edu_sample"] == "Yes"] if o in EDU else reg
    cm_all = base[base["Year"].between(2015, 2024)].groupby("cc").agg(
        y=(o, "mean"), x=("lngdppc", "mean"), g=("grp2000", "first")).dropna()
    sd_all = cm_all["y"].std()
    for gname in GROUPS:
        cm = cm_all[cm_all["g"] == gname]
        if len(cm) < 8:
            continue
        r = sm.OLS(cm["y"], sm.add_constant(cm["x"])).fit(cov_type="HC1")
        b10 = r.params["x"] * np.log(1.1)
        rows.append({"Indicator": LABEL[o], "Group": GSHORT[gname], "N": len(cm),
                     "+10% richer": b10, "% of cross-country SD": 100 * GOOD[o] * b10 / sd_all,
                     "p": r.pvalues["x"]})
xl["2_income_gradients_by_group"] = pd.DataFrame(rows).round(4)


# %% 3. Main model: growth -> 3-year change, by income group --------------------
def growth_by_group(d, o, h=H_MAIN, gcol="grp2000", controls=CONTROLS, tv=False):
    d = d.copy()
    if o in EDU:
        d = d[d["edu_sample"] == "Yes"]
    gvars = []
    for gname in GROUPS:
        v = "g_x_" + GSHORT[gname]
        d[v] = d["growth"] * (d[gcol] == gname).astype(float)
        d.loc[d[gcol].isna(), v] = np.nan
        gvars.append(v)
    xv = gvars + ["lngdppc", o] + controls
    res, used = fe_ols(d, f"d{h}_{o}", xv, extra_cat=gcol if tv else None)
    b = res.params[gvars].values
    V = res.cov_params().loc[gvars, gvars].values
    c = np.array([-3, -1, 1, 3]) * GOOD[o]                 # rises with income in the "good" direction
    est = c @ b
    se = np.sqrt(c @ V @ c)
    from scipy.stats import norm
    p_trend = 2 * (1 - norm.cdf(abs(est / se)))
    return res, used, gvars, est, p_trend


def growth_pooled(d, o, h=H_MAIN, controls=CONTROLS, own_level=True):
    d = d[d["edu_sample"] == "Yes"] if o in EDU else d
    res, used = fe_ols(d, f"d{h}_{o}", ["growth", "lngdppc"] + ([o] if own_level else []) + controls)
    return res, used


rows, coef_rows, rel_rows = [], [], []
for o in OUTCOMES:
    rp, up = growth_pooled(reg, o)
    rg, ug, gvars, est, p_trend = growth_by_group(reg, o)
    row = {"Indicator": LABEL[o], "N": int(rp.nobs), "Countries": up["cc"].nunique(),
           "All countries": rp.params["growth"], "All p": rp.pvalues["growth"]}
    for gname, v in zip(GROUPS, gvars):
        row[GSHORT[gname]] = rg.params[v]
        row[GSHORT[gname] + " p"] = rg.pvalues[v]
        ci = rg.conf_int().loc[v]
        coef_rows.append({"o": o, "group": GSHORT[gname], "b": rg.params[v],
                          "lo": ci[0], "hi": ci[1], "p": rg.pvalues[v]})
        # relative effect: 1-SD growth shock as % of typical |3-year change| in that group
        idx = ug.index[reg.loc[ug.index, "grp2000"] == gname]
        sd_g = reg.loc[idx, "growth"].std()
        typical = ug.loc[idx, f"d{H_MAIN}_{o}"].abs().mean()
        rel_rows.append({"Indicator": LABEL[o], "Group": GSHORT[gname],
                         "SD growth": sd_g, "Typical |3y change|": typical,
                         "Effect of 1-SD shock, % of typical change":
                             100 * GOOD[o] * rg.params[v] * sd_g / typical,
                         "p": rg.pvalues[v]})
    row["Trend contrast"] = est
    row["Trend p"] = p_trend
    row["Stronger in"] = ("richer" if est > 0 else "poorer") if p_trend < 0.05 else "n.s."
    rows.append(row)

main = pd.DataFrame(rows)
coefs = pd.DataFrame(coef_rows)
rel = pd.DataFrame(rel_rows)

# pretty table with stars (like Table 3 in the draft)
pretty = pd.DataFrame({"Indicator": main["Indicator"], "N": main["N"]})
pretty["All countries"] = [f"{b:.3f}{stars(p)}" for b, p in zip(main["All countries"], main["All p"])]
for gname in GROUPS:
    s = GSHORT[gname]
    pretty[s] = [f"{b:.3f}{stars(p)}" for b, p in zip(main[s], main[s + " p"])]
pretty["Stronger in"] = main["Stronger in"]
xl["3_main_table"] = pretty
xl["3_main_full"] = main.round(4)
xl["4_relative_effects"] = rel.round(3)
print("\n=== 3. Effect of +1 p.p. growth on the change over next 3 years (2000 groups) ===")
print(pretty.to_string(index=False))
print(f"Pooled growth effect significant (p<0.05): {(main['All p'] < 0.05).sum()} of 10; "
      f"(p<0.1): {(main['All p'] < 0.1).sum()} of 10")

# also horizons 1 and 5 (pooled), to show timing
rows = []
for h in (1, 3, 5):
    for o in OUTCOMES:
        r, _ = growth_pooled(reg, o, h=h)
        rows.append({"h": h, "Indicator": LABEL[o], "b": r.params["growth"], "p": r.pvalues["growth"]})
hz = pd.DataFrame(rows).pivot(index="Indicator", columns="h", values=["b", "p"])
hz.columns = [f"{a} (h={h})" for a, h in hz.columns]
xl["3_horizons_pooled"] = hz.loc[[LABEL[o] for o in OUTCOMES]].reset_index().round(4)

# %% 4. Figure 1: relative effects heatmap -------------------------------------
M = rel.pivot(index="Indicator", columns="Group", values="Effect of 1-SD shock, % of typical change")
P = rel.pivot(index="Indicator", columns="Group", values="p")
order_r = [LABEL[o] for o in OUTCOMES]
order_c = [GSHORT[g] for g in GROUPS]
M, P = M.loc[order_r, order_c], P.loc[order_r, order_c]
fig, ax = plt.subplots(figsize=(6, 5))
lim = np.nanmax(np.abs(M.values))
im = ax.imshow(M.values, cmap="RdBu", vmin=-lim, vmax=lim, aspect="auto")
ax.set_xticks(range(4), order_c)
ax.set_yticks(range(len(order_r)), order_r)
for i in range(M.shape[0]):
    for j in range(M.shape[1]):
        ax.text(j, i, f"{M.iat[i, j]:.0f}{stars(P.iat[i, j])}", ha="center", va="center", fontsize=9)
plt.colorbar(im, ax=ax, label="% of typical 3-year change (positive = better)")
plt.tight_layout()
plt.savefig(f"{OUT}/fig1_relative_effects.png", dpi=600)
plt.savefig(f"{OUT}/fig1_relative_effects.jpg", dpi=300)
plt.savefig(f"{OUT}/Fig1.pdf")
plt.savefig(f"{OUT}/Fig1.eps")
plt.close()

# Figure 2: coefficients with 95% CI
fig, axes = plt.subplots(5, 2, figsize=(6.5, 9), sharex=True)
for ax, o in zip(axes.flat, OUTCOMES):
    c = coefs[coefs["o"] == o]
    ax.errorbar(range(4), c["b"], yerr=[c["b"] - c["lo"], c["hi"] - c["b"]], fmt="o", capsize=3)
    ax.axhline(0, color="grey", lw=0.8)
    ax.set_title(LABEL[o], fontsize=9)
    ax.set_xticks(range(4), order_c, fontsize=8)
    ax.tick_params(axis="y", labelsize=8)
plt.tight_layout()
plt.savefig(f"{OUT}/fig2_coefficients_by_group.png", dpi=600)
plt.savefig(f"{OUT}/fig2_coefficients_by_group.jpg", dpi=300)
plt.savefig(f"{OUT}/Fig2.pdf")
plt.savefig(f"{OUT}/Fig2.eps")
plt.close()

# %% 5. Robustness ----------------------------------------------------------------
rows = []
for o in OUTCOMES:
    _, _, _, e00, p00 = growth_by_group(reg, o, gcol="grp2000")
    _, _, _, etv, ptv = growth_by_group(reg, o, gcol="grp_tv", tv=True)
    r_ext, _ = growth_pooled(reg, o, controls=CONTROLS + ["pop65", "edu_spend", "lnpop"])
    r_noc, _ = growth_pooled(reg, o, controls=[])
    r_base, _ = growth_pooled(reg, o)
    r_nolvl, _ = growth_pooled(reg, o, own_level=False)
    row = {"Indicator": LABEL[o],
           "Stronger in richer: 2000 groups": "yes" if (p00 < 0.05 and e00 > 0) else ("POORER" if p00 < 0.05 else "-"),
           "Stronger in richer: time-varying": "yes" if (ptv < 0.05 and etv > 0) else ("POORER" if ptv < 0.05 else "-"),
           "Pooled b (baseline)": r_base.params["growth"], "p baseline": r_base.pvalues["growth"],
           "Pooled b (no controls)": r_noc.params["growth"], "p no controls": r_noc.pvalues["growth"],
           "Pooled b (extra controls)": r_ext.params["growth"], "p extra controls": r_ext.pvalues["growth"],
           "N extra controls": int(r_ext.nobs),
           "Pooled b (no own level)": r_nolvl.params["growth"], "p no own level": r_nolvl.pvalues["growth"]}
    rows.append(row)
rob = pd.DataFrame(rows)
xl["5_robustness"] = rob.round(4)
print("\n=== 5. Robustness ===")
print(rob.iloc[:, :3].to_string(index=False))

# %% 6. Out-of-time forecasting ---------------------------------------------------
from scipy.stats import norm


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
    ctrl = d[CONTROLS].copy()
    return f, gdp, ctrl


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
    """Diebold-Mariano with country-clustered SE. Positive stat = model better."""
    d = e_bench ** 2 - e_model ** 2
    r = sm.OLS(d, np.ones(len(d))).fit(cov_type="cluster", cov_kwds={"groups": clusters})
    return r.params[0] / r.bse[0], 2 * (1 - norm.cdf(abs(r.params[0] / r.bse[0])))


def rmse(e):
    return float(np.sqrt(np.mean(e ** 2)))


fc_rows, fc_detail = [], []
for o in CORE6:
    base = fc[fc["edu_sample"] == "Yes"] if o in EDU else fc
    own, gdp, ctrl = make_features(base, o)
    for h in (1, 3, 5):
        y = base[f"d{h}_{o}"]
        tgt_year = base["Year"] + h
        ok = y.notna() & own.notna().all(axis=1) & gdp.notna().all(axis=1)
        tr = ok & (tgt_year <= TRAIN_END)
        te = ok & (base["Year"] >= TEST_START) & (tgt_year <= 2024)
        va = tr & (tgt_year > TRAIN_END - 5)               # validation = last 5 target years of train
        tr_in = tr & ~va
        med = ctrl[tr].median()
        Xc = ctrl.fillna(med)
        X_own = pd.concat([own, Xc], axis=1)
        X_all = pd.concat([own, gdp, Xc], axis=1)

        # naive benchmarks
        naive = {}
        naive["No change"] = pd.Series(0.0, index=base.index)
        naive["Trend"] = own["own_d3"] / 3 * h
        trainlvl = base[base["Year"] <= TRAIN_END]
        slope = trainlvl.groupby("cc")[o].apply(
            lambda s: (s.dropna().iloc[-1] - s.dropna().iloc[0]) /
                      max(1, (trainlvl.loc[s.dropna().index, "Year"].iloc[-1] -
                              trainlvl.loc[s.dropna().index, "Year"].iloc[0])) if s.notna().sum() >= 2 else np.nan)
        naive["Average change"] = base["cc"].map(slope).fillna(slope.median()) * h

        yte = y[te].values
        cl = pd.factorize(base.loc[te, "cc"])[0]
        e_naive = {k: yte - v[te].values for k, v in naive.items()}
        best_naive = min(e_naive, key=lambda k: rmse(e_naive[k]))

        preds = {}
        val_rmse = {}
        for fs_name, X in (("own", X_own), ("own+GDP", X_all)):
            for mname, m in models().items():
                m.fit(X[tr_in], y[tr_in])                     # model selection on validation
                val_rmse[(mname, fs_name)] = rmse(y[va].values - m.predict(X[va]))
                m = models()[mname]
                m.fit(X[tr], y[tr])                           # refit on full train
                preds[(mname, fs_name)] = m.predict(X[te])
                e = yte - preds[(mname, fs_name)]
                fc_detail.append({"Indicator": LABEL[o], "h": h, "Model": mname, "Features": fs_name,
                                  "Test RMSE": rmse(e), "Val RMSE": val_rmse[(mname, fs_name)],
                                  "Skill vs no change": 1 - rmse(e) / rmse(e_naive["No change"]),
                                  "Skill vs best naive": 1 - rmse(e) / rmse(e_naive[best_naive])})
        # best model (own+GDP) chosen on VALIDATION, not on the test set
        best_m = min([k for k in val_rmse if k[1] == "own+GDP"], key=val_rmse.get)[0]
        e_best = yte - preds[(best_m, "own+GDP")]
        e_best_own = yte - preds[(best_m, "own")]
        dm_nc, p_nc = dm_test(e_naive["No change"], e_best, cl)
        dm_bn, p_bn = dm_test(e_naive[best_naive], e_best, cl)
        dm_gdp, p_gdp = dm_test(e_best_own, e_best, cl)
        fc_rows.append({
            "Indicator": LABEL[o], "h": h, "N train": int(tr.sum()), "N test": int(te.sum()),
            "Best model (validation)": best_m, "RMSE best": rmse(e_best),
            "RMSE no change": rmse(e_naive["No change"]), "Best naive": best_naive,
            "RMSE best naive": rmse(e_naive[best_naive]),
            "Skill vs no change": 1 - rmse(e_best) / rmse(e_naive["No change"]),
            "Skill vs best naive": 1 - rmse(e_best) / rmse(e_naive[best_naive]),
            "DM vs no change": dm_nc, "p vs no change": p_nc,
            "DM vs best naive": dm_bn, "p vs best naive": p_bn,
            "RMSE same model w/o GDP": rmse(e_best_own),
            "DM GDP adds": dm_gdp, "p GDP adds": p_gdp,
        })
        print(f"  forecast {o} h={h}: best={best_m}, skill vs no-change={fc_rows[-1]['Skill vs no change']:.3f}")

fcs = pd.DataFrame(fc_rows)
fcd = pd.DataFrame(fc_detail)
for col in ["p vs no change", "p vs best naive", "p GDP adds"]:
    fcs[col + " (BH)"] = multipletests(fcs[col], method="fdr_bh")[1]

# which model type is best on the TEST set for each case (for the "neural net" claim)
best_test = fcd[fcd["Features"] == "own+GDP"].loc[
    fcd[fcd["Features"] == "own+GDP"].groupby(["Indicator", "h"])["Test RMSE"].idxmin()]
mlp = fcd[(fcd["Features"] == "own+GDP") & (fcd["Model"] == "NeuralNet(MLP)")]["Skill vs best naive"].mean()
tree_lin = fcd[(fcd["Features"] == "own+GDP") & (fcd["Model"] != "NeuralNet(MLP)")].groupby(
    ["Indicator", "h"])["Skill vs best naive"].max().mean()

summary = pd.DataFrame({
    "Test": ["Best model RMSE below 'no change'",
             "Better than 'no change' (DM, p<0.05, model better)",
             "  ... after Benjamini-Hochberg",
             "Better than best naive (DM, p<0.05, model better)",
             "  ... after Benjamini-Hochberg",
             "GDP features improve on own history (DM, p<0.05)",
             "  ... after Benjamini-Hochberg",
             "Neural network is the best model on test set",
             "Mean skill vs best naive: MLP",
             "Mean skill vs best naive: best tree/linear"],
    "Value (of 18)": [
        int((fcs["Skill vs no change"] > 0).sum()),
        int(((fcs["p vs no change"] < 0.05) & (fcs["DM vs no change"] > 0)).sum()),
        int(((fcs["p vs no change (BH)"] < 0.05) & (fcs["DM vs no change"] > 0)).sum()),
        int(((fcs["p vs best naive"] < 0.05) & (fcs["DM vs best naive"] > 0)).sum()),
        int(((fcs["p vs best naive (BH)"] < 0.05) & (fcs["DM vs best naive"] > 0)).sum()),
        int(((fcs["p GDP adds"] < 0.05) & (fcs["DM GDP adds"] > 0)).sum()),
        int(((fcs["p GDP adds (BH)"] < 0.05) & (fcs["DM GDP adds"] > 0)).sum()),
        int((best_test["Model"] == "NeuralNet(MLP)").sum()),
        round(mlp, 3), round(tree_lin, 3)],
})
xl["6_forecast_summary"] = summary
xl["6_forecast_by_case"] = fcs.round(4)
xl["6_forecast_all_models"] = fcd.round(4)
print("\n=== 6. Forecasting summary ===")
print(summary.to_string(index=False))

# %% 7. Reverse direction: what predicts future growth? ------------------------------
reg["g_future3"] = (reg.groupby("cc")["growth"].shift(-1) + reg.groupby("cc")["growth"].shift(-2)
                    + reg.groupby("cc")["growth"].shift(-3)) / 3
REV_VARS = OUTCOMES + ["edu_spend", "fertility", "urban", "pop014", "pop65",
                       "infl_slog", "remit", "agri_emp"]
REV_LABEL = {**LABEL, "edu_spend": "Education spending", "fertility": "Fertility",
             "urban": "Urban population", "pop014": "Population 0-14", "pop65": "Population 65+",
             "growth": "GDP growth (t)", "g_t1": "GDP growth (t-1)", "lngdppc": "Log GDP per capita",
             "infl_slog": "Inflation (signed log)", "remit": "Remittances", "agri_emp": "Agricultural employment"}
rows = []
for v in REV_VARS:
    d = reg.copy()
    d["z"] = (d[v] - d[v].mean()) / d[v].std()
    r, _ = fe_ols(d, "g_future3", ["z", "growth", "lngdppc"])
    ci = r.conf_int().loc["z"]
    rows.append({"Variable": REV_LABEL[v], "Effect of +1 SD on avg growth next 3y (p.p.)": r.params["z"],
                 "lo": ci[0], "hi": ci[1], "p": r.pvalues["z"], "N": int(r.nobs)})
rev = pd.DataFrame(rows)
rev["p (BH)"] = multipletests(rev["p"], method="fdr_bh")[1]
rev = rev.sort_values("Effect of +1 SD on avg growth next 3y (p.p.)")
xl["7_reverse_direction"] = rev.reset_index(drop=True).round(4)
print("\n=== 7. Reverse direction ===")
print(rev[["Variable", "Effect of +1 SD on avg growth next 3y (p.p.)", "p", "p (BH)"]].round(3).to_string(index=False))

# random forest forecasting future growth (out of time)
fr = fc.copy()
fr["g_future3"] = (fr.groupby("cc")["growth"].shift(-1) + fr.groupby("cc")["growth"].shift(-2)
                   + fr.groupby("cc")["growth"].shift(-3)) / 3
fr["g_t1"] = fr.groupby("cc")["growth"].shift(1)
feat = REV_VARS + ["growth", "g_t1", "lngdppc"]
ok = fr["g_future3"].notna() & fr[["growth", "lngdppc"]].notna().all(axis=1)
tr = ok & (fr["Year"] + 3 <= TRAIN_END)
te = ok & (fr["Year"] >= TEST_START) & (fr["Year"] + 3 <= 2024)
Xr = fr[feat].fillna(fr.loc[tr, feat].median())
rf = RandomForestRegressor(n_estimators=300, min_samples_leaf=5, max_features=0.5, n_jobs=2, random_state=42)
rf.fit(Xr[tr], fr.loc[tr, "g_future3"])
yte = fr.loc[te, "g_future3"].values
e_rf = yte - rf.predict(Xr[te])
e_mean = yte - fr.loc[tr, "g_future3"].mean()
cmean = fr[tr].groupby("cc")["g_future3"].mean()
e_cmean = yte - fr.loc[te, "cc"].map(cmean).fillna(fr.loc[tr, "g_future3"].mean()).values
pi = permutation_importance(rf, Xr[te], yte, n_repeats=20, random_state=42, n_jobs=2)
imp = pd.DataFrame({"Variable": [REV_LABEL.get(f, f) for f in feat], "Importance": pi.importances_mean,
                    "SD": pi.importances_std}).sort_values("Importance", ascending=False)
rf_rev = pd.DataFrame({"Metric": ["RMSE random forest", "RMSE global historical mean",
                                  "RMSE country historical mean",
                                  "RF improvement vs global mean (%)", "RF improvement vs country mean (%)"],
                       "Value": [rmse(e_rf), rmse(e_mean), rmse(e_cmean),
                                 100 * (1 - rmse(e_rf) / rmse(e_mean)), 100 * (1 - rmse(e_rf) / rmse(e_cmean))]})
xl["7_rf_future_growth"] = rf_rev.round(3)
xl["7_rf_importance"] = imp.reset_index(drop=True).round(4)
print(rf_rev.round(3).to_string(index=False))

fig, axes = plt.subplots(1, 2, figsize=(7.5, 5.5))
r_ = rev.sort_values("Effect of +1 SD on avg growth next 3y (p.p.)")
b = r_["Effect of +1 SD on avg growth next 3y (p.p.)"]
axes[0].errorbar(b, range(len(r_)), xerr=[b - r_["lo"], r_["hi"] - b], fmt="o", capsize=3)
axes[0].set_yticks(range(len(r_)), r_["Variable"], fontsize=8)
axes[0].axvline(0, color="grey", lw=0.8)
axes[0].set_title("a", loc="left", fontweight="bold")
axes[0].set_xlabel("Avg. GDP growth, next 3 years (p.p.) per +1 SD", fontsize=8)
top = imp.head(12).iloc[::-1]
axes[1].barh(top["Variable"], top["Importance"], xerr=top["SD"])
axes[1].set_title("b", loc="left", fontweight="bold")
axes[1].set_xlabel("Permutation importance (test set)", fontsize=8)
axes[1].tick_params(labelsize=8)
axes[0].tick_params(axis="x", labelsize=8)
plt.tight_layout()
plt.savefig(f"{OUT}/fig3_reverse_direction.png", dpi=600)
plt.savefig(f"{OUT}/fig3_reverse_direction.jpg", dpi=300)
plt.savefig(f"{OUT}/Fig3.pdf")
plt.savefig(f"{OUT}/Fig3.eps")
plt.close()

# %% Save all tables --------------------------------------------------------------
with pd.ExcelWriter(f"{OUT}/results.xlsx") as w:
    for name, t in xl.items():
        t.to_excel(w, sheet_name=name[:31], index=not isinstance(t.index, pd.RangeIndex))
print(f"\nSaved: {OUT}/results.xlsx and figures fig1-fig3")
