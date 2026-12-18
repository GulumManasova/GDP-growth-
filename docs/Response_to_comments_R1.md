---
title: "Response to the supervisor's comments (C1–C25)"
subtitle: "Can GDP Growth Predict Future Social Development? — revised version R1"
author: "Gulum Manasovna Manasova"
date: "19 December 2026"
geometry: margin=2cm
fontsize: 10pt
---

Dear Dr. Mekuria,

Thank you for the detailed review. I have addressed all 25 comments. The new analyses are in the replication code
(`code/robustness_revision.py`, `code/gradient_summary.py`) and in the new Supplementary Materials (Tables S1–S12).
Below, each comment is followed by the change made and its location in the revised manuscript.

## Summary of the main changes

1. **The "twelvefold" headline has been removed (C13, C22).** The high/low ratio is 12, but its 95% bootstrap
   interval is [−43; 82] because the low-income coefficient is close to zero. The paper now reports the
   *difference* between the high- and low-income coefficients, which is significant at the 1% level in all five
   specifications (new Tables 6 and 7). The conclusion "the labour-market association is concentrated in richer
   countries" holds in every specification; the low-income coefficient lies between −0.026 and +0.005.
2. **RQ1 is now "6 of 10" instead of "7 of 10" (C9).** With wild cluster bootstrap p-values, female LFP is no longer
   significant at 5% (p = 0.052).
3. **RQ3 has been qualified (C10).** Excluding the COVID-19 target years, the models beat "no change" after the BH
   correction in three cases (unemployment and female LFP one year ahead, life expectancy three years ahead). The
   conclusion is now "mostly no" instead of "no".
4. **RQ4 is stated for all indicators and limited to the short run (C3, C23).**
5. **The education sample is now defined by an explicit rule (C4):** at least 20 of 34 annual observations of
   each enrolment ratio (94 countries). The coverage flag in the original Excel file had no documented rule. The
   education results are almost unchanged, and alternative definitions are reported in Table S12.
6. **References (C25):** three sources that could not be verified were removed and replaced with verified
   peer-reviewed or institutional sources, and missing DOIs were added.

## Point-by-point responses

