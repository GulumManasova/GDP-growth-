# Can GDP Growth Predict Future Social Development?

Replication package for the article by **Gulum Manasovna Manasova**, **Remudin Reshid Mekuria** and **Hussein Chebsi**
(Ala-Too International University, Bishkek), submitted to *Economies* (MDPI). Revised version R2, December 2026.

The study uses World Bank data for 155 countries over 1991–2024. It tests whether GDP growth predicts the change
over the next three years in ten education, health and labour-market indicators, whether this differs across
World Bank income groups, whether GDP improves out-of-sample forecasts, and whether social indicators in turn
predict growth.

## Repository structure

```
data/      GDP_Social_Development_Dataset.xlsx   compiled WDI panel (155 countries x 34 years)
code/      gdp_social_analysis.py   main analysis: Tables 1-4, 8, Figures 1-3
           common.py                shared preprocessing for the revision scripts
           robustness_revision.py   robustness checks requested in review (wild bootstrap, separate
                                    regressions, no current level, 2000-2024, gross <= 100%, COVID, ...)
           gradient_summary.py      income-gradient summary across specifications (Tables 6-7)
           nickell_check.py         half-panel jackknife check of the Nickell bias (Table S13)
           make_supplement.py       builds paper/supplement_tables.tex (Tables S1-S13)
output/    results.xlsx, revision_results.xlsx, gradient_summary.xlsx, nickell_check.xlsx, fig1-fig3 (.png, .jpg)
paper/     economies_manuscript.tex/.pdf (MDPI template), supplementary_materials.tex/.pdf, figures/
docs/      Literature_Matrix_R1 (.md/.pdf), Response_to_comments_R1 and _R2 (.md/.pdf)
```

## How to run

Python 3.11 or newer.

```bash
pip install -r requirements.txt
python code/gdp_social_analysis.py      # ~2 min
python code/robustness_revision.py      # ~10 min (bootstrap replications)
python code/gradient_summary.py         # ~1 min
python code/nickell_check.py            # ~10 min (199 bootstrap replications)
python code/make_supplement.py          # writes paper/supplement_tables.tex
```

Run all commands from the repository root. Random seeds are fixed (42; 20261221 for the jackknife bootstrap), so results are reproducible.
To compile the paper, upload the `paper/` folder to Overleaf (main file `economies_manuscript.tex`).

## Data

All series come from the World Bank World Development Indicators (accessed 15 November 2026), including ILO
modelled labour-market estimates, UNESCO enrolment data and UN WPP life expectancy. Income groups are the World
Bank classification in 2000. Main preprocessing choices:

- GDP growth winsorised at the 1st/99th percentiles; inflation transformed with a signed logarithm.
- **Education sample:** countries with at least 20 of 34 annual observations of each of the three gross
  enrolment ratios (94 countries). A looser rule (>= 16) and the coverage flag stored in the Excel file are
  reported as robustness checks (Table S12).
- The code allows interpolation of interior gaps of at most two years, but the dataset has no such gaps, so no
  value is interpolated.

## Main results

- Growth predicts the three-year change in 6 of 10 indicators (5% level, clustered and wild-bootstrap inference).
- The labour-market associations are concentrated in high-income countries; in low-income countries they are
  close to zero in all specifications.
- Out of sample, models rarely beat a "no change" forecast; small gains appear only one year ahead outside the
  COVID-19 years.
- Over three years, no education, health or participation indicator predicts future growth.

## Citation

Manasova, G.M.; Mekuria, R.R.; Chebsi, H. Can GDP Growth Predict Future Social Development? Submitted to *Economies*, 2026.
Archived at Zenodo: [https://doi.org/10.5281/zenodo.25463350](https://doi.org/10.5281/zenodo.25463350) (release v1.2.0).

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25463350.svg)](https://doi.org/10.5281/zenodo.25463350)
