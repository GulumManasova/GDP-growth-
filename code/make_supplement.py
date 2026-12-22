"""Build the Supplementary Materials (LaTeX) from output/results.xlsx and
output/revision_results.xlsx.  Run after the two analysis scripts:
    python code/make_supplement.py      ->  paper/supplement_tables.tex
"""
import os

import numpy as np
import pandas as pd

R = pd.read_excel("output/results.xlsx", sheet_name=None)
V = pd.read_excel("output/revision_results.xlsx", sheet_name=None)
GS = ["Low", "Lower-mid", "Upper-mid", "High"]
os.makedirs("paper", exist_ok=True)


def st(p):
    return "^{***}" if p < 0.01 else "^{**}" if p < 0.05 else "^{*}" if p < 0.1 else ""


def cell(b, p, se=None, d=3):
    s = f"${b:.{d}f}{st(p)}$"
    if se is not None:
        s += f" \\newline {{\\scriptsize ({se:.{d}f})}}"
    return s


def coef_table(t, caption, label, note, with_all=True):
    cols = (["All"] if with_all and "All b" in t else []) + GS
    head = "Indicator & N & " + " & ".join(cols) + " & Stronger in \\\\"
    lines = []
    for _, r in t.iterrows():
        cells = []
        for c in cols:
            cells.append(f"${r[c + ' b']:.3f}{st(r[c + ' p'])}$ ({r[c + ' se']:.3f})")
        lines.append(f"{r['Indicator']} & {int(r['N']):,} & " + " & ".join(cells) + f" & {r['Stronger in']} \\\\")
    return table(caption, label, "l r " + "c " * len(cols) + "c", head, lines, note)


def table(caption, label, spec, head, lines, note, size="\\scriptsize"):
    return "\n".join([
        "\\begin{table}[H]", "\\centering", f"\\caption{{{caption}}}\\label{{{label}}}", size,
        "\\setlength{\\tabcolsep}{3pt}",
        "\\begin{adjustbox}{max width=\\textwidth}", f"\\begin{{tabular}}{{{spec}}}", "\\toprule", head, "\\midrule", *lines, "\\bottomrule",
        "\\end{tabular}", "\\end{adjustbox}", "\\par\\vspace{3pt}\\noindent{\\footnotesize{" + note + "}}", "\\end{table}", ""])


STAR = "Standard errors clustered by country in parentheses. $^{*}p<0.1$, $^{**}p<0.05$, $^{***}p<0.01$."
out = []

# S1 within-group cross-country gradients (C12)
g = R["2_income_gradients_by_group"]
lines = []
for ind, d in g.groupby("Indicator", sort=False):
    vals = {r["Group"]: f"${r['+10% richer']:.2f}{st(r['p'])}$ ({int(r['N'])})" for _, r in d.iterrows()}
    lines.append(ind + " & " + " & ".join(vals.get(x, "--") for x in GS) + " \\\\")
out.append(table("Cross-country income gradients within each 2000 income group: difference associated with being 10\\% richer (country averages 2015--2024)",
                 "tab:S1", "lcccc", "Indicator & Low & Lower-mid & Upper-mid & High \\\\", lines,
                 "OLS of the country average of each indicator on the country average of log GDP per capita, estimated separately in each group, HC1 standard errors; number of countries in parentheses. Units: percentage points (enrolment, LFP, unemployment) or years (life expectancy). $^{*}p<0.1$, $^{**}p<0.05$, $^{***}p<0.01$."))

# S2 baseline Eq. (1) with SEs (C14)
out.append(coef_table(V["R1_table4_full"], "Baseline Eq.~(1) with standard errors: association of +1 p.p.\\ GDP growth with the change over the next three years", "tab:S2",
                      "Identical to Table~4 of the main text; reproduced here for convenience, for comparison with the alternative specifications in Tables~S3, S4, S7 and S8. " + STAR))

# S3 fully interacted / separate by group (C8)
t = V["R2_separate_by_group"]
lines = []
for _, r in t.iterrows():
    lines.append(r["Indicator"] + " & " + " & ".join(f"${r[g + ' b']:.3f}{st(r[g + ' p'])}$ ({r[g + ' se']:.3f})" for g in GS) + " \\\\")
nrow = " & ".join(f"{int(t[g + ' countries'].max())}" for g in GS)
lines.append("\\midrule Countries (max.) & " + nrow + " \\\\")
out.append(table("Eq.~(1) estimated separately in each 2000 income group (all slopes, fixed effects and controls group-specific)",
                 "tab:S3", "lcccc", "Indicator & Low & Lower-mid & Upper-mid & High \\\\", lines, STAR))

