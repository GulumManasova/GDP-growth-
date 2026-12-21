---
title: "Response to the supervisor's comments, round 3"
subtitle: "Can GDP Growth Predict Future Social Development? — final version before submission"
author: "Gulum Manasovna Manasova"
date: "21 December 2026"
geometry: margin=2cm
fontsize: 10pt
---

Dear Dr. Mekuria,

Thank you for checking the revision. All three fixes are made, and the manuscript has been prepared for Social Indicators Research.

## 1. Table 6 and RQ2 (manuscript C5)

Table 6 has a sixth column, "Gross ratios ≤100%", filled for the three education rows. Secondary enrolment is marked as significantly stronger in poorer countries (▽). Primary and tertiary enrolment show no significant difference, and the other indicators are marked n.a.

The note now says that no indicator is stronger in poorer countries in the first five specifications, which use the full sample. It also says that, in the restricted education sample, secondary enrolment is stronger in poorer countries (Table S9).

The text in Section 4.3 is amended in the same way, so the table, the text and RQ2 now agree.

## 2. Diebold–Mariano test of the GDP features (manuscript C8, supplement C4)

Table S10 already had 12 columns, so the test is reported in a new Table S14. For each indicator, horizon and test sample, Table S14 gives:

- the RMSE of the selected model with and without the GDP features;
- the DM statistic (positive means the GDP features improve the forecast);
- the raw and the Benjamini–Hochberg-adjusted p-values.

The counts match Table 8:

- **All test years.** The GDP features improve the forecast in 4 cases, 2 of them after correction (secondary enrolment and life expectancy at h = 5), and make it worse in 2 cases.
- **Excluding 2020–2021.** The GDP features improve the forecast in 6 cases, 3 of them after correction, and make it worse in 1 case.

Section 4.4 now names the two cases where GDP makes the forecast worse: tertiary enrolment and unemployment at h = 3, the latter also after correction. It also refers to Table S14, and the note to Table S10 points there too.

## 3. Eq. (1) without the remittance control (manuscript C4, supplement C6)

The new script is `code/no_remit_check.py`, and the results are in the new Table S15.

**Which countries re-enter.** Only three of the nine countries in Table S11 re-enter: Bahrain, Singapore and the United Arab Emirates. They lack only remittance data. The other six also lack inflation data throughout. The labour-market and health models therefore use 151 countries instead of 148, including all 29 high-income countries.

**What holds.**

- The income gradient remains significant (p < 0.05) for all six labour-market indicators.
- The high- minus low-income difference for total unemployment remains significant at the 1% level (−0.166, p = 0.004).
- The high-income unemployment coefficient remains significant but is smaller: −0.186 (p = 0.001), against −0.289 in the baseline.

**Where the smaller coefficient comes from.** On the 148 baseline countries, the model without the control gives −0.197. Dropping Bahrain, Singapore or the United Arab Emirates one at a time leaves the coefficient between −0.186 and −0.192. The reduction therefore reflects the omitted control and the additional country-years, not the three countries. Section 4.3 says this in one sentence.

**Consequences for the rest of the paper.** The check is added as a sixth row of Table 7. To keep the paper consistent, the range of the high-income unemployment coefficient is widened from "0.21 to 0.37" to "0.19 to 0.37" in three places: the abstract, Section 4.3 and RQ2 of the Conclusions. The baseline value of 0.29 is still given in RQ2.

## 4. Journal: Social Indicators Research

The manuscript has been reformatted with the Springer Nature LaTeX template to meet the journal's guidelines:

- double-anonymous manuscript and a separate title page with the declarations;
- abstract of 222 words with GDP defined at first use, and six keywords;
- about 8,800 words including references, within the limit of 5,000 to 10,000;
- APA 7 references;
- figures as EPS files without titles inside the images;
- the supplement as Online Resource 1 (ESM_1.pdf), anonymised.

In the cover letter, RQ3 is presented as a test of whether a widely used indicator carries predictive information beyond the social indicators' own history, rather than as a machine-learning exercise. The letter also stresses the attention the paper pays to how the indicators are measured.

Sincerely,
Gulum Manasovna Manasova
