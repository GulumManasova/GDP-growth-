---
title: "Response to the supervisor's comments, round 2"
subtitle: "Can GDP Growth Predict Future Social Development? — revised version R2"
author: "Gulum Manasovna Manasova"
date: "21 December 2026"
geometry: margin=2cm
fontsize: 10pt
---

Dear Dr. Mekuria,

Thank you for the second review and for checking the arithmetic in both documents. I have addressed all comments on
the manuscript (C1–C18) and on the Supplementary Materials (C1–C6). Each comment is followed below by the change
made and where to find it. One new analysis was added (Table S13, `code/nickell_check.py`); all other changes are
in the text or in the presentation of existing results.

Hussein Chebsi, who supervised the work weekly, has been added as the third author in both documents, and his role
is listed in the Author Contributions.

## Summary of the main changes

1. **The two headline statements now match the evidence (C1, C16).** The abstract gives the high-income
   unemployment coefficient as a range (0.21 to 0.37, depending on the specification) instead of 0.29. The closing
   statement about the poorest countries is limited to the labour market, and the conclusions now say that
   education runs the other way.
2. **The education finding is part of the discussion and the conclusions (C10, C11, C15).** Once gross ratios above
   100% are removed, growth predicts primary and secondary enrolment most strongly in low-income countries.
3. **The Nickell bias is quantified (C14).** A half-panel jackknife changes the high-income unemployment
   coefficients by less than 1% (new Table S13).
4. **Every forecasting claim can now be checked in Table S10 (C12, C13; Supplement C3, C4).** The table has raw
   Diebold–Mariano p-values, the DM statistic and the best model on the test set.

## Comments on the manuscript

**C1 [Major] (abstract, 0.29).** Changed to "a fall in unemployment of 0.21 to 0.37 points over three years,
depending on the specification". The same range, with "0.29 in the baseline", is now used in RQ2 of the
Conclusions.

**C2 [Minor] (abstract, education).** Added: "the education results are sensitive to the use of gross enrolment
ratios, which often exceed 100%". The restricted-sample coefficient is not quoted in the abstract.

**C3–C6, C8, C9.** No change needed. Thank you.

**C7 (measured change versus workers unaffected).** The distinction now also appears in RQ2 of the Conclusions:
growth does not predict *measured* labour-market change in low-income countries, which does not mean that it
leaves workers unaffected.

**C10 [Major] (education finding hidden in robustness).** Section 5.1 now states that, once gross ratios above
100% are excluded, growth predicts primary and secondary enrolment most strongly in low-income countries (0.232
and 0.140, both p < 0.01; Table S9), the reverse of the labour-market pattern. The Conclusions are consistent with
this (see C15, C16).

**C11 [Minor] ("partly reflects the measure").** Changed to "largely reflects the measure" (Section 4.3).
"Entirely" was not used because the pooled coefficient is significant only at the 10% level.

**C12 [Minor] (Table 8, worse after correction).** New row in Table 8: "after Benjamini–Hochberg correction" under
"significantly worse", with 4 of 4 cases (all test years) and 4 of 5 (excluding 2020–2021). Section 4.4 now says
that all four cases remain significant after the correction (adjusted p between 0.013 and 0.041).

**C13 [Minor] (neural network best in 6 of 18).** Table S10 has a new column "Best on test" (lowest test RMSE
among the four models with GDP features). It contains MLP in exactly 6 of 18 cases. Section 4.4 now refers to
this column.

**C14 [Major] (Nickell bias).** Point 2 of the Limitations now explains that, with a three-year difference and
overlapping windows, the effective time dimension is shorter than 30 years. The bias is then estimated with the
half-panel jackknife of Dhaene and Jochmans (2015): the model is estimated on forecast origins 1991–2005 and
2006–2021 and combined as 2β − (β₁ + β₂)/2, with standard errors from 199 country bootstrap replications (new
Table S13).

- *Unemployment.* The high-income coefficients change by less than 1% (total unemployment: −0.289 to −0.291).
- *Participation.* The high-income coefficients change by at most about 10%.
- *Difference between high- and low-income countries.* It remains significant at the 1% level for all three
  unemployment rates and for male and total participation, and at 5% for female participation.
- *Education.* The coefficients move more, but they are imprecise in both versions.

The reference to Dhaene and Jochmans (2015) has been added.

**C15 [Minor] (RQ1 qualification).** Added to RQ1: the null result for primary enrolment is largely a feature of
the gross ratio; once ratios above 100% are excluded, primary enrolment is significant at the 10% level, and at the
1% level in low-income countries.

**C16 [Major] ("weakest predictor in the poorest countries").** The sentence now reads "growth is the weakest
predictor of measured labour-market change". It is followed by "Education runs the other way": secondary enrolment
responds more strongly in low-income countries than in any other group (0.210, p < 0.01), and so does primary
enrolment once gross ratios above 100% are excluded (0.232). The last sentence of the abstract is limited in the
same way ("a weak one for labour markets in the poorest countries"). RQ2 also no longer says that no indicator
responds more strongly in poorer countries without qualification. It now says that this holds in the full sample,
but secondary enrolment does respond more strongly in poorer countries once gross ratios above 100% are excluded
(Table S9).

**C17 [Editorial].** No change needed.

**C18 [Minor] (APC and venue).** Thank you for the information on the article processing charge and on Review of
Development Economics and Empirical Economics. I will discuss the choice of journal with you before submission.
Neither manuscript has been changed for this.

## Comments on the Supplementary Materials

**C1 [Minor] (versions).** The introductory note now gives the repository release and the package versions
(Python 3.13, pandas 3.0.5, numpy 2.5.3, statsmodels 0.15.0, scikit-learn 1.9.1, scipy 1.18.1, matplotlib 3.11.2).
After this revision the code will be released as v1.2.0 with a new Zenodo DOI, and the release number and DOI will
be updated in the Supplement and in the Data Availability Statement.

**C2 [Minor] (S5 ratios).** Note added to Table S5: differences and ratios are computed from unrounded
coefficients, so they can differ slightly from values computed from the rounded coefficients shown.

**C3 [Major] (raw DM p-values).** Table S10 now reports the DM statistic (a negative value means the model is less
accurate than "no change"), the raw two-sided p-value and the BH-adjusted p-value. The "one significant case" in
the text (female LFP, h = 1, raw p = 0.038) can now be checked directly.

**C4 [Minor] (best model on the test set).** See C13: new column "Best on test"; the column of the selected model
is now labelled "Selected".

**C5, C6.** No change needed. Thank you.

## Files

- Manuscript: `paper/economies_manuscript.tex` / `.pdf`
- Supplementary Materials: `paper/supplementary_materials.tex`, `paper/supplement_tables.tex` / `.pdf`
  (Tables S1–S13)
- New code: `code/nickell_check.py` (output: `output/nickell_check.xlsx`). Updated: `code/make_supplement.py`.

Sincerely,
Gulum Manasovna Manasova