# S4 without the current level (C13, C22)
out.append(coef_table(V["R3_no_level_full"], "Eq.~(1) without the current level of the indicator", "tab:S4",
                      "As Table~4 of the main text but without $y_{i,t}$ on the right-hand side. " + STAR))

# S5 ratio table (C13)
t = V["R3_ratio_high_low"]
lines = []
for _, r in t.iterrows():
    lines.append(f"{r['Indicator']} & {'yes' if r['Current level included'] else 'no'} & ${r['High b']:.3f}{st(r['High p'])}$ & ${r['Low b']:.3f}{st(r['Low p'])}$ & "
                 f"${r['Difference High-Low']:.3f}{st(r['Difference p'])}$ & {r['Ratio High/Low']:.1f} & [{r['Bootstrap 95% CI lo']:.1f}; {r['Bootstrap 95% CI hi']:.1f}] \\\\")
out.append(table("High- versus low-income coefficients for unemployment: difference and ratio",
                 "tab:S5", "lcccccc", "Indicator & Level incl. & High & Low & High $-$ Low & Ratio & 95\\% CI of ratio \\\\", lines,
                 "Coefficients from Eq.~(1) with and without the current level. The difference is tested with the clustered covariance matrix. The confidence interval of the ratio is a percentile interval from 999 country (pairs) bootstrap replications; because the low-income coefficient is close to zero, the ratio is not informative and the difference is reported in the main text. Differences and ratios are computed from unrounded coefficients, so they can differ slightly from values computed from the rounded coefficients shown. $^{*}p<0.1$, $^{**}p<0.05$, $^{***}p<0.01$."))

# S6 wild bootstrap (C9)
t = V["R4_wild_bootstrap"]
lines = []
for _, r in t.iterrows():
    cells = [f"{r[c + ' p (cluster)']:.3f} / {r[c + ' p (wild)']:.3f}" for c in ["All"] + GS]
    lines.append(r["Indicator"] + " & " + " & ".join(cells) + " \\\\")
out.append(table("Cluster-robust versus wild cluster bootstrap $p$-values for the growth coefficients of Eq.~(1)",
                 "tab:S6", "lccccc", "Indicator & All & Low & Lower-mid & Upper-mid & High \\\\", lines,
                 "Each cell: $p$-value with country-clustered standard errors / wild cluster restricted bootstrap $p$-value (Rademacher weights, 999 replications, null imposed, clustered by country)."))

# S7 time-varying quartiles (C16)
out.append(coef_table(V["R7_timevarying_full"], "Eq.~(1) with time-varying income groups (GDP-per-capita quartile in the same year)", "tab:S7",
                      "Quartile dummies included. " + STAR))

# S8 since 2000 (C6) and gross <= 100 (C5)
out.append(coef_table(V["R5_since_2000_full"], "Eq.~(1) for forecast origins 2000--2024 only", "tab:S8", STAR))
out.append(coef_table(V["R6_gross_le100_full"], "Education outcomes: Eq.~(1) restricted to country-years with a gross enrolment ratio of at most 100\\% at $t$ and $t+3$", "tab:S9",
                      "Share of education-sample observations above 100\\%: primary " +
                      f"{100*V['R6_share_above100'].iloc[0,1]:.0f}\\%, secondary {100*V['R6_share_above100'].iloc[1,1]:.0f}\\%, tertiary {100*V['R6_share_above100'].iloc[2,1]:.0f}\\%. " + STAR))

# S10 forecast RMSE by case (C17, C10; R2: raw DM p, DM sign, best model on test set)
f = V["R10_forecast_by_case_rmse"]
am = R["6_forecast_all_models"]
am = am[am["Features"] == "own+GDP"]
best_test = am.loc[am.groupby(["Indicator", "h"], sort=False)["Test RMSE"].idxmin()].set_index(["Indicator", "h"])["Model"]
short = lambda m: m.replace("NeuralNet(MLP)", "MLP").replace("RandomForest", "RF").replace("GradBoost", "GB")
lines = []
for s_name, d in f.groupby("Sample", sort=False):
    full = s_name.startswith("all")
    lines.append(f"\\multicolumn{{12}}{{l}}{{\\emph{{Test sample: {s_name}}}}} \\\\")
    for _, r in d.iterrows():
        bt = short(best_test[(r["Indicator"], r["h"])]) if full else "--"
        lines.append(f"{r['Indicator']} & {r['h']} & {short(r['Best model (validation)'])} & {bt} & {r['RMSE model']:.3f} & {r['RMSE no change']:.3f} & "
                     f"{r['RMSE trend']:.3f} & {r['RMSE average change']:.3f} & {r['RMSE model w/o GDP']:.3f} & "
                     f"${r['DM vs no change']:.2f}$ & {r['p vs no change']:.3f} & {r['p vs no change (BH)']:.3f} \\\\")