| No. | Comment (short) | Response and change | Location |
|---|---|---|---|
| C1 | Causal wording in the abstract; qualify "education does not predict growth" | The abstract now says "is followed by a 0.29-point larger fall in unemployment", and "over a three-year horizon" is added. Causal wording ("effect", "reduces") has been replaced by "association" throughout. | Abstract; Sections 3.5, 4 |
| C2 | Literature review repeats Section 1.1 | Section 1.1 has been shortened to two paragraphs without detailed citations, which are now given only in Section 2. | Section 1.1 |
| C3 | RQ4 covers all indicators, the conclusion only education | RQ4 now states that education is the main interest (Bils and Klenow 2000), and the conclusion is reported for all indicators: none except unemployment survives the BH correction. | Sections 1.2, 4.5, 6 |
| C4 | Sample sizes 97/155 vs 95/148; define "sufficient coverage" | Sufficient coverage is now defined as ≥20 of 34 annual observations of each ratio (94 countries); a looser rule (≥16, 113 countries) and the original flag (97) are shown in Table S12. The text explains that countries drop out of the regressions because remittance or inflation data are missing throughout; the countries are listed in Table S11. | Section 3.1; Tables S11, S12 |
| C5 (major) | Gross ratios > 100%; possible explanation of the primary null | A new paragraph in Section 3.1 explains the problem. Robustness check: in country-years with gross ratios ≤ 100% at t and t+3, the primary coefficient rises to 0.090 (p < 0.1) and to 0.232 (p < 0.01) in low-income countries. Net enrolment and completion rates lack sufficient coverage in the dataset and are named as a limitation and for future work. | Sections 3.1, 4.3, 5.3; Table S9 |
| C6 | 1991–1999 precede the classification year | Re-estimated for forecast origins 2000–2024. All conclusions hold; secondary enrolment becomes significant only at 10% (p = 0.053). | Sections 3.2, 4.3; Tables 5, 6, 7, S8 |
| C7 | Report the number of interpolated values | No value is interpolated: the dataset has no interior gaps of ≤ 2 years (all gaps are longer). The text now says so, and all estimates use observed values only. | Section 3.3 |
| C8 (major) | Only the growth slope varies by group | Eq. (1) is now also estimated separately in each group (all coefficients and fixed effects group-specific). The income gradient holds (high-income unemployment −0.370, low-income −0.008). | Sections 3.5, 4.3; Tables 6, 7, S3 |
| C9 | Few clusters in groups; wild bootstrap | Wild cluster restricted bootstrap p-values (Rademacher, 999 replications; Cameron et al. 2008) are reported for all group and pooled coefficients. All conclusions hold except female LFP (p = 0.052), which changes RQ1 to 6 of 10. | Sections 3.5, 4.2, 4.3; Table 5, S6 |
| C10 | COVID in the test period | All forecast results are now also reported excluding target years 2020–2021 (new column in Table 8; Table S10). Three cases beat "no change" after BH, so the conclusion now reads "mostly no". | Sections 3.6, 4.4, 5.1, 6; Table 8 |
| C11 | Pseudo-out-of-sample on revised data | A sentence on this has been added to Section 3.6, to the note of Table 8 and to the Limitations. | Sections 3.6, 5.3 |
| C12 | Units of the quadratic column; within-group numbers | The note of Table 3 now explains the quadratic coefficient (unscaled, outcome units per squared log point; its sign gives the curvature). The within-group gradients are in Table S1. | Table 3; Table S1 |
| C13 (major) | Headline depends on the current level; ratio CI | Group coefficients without the current level are in Table S4 and summarised in Table 7. The ratio and its bootstrap CI are in Table S5 and discussed in Section 4.3. The "twelvefold" wording has been removed everywhere, and the difference is reported instead. | Sections 4.2, 4.3; Tables 7, S4, S5 |
| C14 | "Effect" is causal; add SEs | Table and figure titles now say "Association"; Table 4 shows standard errors below the coefficients; the figures were regenerated with the new titles. | Table 4; Figures 1–3 |
| C15 (major) | Life expectancy from interpolated WPP estimates | This measurement explanation is now stated in Section 3.1, in Section 4.2 (where the null result is reported) and in the Discussion. | Sections 3.1, 4.2, 5.1 |
| C16 | Report the time-varying coefficients | Reported in Table S7 and summarised in Tables 6 and 7. | Table S7 |
| C17 | RMSE by indicator and horizon | Table S10 gives the RMSE of the selected model, of each naive benchmark and of the model without GDP, for both test samples. | Table S10 |
| C18 | Reverse-direction test is a screening exercise | Described as exploratory screening in Section 3.7, Section 4.5 and the caption of Figure 3. | Sections 3.7, 4.5; Figure 3 |
| C19 | Which historical mean; DM test | Both benchmarks are now defined and tested: random forest vs global mean RMSE 3.35 vs 3.49 (DM p = 0.18, not significant); vs country mean 3.35 vs 3.86 (p = 0.030). | Sections 3.7, 4.5 |
| C20 | Move the ILO-modelled caveat earlier | It now appears in Section 3.1 (data) and in a dedicated paragraph directly after Table 4, as a central caveat for the income gradient. | Sections 3.1, 4.2 |
| C21 | Policy recommendation goes beyond the data | Section 5.2 and the last paragraph of Section 6 have been rewritten as implications consistent with the literature (Ball et al. 2019; Klasen 2019; Ranis et al. 2000; Beri et al. 2025), and say explicitly that no policies are tested. | Sections 5.2, 6 |
| C22 (major) | The specification choice matters for unemployment | The no-level results by group are in Table S4 and in the main text (Table 7). Limitations now say that the unemployment coefficients shrink by up to 70%, while the income gradient survives in every specification. | Sections 4.3, 5.3; Table 7 |
| C23 (major) | Three-year horizon cannot capture long-run schooling effects | "In the short run" and the three-year horizon are now stated in the abstract, RQ4, Section 3.7, Section 4.5, the Limitations and the Conclusions. | Abstract; Sections 1.2, 3.7, 4.5, 5.3, 6 |
| C24 | Check the URL; archive with a DOI | The URL https://github.com/GulumManasova/GDP-growth- works (the trailing hyphen is part of the repository name). The repository now contains the data, code, outputs, paper and supplement. Release v1.1.0 is archived at Zenodo (DOI 10.5281/zenodo.25399938), and the DOI has been added to the Data Availability Statement. | Data Availability Statement |
| C25 | Verify 2026 sources; add DOIs | Removed: Shakoor et al. (2026, Zenodo DOI, could not be verified, and its result had been misrepresented), Hisam et al. (2026, could not be verified) and Tosun (2026, preprint). Verified and kept: Semenyuk and Kofliuk (2026), O'Connor (2026), Fors Connolly et al. (2026, now cited correctly as evidence of a *positive* within-country link). Added: Bolhuis and Rayner (2020), Chen et al. (2025, *Sustainability*) and Cameron et al. (2008). DOIs added for Dollar and Kraay (2002), Dollar et al. (2016), Lübker et al. (2002), Stevenson and Wolfers (2008) and Adams (2004). | References; Sections 1.2, 2.2, 2.4 |

## Other changes

- Hussein Chebsi has been removed from the author list and from the author contributions.
- All numbers in the text and tables were regenerated by the code after the change of education sample.
- The Literature Matrix has been updated to match the paper (Kyrgyzstan and Central Asia focus removed).

Sincerely,
Gulum Manasovna Manasova
