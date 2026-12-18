"""Shared setup for the revision scripts.

Reproduces exactly the preprocessing of gdp_social_analysis.py (section 0) and
its helper functions, so that robustness_revision.py works on identical data.
"""
import warnings

import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy.stats import norm

warnings.filterwarnings("ignore")

DATA_PATH = "data/GDP_Social_Development_Dataset.xlsx"
H_MAIN = 3
TRAIN_END = 2015
TEST_START = 2016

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
UNEMP = ["unemp_total", "unemp_female", "unemp_male"]
GOOD = {o: (-1 if o.startswith("unemp") else 1) for o in OUTCOMES}
CORE6 = ["enr_primary", "enr_secondary", "enr_tertiary", "life_exp", "lfp_female", "unemp_total"]
CONTROLS = ["fertility", "urban", "pop014", "infl_slog", "remit", "agri_emp"]
GROUPS = ["Low income", "Lower-middle income", "Upper-middle income", "High income"]
GSHORT = {"Low income": "Low", "Lower-middle income": "Lower-mid",
          "Upper-middle income": "Upper-mid", "High income": "High"}


def interp_short(s, maxgap=2):
    """Linear interpolation of INTERIOR gaps of at most `maxgap` years."""
    na = s.isna()
    run_id = (na != na.shift()).cumsum()
    run_len = na.groupby(run_id).transform("sum")
    filled = s.interpolate(limit_area="inside")
    return s.where(~na, filled.where(run_len <= maxgap))


def add_changes(d, h):
    g = d.groupby("cc")
    for o in OUTCOMES:
        d[f"d{h}_{o}"] = g[o].shift(-h) - d[o]
        d[f"lead{h}_{o}"] = g[o].shift(-h)
    return d


EDU_MIN_OBS = 20   # education sample: >= 20 of 34 annual observations of each enrolment ratio


def load_data(path=DATA_PATH, edu_min_obs=EDU_MIN_OBS):
    raw = pd.read_excel(path).sort_values(["Country Code", "Year"]).reset_index(drop=True)
    df = raw.rename(columns=REN)
    cnt = df.groupby("cc")[["enr_primary", "enr_secondary", "enr_tertiary"]].count().min(axis=1)
    df["edu_flag_original"] = df["edu_sample"]
    df["edu_nobs_min"] = df["cc"].map(cnt)
    df["edu_sample"] = np.where(df["edu_nobs_min"] >= edu_min_obs, "Yes", "No")
    lo, hi = df["growth_raw"].quantile([0.01, 0.99])
    df["growth"] = df["growth_raw"].clip(lo, hi)
    df["lngdppc"] = np.log(df["gdppc"])
    df["infl_slog"] = np.sign(df["inflation_raw"]) * np.log1p(df["inflation_raw"].abs())
    df["lnpop"] = np.log(df["pop"])
    interp_vars = OUTCOMES + CONTROLS + ["growth", "lngdppc", "edu_spend", "pop65", "lnpop"]
    reg = df.copy()
    for v in interp_vars:
        reg[v] = reg.groupby("cc")[v].transform(interp_short)
    fc = df.copy()
    for h in (1, 3, 5):
        reg = add_changes(reg, h)
        fc = add_changes(fc, h)
    reg["grp_tv"] = reg.groupby("Year")["lngdppc"].transform(
        lambda s: pd.qcut(s, 4, labels=GROUPS) if s.notna().sum() >= 4 else np.nan)
    return df, reg, fc, interp_vars


def design(d, y, xvars, extra_cat=None):
    """Two-way FE design matrix (same as fe_ols in the main script)."""
    cols = [y] + xvars + ["cc", "Year"] + ([extra_cat] if extra_cat else [])
    d = d[cols].dropna()
    parts = [d[xvars].astype(float),
             pd.get_dummies(d["cc"], prefix="c", drop_first=True, dtype=float),
             pd.get_dummies(d["Year"], prefix="y", drop_first=True, dtype=float)]
    if extra_cat:
        parts.append(pd.get_dummies(d[extra_cat], prefix="g", drop_first=True, dtype=float))
    X = sm.add_constant(pd.concat(parts, axis=1))
    return d[y].astype(float), X, d


def fe_ols(d, y, xvars, extra_cat=None):
    yv, X, used = design(d, y, xvars, extra_cat)
    res = sm.OLS(yv, X).fit(cov_type="cluster", cov_kwds={"groups": pd.factorize(used["cc"])[0]})
    return res, used


def stars(p):
    return "***" if p < 0.01 else "**" if p < 0.05 else "*" if p < 0.1 else ""


def sample_for(d, o):
    return d[d["edu_sample"] == "Yes"] if o in EDU else d


def add_group_slopes(d, gcol="grp2000"):
    d = d.copy()
    gvars = []
    for gname in GROUPS:
        v = "g_x_" + GSHORT[gname]
        d[v] = d["growth"] * (d[gcol] == gname).astype(float)
        d.loc[d[gcol].isna(), v] = np.nan
        gvars.append(v)
    return d, gvars


def growth_by_group(d, o, h=H_MAIN, gcol="grp2000", controls=CONTROLS, own_level=True, tv=False):
    """Eq. (1): growth slope varies by group, everything else pooled."""
    d, gvars = add_group_slopes(sample_for(d, o), gcol)
    xv = gvars + ["lngdppc"] + ([o] if own_level else []) + controls
    res, used = fe_ols(d, f"d{h}_{o}", xv, extra_cat=gcol if tv else None)
    b = res.params[gvars].values
    V = res.cov_params().loc[gvars, gvars].values
    c = np.array([-3, -1, 1, 3]) * GOOD[o]
    est = c @ b
    se = np.sqrt(c @ V @ c)
    p_trend = 2 * (1 - norm.cdf(abs(est / se)))
    return res, used, gvars, est, p_trend


def growth_pooled(d, o, h=H_MAIN, controls=CONTROLS, own_level=True):
    res, used = fe_ols(sample_for(d, o), f"d{h}_{o}",
                       ["growth", "lngdppc"] + ([o] if own_level else []) + controls)
    return res, used