out.append(table("Out-of-time forecasts: RMSE of the selected model and of each naive benchmark, by indicator and horizon",
                 "tab:S10", "lcllcccccccc",
                 "Indicator & $h$ & Selected & Best on test & Model & No change & Trend & Avg.\\ change & Model w/o GDP & DM & $p$ & $p_{BH}$ \\\\", lines,
                 "Selected: model chosen on the validation set (target years 2011--2015); its RMSE is in column Model. Best on test: model with the lowest test RMSE among the four models with GDP features, full test period only; this is the basis for the count of six neural-network cases in Table 8. "
                 "MLP: neural network; RF: random forest; GB: gradient boosting. DM: Diebold--Mariano statistic, selected model versus no change; a negative value means the model is less accurate. "
                 "$p$: raw two-sided DM $p$-value; $p_{BH}$: Benjamini--Hochberg-adjusted $p$-value, adjusted within each test sample. Excluding target years 2020--2021 removes the COVID-19 shock from the evaluation. The test of the model against the model without GDP features is in Table~S14."))

# S14 added value of GDP features (R3, supervisor C4/C8)
f = V["R10_forecast_by_case_rmse"]
lines = []
for s_name, d in f.groupby("Sample", sort=False):
    lines.append(f"\\multicolumn{{8}}{{l}}{{\\emph{{Test sample: {s_name}}}}} \\\\")
    for _, r in d.iterrows():
        lines.append(f"{r['Indicator']} & {r['h']} & {r['Best model (validation)'].replace('NeuralNet(MLP)', 'MLP').replace('RandomForest', 'RF').replace('GradBoost', 'GB')} & {r['RMSE model']:.3f} & {r['RMSE model w/o GDP']:.3f} & "
                     f"${r['DM GDP adds']:.2f}$ & {r['p GDP adds']:.3f} & {r['p GDP adds (BH)']:.3f} \\\\")
S14 = table("Out-of-time forecasts: added value of the GDP features (selected model with versus without GDP features)",
                 "tab:S14", "lclccccc",
                 "Indicator & $h$ & Selected & With GDP & Without GDP & DM & $p$ & $p_{BH}$ \\\\", lines,
                 "With GDP / Without GDP: test RMSE of the model selected on the validation set, estimated with and without the GDP features (current growth, two lags, three-year average growth and log GDP per capita); the RMSE with GDP is the column Model in Table~S10. "
                 "DM: Diebold--Mariano statistic on squared errors with country-clustered standard errors; a positive value means that the GDP features make the forecast more accurate. "
                 "$p$: raw two-sided $p$-value; $p_{BH}$: Benjamini--Hochberg-adjusted $p$-value, adjusted within each test sample. These tests give the counts in the rows on GDP features in Table 8.")

# S15 Eq. (1) without the remittance control (R3, supervisor C4/C6)
nr = pd.read_excel("output/no_remit_check.xlsx")
lines = []
for ind, d in nr.groupby("Indicator", sort=False):
    for _, r in d.iterrows():
        spec = {"Baseline": "Baseline", "Without remittances": "No remittances",
                "Without remittances, baseline countries": "No remittances, baseline countries"}[r["Specification"]]
        lines.append(f"{ind} & {spec} & {int(r['Countries'])} & {int(r['High-income countries'])} & "
                     f"${r['Low b']:.3f}{st(r['Low p'])}$ & ${r['High b']:.3f}{st(r['High p'])}$ & ${r['High-Low']:.3f}{st(r['High-Low p'])}$ & {r['Stronger in']} \\\\")
S15 = table("Eq.~(1) without the remittance control", "tab:S15", "llrrcccc",
            "Indicator & Specification & Countries & High-income & Low & High & High $-$ Low & Stronger in \\\\", lines,
            "No remittances: Eq.~(1) without the remittance control, so that Bahrain, Singapore and the United Arab Emirates, which lack only remittance data, enter the regression; the other countries in Table~S11 still lack inflation data. "
            "No remittances, baseline countries: the same model on the countries of the baseline regression, which separates the effect of the omitted control from that of the additional countries. "
            "Low, High: growth coefficients of the low- and high-income groups; Stronger in: linear income-trend contrast, $p<0.05$. Standard errors clustered by country. $^{*}p<0.1$, $^{**}p<0.05$, $^{***}p<0.01$.")

