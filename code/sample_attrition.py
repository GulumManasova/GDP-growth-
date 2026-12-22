"""Countries in the dataset but not in the regression samples of Eq. (1) (Table S11).

Checks every education outcome separately, so that a country lost only in one
education regression (Chad, tertiary enrolment) is listed as well.

Run from the repository root:
    python code/sample_attrition.py   ->  output/sample_attrition.xlsx
"""
import pandas as pd

from common import CONTROLS, H_MAIN, growth_pooled, load_data, sample_for

_, reg, _, _ = load_data()
MODELS = [("primary enrolment", "enr_primary"), ("secondary enrolment", "enr_secondary"),
          ("tertiary enrolment", "enr_tertiary"), ("other outcomes", "life_exp")]
rows = []
for label, o in MODELS:
    base = sample_for(reg, o)
    need = {f"d{H_MAIN}_{o}": "3-year lead of the outcome", "growth": "growth", "lngdppc": "log GDP pc",
            **{c: c for c in CONTROLS}}
    _, used = growth_pooled(reg, o)
    for c in sorted(set(base["cc"]) - set(used["cc"])):
        sub = base[base["cc"] == c]
        missing = [name for v, name in need.items() if sub[v].notna().sum() == 0]
        rows.append({"Model": label, "Country": sub["Country"].iloc[0], "cc": c,
                     "Income group": sub["grp2000"].iloc[0],
                     "Reason": ("never observed: " + ", ".join(missing)) if missing
                     else "no year with the outcome lead and all controls observed together"})
sizes = pd.DataFrame([{"Model": m, "Countries in dataset": int(sample_for(reg, o)["cc"].nunique()),
                       "Countries in regression": int(growth_pooled(reg, o)[1]["cc"].nunique())} for m, o in MODELS])
with pd.ExcelWriter("output/sample_attrition.xlsx") as xl:
    pd.DataFrame(rows).to_excel(xl, sheet_name="dropped", index=False)
    sizes.to_excel(xl, sheet_name="sizes", index=False)
print(pd.DataFrame(rows).to_string()); print(sizes.to_string())
