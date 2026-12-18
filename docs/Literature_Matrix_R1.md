---
title: "Literature Matrix (revised, R1)"
subtitle: "Can GDP Growth Predict Future Social Development? — 155 countries, 1991–2024, World Bank income groups"
date: "December 2026"
geometry: margin=2cm
fontsize: 10pt
---

**Scope.** This matrix lists the sources cited in the revised manuscript (R1). The study uses World Bank income groups for all 155 countries; it has **no country or regional focus** (the earlier draft focused on Kyrgyzstan and Central Asia, and that block has been removed). Priority: ★★★ key source · ★★ important · ★ supplementary.

**Research gap.** Easterly (1999) showed a strong *between*-country but weak *within*-country link between income and quality of life. Later work confirms this pattern for health (Preston 1975; Georgiadis et al. 2010), well-being (Easterlin et al. 2010; O'Connor 2026) and female participation (Gaddis and Klasen 2014). Machine-learning studies mostly forecast GDP itself and rarely test against naive benchmarks. **Gap:** an indicator-by-indicator test, for many countries and by income group, of whether growth predicts future changes in education, health and labour outcomes, with strict out-of-time forecast validation.

## 1. Growth and human development

| Source | Priority | Data / method | Main finding | Use in the paper |
|---|---|---|---|---|
| Easterly (1999), *J. Econ. Growth* 4(3) | ★★★ | Global panel 1960–1990, 81 quality-of-life indicators; levels, FE, IV | Strong link in levels; within countries growth matters for few indicators | Anchor paper; Sections 1, 2.1, 4.1, 5.1 |
| Preston (1975), *Population Studies* 29(2) | ★★★ | Cross-country, 1900s–1960s | Life expectancy rises with income at a diminishing rate; most gains from shifts of the curve | Concavity (Table 3); null result for life expectancy |
| Prados de la Escosura (2022), CEPR DP 17151 | ★ | Long-run historical panel | Health gains reflect both growth and medical knowledge | Section 2.1 |
| Georgiadis, Pineda & Rodríguez (2010), UNDP HDRP 2010/32 | ★★ | Cross-country panel | Levels of income and life expectancy correlate; changes do not | Sections 2.1, 5.1 |
| Ranis, Stewart & Ramirez (2000), *World Dev.* 28(2) | ★★★ | Cross-country 1970–1992 | Growth reaches human development mainly through public spending | Channels; Sections 2.1, 5.1, 5.2 |
| Beri, Cochrane & Fazlullah (2025), *EPAA* 33(24) | ★★ | 72 low/middle-income countries, ARDL | Public spending drives primary enrolment | Sections 2.1, 5.1, 5.2 |
| Bils & Klenow (2000), *AER* 90(5) | ★★ | Calibrated model | Causality may run from growth to schooling | Motivates RQ4 |

## 2. Growth, poverty and well-being

| Source | Priority | Data / method | Main finding | Use in the paper |
|---|---|---|---|---|
| Dollar & Kraay (2002), *J. Econ. Growth* 7(3) | ★★ | 92 countries, four decades | Income of the poorest fifth rises proportionally with mean income | Section 2.2, 5.2 |
| Dollar, Kleineberg & Kraay (2016), *Eur. Econ. Rev.* 81 | ★★ | 121 countries | Growth still accounts for most income growth of the poor | Section 2.2 |
| Lübker, Smith & Weeks (2002), *J. Int. Dev.* 14(5) | ★ | Critique | Policy conclusions of Dollar–Kraay are unsafe | Section 2.2 |
| Adams (2004), *World Dev.* 32(12) | ★ | 60 developing countries | Growth elasticity of poverty varies widely | Sections 2.2, 5.2 |
| Easterlin (1974); Easterlin et al. (2010), *PNAS* 107(52) | ★★ | Cross-country and time series | Happiness–income paradox: link in levels, not in long-run changes | Sections 2.2, 5.1 |
| Stevenson & Wolfers (2008), *BPEA* 2008(1) | ★★ | Many datasets | Growth associated with rising life satisfaction | Counter-evidence, Section 2.2 |
| Fors Connolly, Hjerm & Gärling (2026), *Sci. Rep.* 16 | ★ | 33 European countries, ESS | Growth predicts within-country rises in emotional well-being | Counter-evidence, Section 2.2 (corrected use) |
| O'Connor (2026), *J. Wellbeing Econ.* | ★★ | Review | Long-run happiness changes unrelated to long-run growth | Sections 2.2, 5.1 |
| Porter, Stern & Green (2014), Social Progress Index | ★ | Index of social outcomes | Correlated with GDP, but not automatic | Sections 2.2, 5.1 |

## 3. Growth and the labour market

| Source | Priority | Data / method | Main finding | Use in the paper |
|---|---|---|---|---|
| Okun (1962) | ★★ | US data | Okun's law | Section 2.3 |
| Ball, Leigh & Loungani (2017), *JMCB* 49(7) | ★★★ | US + 20 advanced economies | Okun's law strong and stable | Sections 2.3, 4.2 |
| Ball, Furceri, Leigh & Loungani (2019), *Open Econ. Rev.* 30(5) | ★★★ | 71 countries | Okun coefficient about half as large in developing economies | Income gradient; Sections 2.3, 4.2, 5.1, 5.2 |
| Goldin (1995) | ★★★ | Cross-country + US history | U-shaped female participation | Table 3; Section 5.1 |
| Gaddis & Klasen (2014), *J. Popul. Econ.* 27(3) | ★★★ | Global panel | U-curve weak within countries | Section 5.1 |
| Klasen (2019), *WB Res. Obs.* 34(2) | ★★★ | Review + FE regressions | Female participation driven by structure, norms, shocks | Sections 2.3, 5.1, 5.2 |

## 4. Forecasting and inference methods

| Source | Priority | Data / method | Main finding | Use in the paper |
|---|---|---|---|---|
| Bolhuis & Rayner (2020), IMF WP 20/45 | ★★ | ML ensemble, Turkey | ML lowers GDP forecast errors vs. traditional models | Example of high-accuracy claims; Sections 1.2, 2.4 |
| Annastasya, Passarella & Yamani (2025), *Discover Analytics* 3 | ★★ | Indonesia, 8 ML models | Gradient boosting most accurate (weak validation) | Sections 1.2, 2.4, 5.1 |
| Chen, Kim, Lin & Na (2025), *Sustainability* 17(3) | ★ | 107 countries, deep learning | Transformer most accurate for GDP per capita | Sections 1.2, 2.4, 5.1 |
| Semenyuk & Kofliuk (2026), *TAPR* 4(4(90)) | ★ | Ukraine + analogue countries | Pooling similar countries helps short series | Section 2.4 |
| Grinsztajn, Oyallon & Varoquaux (2022), NeurIPS | ★★ | 45 tabular benchmarks | Tree models beat deep learning on tabular data | Sections 2.4, 4.4 |
| Diebold & Mariano (1995), *JBES* 13(3) | ★★★ | Method | Test of equal predictive accuracy | Sections 3.6, 4.4 |
| Benjamini & Hochberg (1995), *JRSS B* 57(1) | ★★★ | Method | False discovery rate correction | Sections 3.6, 4.4, 4.5 |
| Cameron, Gelbach & Miller (2008), *REStat* 90(3) | ★★ | Method | Wild cluster bootstrap for few clusters | Section 3.5, Table S6 |
| Nickell (1981), *Econometrica* 49(6) | ★★ | Method | Bias of FE with lagged dependent variable | Section 5.3 |

## 5. Data sources

World Bank (2026) World Development Indicators; World Bank (2025) historical income classification.

## 6. Changes from the earlier matrix (C25 and scope)

- **Removed (could not be verified, preprint or low-visibility):** Shakoor et al. (2026, Zenodo DOI), Hisam et al. (2026), Tosun (2026, preprint). Shakoor et al. had also been cited for "high accuracy", although they report negative out-of-sample R².
- **Removed (no longer in scope):** Kyrgyzstan and Central Asia block (Talishli & van Houtte 2025; Karymshakov et al. 2016; IMF 2025), and other sources not cited in the paper (MacFeely et al. 2024; Wang & Chen 2022; Bhagavatula 2026; Elistia & Syahzuni 2018; Hernández-Medina et al. 2024; Popa 2012; Kokkinopoulou et al. 2026; Maneejuk & Yamaka 2021; Gumus & Kayhan 2012; Chen et al. 2025 [BDAIA]; Bhardwaj & Thory 2025; Mammen & Paxson 2000; Rabbi 2025; Leimbach et al. 2017).
- **Added:** Bolhuis & Rayner (2020), Chen et al. (2025, *Sustainability*), Cameron et al. (2008).
- **DOIs added and checked:** Dollar & Kraay (2002), Dollar et al. (2016), Lübker et al. (2002), Stevenson & Wolfers (2008), Adams (2004).
- **Corrected use:** Fors Connolly et al. (2026) find a *positive* within-country link; it is now cited as counter-evidence, not as support for a weak link.