# S11 dropped countries (C4; R4: every education regression checked separately)
att = pd.read_excel("output/sample_attrition.xlsx", sheet_name="dropped")
sz = pd.read_excel("output/sample_attrition.xlsx", sheet_name="sizes")
edu = att[att["Model"] != "other outcomes"]
lines = []
for c, g in edu.groupby("Country", sort=False):
    models = "education (all three)" if len(g) == 3 else ", ".join(g["Model"])
    reason = g["Reason"].iloc[0].replace("infl_slog", "inflation").replace("remit", "remittances")
    lines.append(f"{models} & {c} & {g['Income group'].iloc[0]} & {reason} \\\\")
for _, r in att[att["Model"] == "other outcomes"].iterrows():
    lines.append(f"other outcomes & {r['Country']} & {r['Income group']} & {r['Reason'].replace('infl_slog', 'inflation').replace('remit', 'remittances')} \\\\")
out.append(table("Countries in the dataset but not in the regression samples of Eq.~(1)", "tab:S11", "llll",
                 "Model & Country & 2000 group & Reason \\\\", lines,
                 "A country enters Eq.~(1) only if at least one year has the three-year lead of the outcome and all controls. Countries in the sample / in the regressions: "
                 + "; ".join(f"{r['Model']} {r['Countries in dataset']}/{r['Countries in regression']}" for _, r in sz.iterrows())
                 + ". Chad has remittance data for only three years, none of which coincides with a three-year lead of tertiary enrolment. Without the remittance control, Bahrain, Singapore and the United Arab Emirates re-enter (Table~S15)."))

t = V["R12_edu_sample_full"]
lines = []
for _, r in t.iterrows():
    lines.append(f"{r['Spec']} & {r['Indicator']} & {int(r['Countries in sample'])} & " + " & ".join(f"${r[c + ' b']:.3f}{st(r[c + ' p'])}$ ({r[c + ' se']:.3f})" for c in ["All"] + GS) + " \\\\")
out.append(table("Education outcomes under alternative definitions of the education sample", "tab:S12", "llrccccc",
                 "Sample & Indicator & Countries & All & Low & Lower-mid & Upper-mid & High \\\\", lines,
                 "Main rule: countries with at least 20 of 34 annual observations of each of the three gross enrolment ratios. Original flag: coverage flag stored in the compiled Excel file (97 countries), whose rule is not documented. " + STAR))

# S13 Nickell-bias check: half-panel jackknife (R2, C14)
if os.path.exists("output/nickell_check.xlsx"):
    nk = pd.read_excel("output/nickell_check.xlsx", sheet_name="SPJ")
    pz = lambda b, se: 2 * (1 - __import__("scipy.stats").stats.norm.cdf(abs(b / se)))
    lines = []
    for _, r in nk.iterrows():
        lines.append(f"{r['Indicator']} & {int(r['N']):,} & ${r['Low FE']:.3f}$ & ${r['Low SPJ']:.3f}{st(pz(r['Low SPJ'], r['Low SPJ se']))}$ ({r['Low SPJ se']:.3f}) & "
                     f"${r['High FE']:.3f}$ & ${r['High SPJ']:.3f}{st(pz(r['High SPJ'], r['High SPJ se']))}$ ({r['High SPJ se']:.3f}) & "
                     f"${r['High-Low FE']:.3f}$ & ${r['High-Low SPJ']:.3f}{st(r['High-Low SPJ p'])}$ ({r['High-Low SPJ se']:.3f}) \\\\")
    out.append(table("Nickell-bias check: Eq.~(1) with the half-panel jackknife bias correction", "tab:S13", "lrcccccc",
                     "Indicator & N & Low FE & Low SPJ & High FE & High SPJ & High $-$ Low FE & High $-$ Low SPJ \\\\", lines,
                     "FE: two-way fixed-effects estimate of Eq.~(1) (baseline). SPJ: half-panel jackknife of Dhaene and Jochmans (2015, \\emph{Review of Economic Studies} 82: 991--1030), $2\\hat\\beta - (\\hat\\beta_{1}+\\hat\\beta_{2})/2$, where $\\hat\\beta_{1}$ and $\\hat\\beta_{2}$ are estimated on forecast origins 1991--2005 and 2006--2021. "
                     f"Standard errors in parentheses from {int(pd.read_excel('output/nickell_check.xlsx', sheet_name='Settings').iloc[0, 1])} country (pairs) bootstrap replications of the whole procedure. $^{{*}}p<0.1$, $^{{**}}p<0.05$, $^{{***}}p<0.01$."))


out.append(S14)
out.append(S15)
open("paper/supplement_tables.tex", "w").write("\n".join(out))
print("written paper/supplement_tables.tex")
