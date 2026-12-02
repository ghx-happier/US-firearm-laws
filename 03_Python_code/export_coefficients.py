# -*- coding: utf-8 -*-
"""
Export machine-readable regression coefficients used by fig4.py and fig5.py.

The point estimates reproduce the reghdfe regressions in 02_Stata_code/do.do
(two-way state + year fixed effects, same controls).  Significance stars use
HC1 heteroskedasticity-robust standard errors, matching do.do's `vce(r)`
(which is Stata's `vce(robust)`, not cluster-robust).

Input : 01-data/data.dta
Output: 01-data/figure_coefficients.csv
        columns: panel, outcome, variable, coef, stars

Run this BEFORE fig4.py / fig5.py.  If the CSV is absent, those two scripts
fall back to their embedded coefficients (full backwards compatibility).
"""

from pathlib import Path
import math
import numpy as np
import pandas as pd

BASE = Path(__file__).resolve().parent
DATA = BASE.parent / "01-data" / "data.dta"
OUT = BASE.parent / "01-data" / "figure_coefficients.csv"

CTRL = ["poverty_rate", "unemp_rate", "pop_density", "pct_black", "lnincome"]
Y_VARS = [
    "lndeaths_total", "lndeaths_male", "lndeaths_female",
    "ln_age_0_17", "ln_age_18_24", "ln_age_25_44", "ln_age_45_64", "ln_age_65_plus",
    "ln_race_white", "ln_race_black", "ln_race_aian", "ln_race_asian_pi",
    "ln_deaths_unintentional", "ln_deaths_suicide", "ln_deaths_homicide",
    "ln_deaths_undetermined", "ln_deaths_legal_intervention", "ln_deaths_terrorism",
]

PANELS = {
    # fig4 Panel A: 20 legal subcategories (all entered jointly)
    "legal_subcat": [
        "stock_permit_purch", "stock_bg_checks", "stock_sales_restr", "stock_trafficking",
        "stock_min_age", "stock_prohib_poss", "stock_safety_training", "stock_wait_period",
        "stock_dealer_lic", "stock_child_access", "stock_dv_removal", "stock_college",
        "stock_open_carry", "stock_ccw", "stock_castle", "stock_k12",
        "stock_untraceable", "stock_lost_stolen_rpt", "stock_registration", "stock_preemption",
    ],
    # fig4 Panel B: firearm types
    "gun_type": ["stock_hl_handgun", "stock_hl_both", "stock_hl_longgun"],
    # fig4 Panel C: policy attributes
    "policy_attr": ["stock_eff_permissive", "stock_eff_restrictive"],
    # fig5 Panel A: legal-category interactions (centred main effects + pairwise terms)
    "policy_cat_inter": [
        "c_acc", "c_car", "c_tra", "inter_acc_car", "inter_acc_tra", "inter_car_tra",
    ],
    # fig5 Panel B: gun-type interactions
    "gun_type_inter": [
        "stock_hl_handgun_c", "stock_hl_both_c", "stock_hl_longgun_c",
        "hg_both_c", "hg_long_c", "both_long_c",
    ],
    # fig5 Panel C: policy-effect interaction
    "policy_eff_inter": ["c_perm", "c_res", "inter_perm_res"],
}


def _demean(s, state, year):
    s = s.astype(float)
    return s - s.groupby(state).transform("mean") - s.groupby(year).transform("mean") + s.mean()


def twfe(data, y_col, x_cols):
    """Two-way FE point estimates + HC1 heteroskedasticity-robust SE and p-values.

    do.do uses `vce(r)` = Stata's `vce(robust)` (HC1), NOT cluster-robust.
    Using HC1 here reproduces both the coefficients and the significance stars
    of the original reghdfe regressions.
    """
    d = data[[y_col] + x_cols + CTRL + ["state_code", "year"]].dropna().copy()
    state, year = d["state_code"], d["year"]
    Y = _demean(d[y_col], state, year).values
    X = np.column_stack([_demean(d[c], state, year).values for c in x_cols] +
                        [_demean(d[c], state, year).values for c in CTRL])
    N, K = X.shape
    XtX_inv = np.linalg.inv(X.T @ X)
    b = XtX_inv @ (X.T @ Y)
    u = Y - X @ b

    # HC1 heteroskedasticity-robust variance (matches Stata vce(robust)).
    # reghdfe subtracts the absorbed fixed-effect degrees of freedom from the
    # finite-sample correction; include them so the significance stars match.
    meat = (X * u[:, None]).T @ (X * u[:, None])
    fe_dof = (state.nunique() - 1) + (year.nunique() - 1)
    V = (XtX_inv @ meat @ XtX_inv) * (N / (N - K - fe_dof))
    se = np.sqrt(np.diag(V))

    # Two-sided p from normal approximation (N~1300, t vs normal is negligible)
    z = np.abs(b / np.where(se > 0, se, np.inf))
    p = np.array([math.erfc(zz / math.sqrt(2.0)) for zz in z])
    return b[:len(x_cols)], se[:len(x_cols)], p[:len(x_cols)]


def main():
    if not DATA.exists():
        raise SystemExit(f"Input not found: {DATA}")
    df = pd.read_stata(DATA)
    rows = []
    for panel, vars_ in PANELS.items():
        for y in Y_VARS:
            b, se, p = twfe(df, y, vars_)
            for v, coef, pv in zip(vars_, b, p):
                stars = 3 if pv < 0.01 else 2 if pv < 0.05 else 1 if pv < 0.10 else 0
                rows.append({"panel": panel, "outcome": y, "variable": v,
                             "coef": round(float(coef), 6), "stars": int(stars)})
    out = pd.DataFrame(rows)
    out.to_csv(OUT, index=False, encoding="utf-8")
    print(f"Exported {len(out)} coefficient rows -> {OUT}")
    print(out.groupby("panel").size().to_string())


if __name__ == "__main__":
    main()
