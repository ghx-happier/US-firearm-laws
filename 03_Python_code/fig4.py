# -*- coding: utf-8 -*-
"""
Figure 4 | Heatmaps of heterogeneous policy effects across 18 mortality outcomes:
(a) 20 legal subcategories; (b) firearm types; (c) policy attributes.
Coefficients and significance are hard-coded from the Stata regressions (do.do).
Only significance stars are shown; cell colours encode the coefficient sign.

Input   : none (coefficients embedded below, sourced from do.do regressions)
Output  : figures/fig4_heterogeneous_effects.tif
Requirements: matplotlib, numpy, pillow
"""


import os
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image

BASE = Path(__file__).resolve().parent
OUTDIR = BASE.parent / "figures"
OUTDIR.mkdir(exist_ok=True)

# ==================== Fonts and sizes ====================
FONT_FAMILY_EN = ["Times New Roman"]
FONT_SIZE = 24
CELL_FONTSIZE = FONT_SIZE

# ==================== Columns: 18 mortality outcomes ====================
COLUMNS = [
    ("lndeaths_total", "Total", "Total"),
    ("lndeaths_male", "Male", "Sex"),
    ("lndeaths_female", "Female", "Sex"),

    ("ln_age_0_17", "Age 0–17", "Age"),
    ("ln_age_18_24", "Age 18–24", "Age"),
    ("ln_age_25_44", "Age 25–44", "Age"),
    ("ln_age_45_64", "Age 45–64", "Age"),
    ("ln_age_65_plus", "Age 65+", "Age"),

    ("ln_race_white", "White", "Race"),
    ("ln_race_black", "Black", "Race"),
    ("ln_race_aian", "AIAN", "Race"),
    ("ln_race_asian_pi", "API", "Race"),

    ("ln_deaths_unintentional", "Unintent.", "Cause"),
    ("ln_deaths_suicide", "Suicide", "Cause"),
    ("ln_deaths_homicide", "Homicide", "Cause"),
    ("ln_deaths_undetermined", "Undetermined", "Cause"),
    ("ln_deaths_legal_intervention", "Legal Interv.", "Cause"),
    ("ln_deaths_terrorism", "Terrorism", "Cause"),
]

# ==================== Panel A: legal subcategories ====================
POLICY_GROUPS = [
    ("Access", "Access", ["stock_permit_purch", "stock_bg_checks", "stock_sales_restr", "stock_trafficking",
      "stock_min_age", "stock_prohib_poss", "stock_safety_training", "stock_wait_period", "stock_dealer_lic"]),
    ("Carry & Storage", "Carry & Storage", ["stock_child_access", "stock_dv_removal", "stock_college", "stock_open_carry",
      "stock_ccw", "stock_castle", "stock_k12"]),
    ("Info & Tracing", "Information & Tracing", ["stock_untraceable", "stock_lost_stolen_rpt", "stock_registration", "stock_preemption"]),
]
POLICY_LABELS = {
    "stock_bg_checks": "BG Checks", "stock_castle": "Castle",
    "stock_ccw": "CCW", "stock_child_access": "CAP",
    "stock_college": "College", "stock_dealer_lic": "Dealer Lic.",
    "stock_dv_removal": "DV Removal", "stock_k12": "K-12",
    "stock_lost_stolen_rpt": "Lost/Stolen Rpt.", "stock_min_age": "Min Age",
    "stock_open_carry": "Open Carry", "stock_permit_purch": "Permit",
    "stock_preemption": "Preemption", "stock_prohib_poss": "Prohibited",
    "stock_registration": "Registration", "stock_safety_training": "Training",
    "stock_sales_restr": "Sales Restr.", "stock_trafficking": "Trafficking",
    "stock_untraceable": "Untraceable", "stock_wait_period": "Wait Period",
}
DATA_POL = {
    "stock_bg_checks": {"lndeaths_total": (0.009, 1), "lndeaths_male": (0.009, 1), "lndeaths_female": (0.017, 0),
                        "ln_age_0_17": (0.021, 1), "ln_age_18_24": (0.043, 3), "ln_age_25_44": (0.005, 0),
                        "ln_age_45_64": (-0.009, 0), "ln_age_65_plus": (0.027, 2), "ln_race_white": (0.011, 0),
                        "ln_race_black": (0.080, 3), "ln_race_aian": (0.049, 1), "ln_race_asian_pi": (0.100, 3),
                        "ln_deaths_unintentional": (-0.023, 0), "ln_deaths_suicide": (0.005, 0),
                        "ln_deaths_homicide": (0.022, 0), "ln_deaths_undetermined": (0.063, 0),
                        "ln_deaths_legal_intervention": (0.142, 3), "ln_deaths_terrorism": (-0.003, 0)},
    "stock_castle": {"lndeaths_total": (0.046, 3), "lndeaths_male": (0.044, 3), "lndeaths_female": (0.078, 1),
                     "ln_age_0_17": (0.055, 2), "ln_age_18_24": (0.140, 3), "ln_age_25_44": (0.040, 2),
                     "ln_age_45_64": (0.034, 1), "ln_age_65_plus": (0.067, 3), "ln_race_white": (0.047, 3),
                     "ln_race_black": (0.040, 0), "ln_race_aian": (-0.075, 0), "ln_race_asian_pi": (0.198, 3),
                     "ln_deaths_unintentional": (0.112, 2), "ln_deaths_suicide": (0.035, 3),
                     "ln_deaths_homicide": (0.135, 3), "ln_deaths_undetermined": (0.002, 0),
                     "ln_deaths_legal_intervention": (0.013, 0), "ln_deaths_terrorism": (-0.001, 0)},
    "stock_ccw": {"lndeaths_total": (0.037, 3), "lndeaths_male": (0.037, 3), "lndeaths_female": (0.094, 2),
                  "ln_age_0_17": (0.014, 0), "ln_age_18_24": (0.069, 2), "ln_age_25_44": (0.042, 3),
                  "ln_age_45_64": (0.060, 3), "ln_age_65_plus": (0.022, 0), "ln_race_white": (0.030, 3),
                  "ln_race_black": (0.070, 1), "ln_race_aian": (0.008, 0), "ln_race_asian_pi": (-0.120, 1),
                  "ln_deaths_unintentional": (-0.033, 0), "ln_deaths_suicide": (0.031, 1),
                  "ln_deaths_homicide": (0.100, 2), "ln_deaths_undetermined": (-0.213, 3),
                  "ln_deaths_legal_intervention": (-0.133, 1), "ln_deaths_terrorism": (-0.013, 0)},
    "stock_child_access": {"lndeaths_total": (-0.008, 0), "lndeaths_male": (-0.011, 0), "lndeaths_female": (0.071, 0),
                           "ln_age_0_17": (-0.086, 1), "ln_age_18_24": (0.005, 0), "ln_age_25_44": (0.010, 0),
                           "ln_age_45_64": (-0.012, 0), "ln_age_65_plus": (-0.026, 0), "ln_race_white": (-0.004, 0),
                           "ln_race_black": (0.031, 0), "ln_race_aian": (-0.115, 0), "ln_race_asian_pi": (-0.349, 2),
                           "ln_deaths_unintentional": (-0.165, 0), "ln_deaths_suicide": (-0.036, 0),
                           "ln_deaths_homicide": (0.133, 0), "ln_deaths_undetermined": (-0.313, 3),
                           "ln_deaths_legal_intervention": (0.241, 0), "ln_deaths_terrorism": (0.000, 0)},
    "stock_college": {"lndeaths_total": (-0.036, 3), "lndeaths_male": (-0.034, 3), "lndeaths_female": (-0.099, 3),
                      "ln_age_0_17": (-0.001, 0), "ln_age_18_24": (-0.074, 3), "ln_age_25_44": (-0.038, 3),
                      "ln_age_45_64": (-0.009, 0), "ln_age_65_plus": (-0.075, 3), "ln_race_white": (-0.055, 3),
                      "ln_race_black": (-0.084, 2), "ln_race_aian": (-0.058, 0), "ln_race_asian_pi": (0.045, 0),
                      "ln_deaths_unintentional": (-0.163, 1), "ln_deaths_suicide": (-0.038, 2),
                      "ln_deaths_homicide": (-0.105, 3), "ln_deaths_undetermined": (0.158, 1),
                      "ln_deaths_legal_intervention": (0.069, 0), "ln_deaths_terrorism": (0.016, 0)},
    "stock_dealer_lic": {"lndeaths_total": (0.086, 3), "lndeaths_male": (0.090, 3), "lndeaths_female": (0.098, 1),
                         "ln_age_0_17": (0.155, 3), "ln_age_18_24": (0.165, 3), "ln_age_25_44": (0.095, 3),
                         "ln_age_45_64": (0.053, 2), "ln_age_65_plus": (0.051, 0), "ln_race_white": (0.050, 2),
                         "ln_race_black": (0.025, 0), "ln_race_aian": (-0.164, 3), "ln_race_asian_pi": (0.074, 0),
                         "ln_deaths_unintentional": (0.310, 2), "ln_deaths_suicide": (0.061, 2),
                         "ln_deaths_homicide": (0.184, 3), "ln_deaths_undetermined": (0.195, 0),
                         "ln_deaths_legal_intervention": (0.344, 1), "ln_deaths_terrorism": (-0.010, 0)},
    "stock_dv_removal": {"lndeaths_total": (0.026, 1), "lndeaths_male": (0.033, 2), "lndeaths_female": (-0.065, 0),
                         "ln_age_0_17": (0.074, 2), "ln_age_18_24": (-0.054, 0), "ln_age_25_44": (0.049, 2),
                         "ln_age_45_64": (0.001, 0), "ln_age_65_plus": (-0.001, 0), "ln_race_white": (0.003, 0),
                         "ln_race_black": (0.217, 2), "ln_race_aian": (0.196, 2), "ln_race_asian_pi": (-0.005, 0),
                         "ln_deaths_unintentional": (0.256, 3), "ln_deaths_suicide": (-0.020, 0),
                         "ln_deaths_homicide": (0.199, 3), "ln_deaths_undetermined": (0.084, 0),
                         "ln_deaths_legal_intervention": (-0.088, 0), "ln_deaths_terrorism": (-0.005, 0)},
    "stock_k12": {"lndeaths_total": (0.053, 3), "lndeaths_male": (0.054, 3), "lndeaths_female": (0.124, 0),
                  "ln_age_0_17": (0.099, 2), "ln_age_18_24": (0.120, 2), "ln_age_25_44": (0.047, 1),
                  "ln_age_45_64": (0.039, 0), "ln_age_65_plus": (0.057, 0), "ln_race_white": (0.027, 0),
                  "ln_race_black": (-0.041, 0), "ln_race_aian": (0.307, 2), "ln_race_asian_pi": (0.010, 0),
                  "ln_deaths_unintentional": (-0.117, 0), "ln_deaths_suicide": (0.028, 0),
                  "ln_deaths_homicide": (0.377, 3), "ln_deaths_undetermined": (0.279, 2),
                  "ln_deaths_legal_intervention": (0.280, 1), "ln_deaths_terrorism": (0.057, 0)},
    "stock_lost_stolen_rpt": {"lndeaths_total": (-0.031, 3), "lndeaths_male": (-0.026, 2),
                              "lndeaths_female": (-0.029, 0), "ln_age_0_17": (-0.005, 0), "ln_age_18_24": (0.030, 0),
                              "ln_age_25_44": (-0.032, 2), "ln_age_45_64": (-0.046, 3), "ln_age_65_plus": (-0.022, 0),
                              "ln_race_white": (-0.049, 3), "ln_race_black": (-0.010, 0), "ln_race_aian": (-0.114, 3),
                              "ln_race_asian_pi": (-0.018, 0), "ln_deaths_unintentional": (-0.023, 0),
                              "ln_deaths_suicide": (-0.042, 3), "ln_deaths_homicide": (-0.016, 0),
                              "ln_deaths_undetermined": (-0.120, 0), "ln_deaths_legal_intervention": (-0.145, 0),
                              "ln_deaths_terrorism": (0.002, 0)},
    "stock_min_age": {"lndeaths_total": (0.007, 0), "lndeaths_male": (0.011, 0), "lndeaths_female": (0.051, 0),
                      "ln_age_0_17": (-0.033, 0), "ln_age_18_24": (0.023, 0), "ln_age_25_44": (-0.015, 0),
                      "ln_age_45_64": (-0.047, 3), "ln_age_65_plus": (0.124, 3), "ln_race_white": (0.005, 0),
                      "ln_race_black": (-0.084, 2), "ln_race_aian": (-0.192, 3), "ln_race_asian_pi": (-0.196, 3),
                      "ln_deaths_unintentional": (0.116, 1), "ln_deaths_suicide": (0.007, 0),
                      "ln_deaths_homicide": (0.097, 0), "ln_deaths_undetermined": (0.015, 0),
                      "ln_deaths_legal_intervention": (-0.055, 0), "ln_deaths_terrorism": (-0.007, 0)},
    "stock_open_carry": {"lndeaths_total": (-0.012, 0), "lndeaths_male": (-0.008, 0), "lndeaths_female": (0.014, 0),
                         "ln_age_0_17": (-0.129, 3), "ln_age_18_24": (-0.097, 2), "ln_age_25_44": (-0.009, 0),
                         "ln_age_45_64": (0.027, 0), "ln_age_65_plus": (0.071, 1), "ln_race_white": (-0.022, 0),
                         "ln_race_black": (-0.133, 2), "ln_race_aian": (0.010, 0), "ln_race_asian_pi": (-0.520, 3),
                         "ln_deaths_unintentional": (0.046, 0), "ln_deaths_suicide": (0.003, 0),
                         "ln_deaths_homicide": (-0.046, 0), "ln_deaths_undetermined": (-0.288, 2),
                         "ln_deaths_legal_intervention": (-0.165, 0), "ln_deaths_terrorism": (-0.004, 0)},
    "stock_permit_purch": {"lndeaths_total": (-0.070, 3), "lndeaths_male": (-0.068, 3), "lndeaths_female": (-0.092, 0),
                           "ln_age_0_17": (-0.157, 3), "ln_age_18_24": (-0.103, 1), "ln_age_25_44": (-0.068, 2),
                           "ln_age_45_64": (-0.024, 0), "ln_age_65_plus": (-0.064, 0), "ln_race_white": (-0.072, 2),
                           "ln_race_black": (-0.154, 2), "ln_race_aian": (-0.234, 2), "ln_race_asian_pi": (0.060, 0),
                           "ln_deaths_unintentional": (0.180, 0), "ln_deaths_suicide": (0.002, 0),
                           "ln_deaths_homicide": (-0.215, 3), "ln_deaths_undetermined": (0.041, 0),
                           "ln_deaths_legal_intervention": (0.534, 3), "ln_deaths_terrorism": (-0.007, 0)},
    "stock_preemption": {"lndeaths_total": (0.005, 0), "lndeaths_male": (0.014, 0), "lndeaths_female": (-0.150, 3),
                         "ln_age_0_17": (0.074, 3), "ln_age_18_24": (0.033, 0), "ln_age_25_44": (-0.008, 0),
                         "ln_age_45_64": (-0.002, 0), "ln_age_65_plus": (-0.057, 2), "ln_race_white": (0.008, 0),
                         "ln_race_black": (0.085, 1), "ln_race_aian": (-0.100, 2), "ln_race_asian_pi": (0.157, 2),
                         "ln_deaths_unintentional": (0.164, 2), "ln_deaths_suicide": (0.001, 0),
                         "ln_deaths_homicide": (-0.115, 2), "ln_deaths_undetermined": (0.178, 2),
                         "ln_deaths_legal_intervention": (0.289, 3), "ln_deaths_terrorism": (0.010, 0)},
    "stock_prohib_poss": {"lndeaths_total": (-0.001, 0), "lndeaths_male": (-0.002, 0), "lndeaths_female": (-0.006, 0),
                          "ln_age_0_17": (-0.015, 0), "ln_age_18_24": (-0.025, 1), "ln_age_25_44": (0.009, 0),
                          "ln_age_45_64": (0.014, 2), "ln_age_65_plus": (-0.024, 3), "ln_race_white": (-0.001, 0),
                          "ln_race_black": (-0.004, 0), "ln_race_aian": (-0.018, 0), "ln_race_asian_pi": (0.097, 3),
                          "ln_deaths_unintentional": (-0.005, 0), "ln_deaths_suicide": (0.020, 2),
                          "ln_deaths_homicide": (-0.058, 3), "ln_deaths_undetermined": (-0.028, 0),
                          "ln_deaths_legal_intervention": (0.081, 2), "ln_deaths_terrorism": (0.000, 0)},
    "stock_registration": {"lndeaths_total": (0.076, 3), "lndeaths_male": (0.079, 3), "lndeaths_female": (0.030, 0),
                           "ln_age_0_17": (0.227, 3), "ln_age_18_24": (0.103, 1), "ln_age_25_44": (0.103, 3),
                           "ln_age_45_64": (0.092, 2), "ln_age_65_plus": (-0.110, 3), "ln_race_white": (-0.001, 0),
                           "ln_race_black": (0.009, 0), "ln_race_aian": (0.151, 0), "ln_race_asian_pi": (-0.237, 1),
                           "ln_deaths_unintentional": (-0.074, 0), "ln_deaths_suicide": (0.020, 0),
                           "ln_deaths_homicide": (0.106, 0), "ln_deaths_undetermined": (0.205, 0),
                           "ln_deaths_legal_intervention": (-0.435, 1), "ln_deaths_terrorism": (0.008, 0)},
    "stock_safety_training": {"lndeaths_total": (-0.102, 3), "lndeaths_male": (-0.101, 3),
                              "lndeaths_female": (-0.230, 3), "ln_age_0_17": (-0.146, 3), "ln_age_18_24": (-0.106, 2),
                              "ln_age_25_44": (-0.072, 2), "ln_age_45_64": (-0.130, 3), "ln_age_65_plus": (-0.067, 1),
                              "ln_race_white": (-0.038, 0), "ln_race_black": (0.018, 0), "ln_race_aian": (-0.000, 0),
                              "ln_race_asian_pi": (0.231, 3), "ln_deaths_unintentional": (0.098, 0),
                              "ln_deaths_suicide": (-0.148, 1), "ln_deaths_homicide": (-0.102, 2),
                              "ln_deaths_undetermined": (0.057, 0), "ln_deaths_legal_intervention": (0.039, 0),
                              "ln_deaths_terrorism": (-0.001, 0)},
    "stock_sales_restr": {"lndeaths_total": (-0.002, 0), "lndeaths_male": (-0.003, 0), "lndeaths_female": (-0.024, 0),
                          "ln_age_0_17": (0.008, 0), "ln_age_18_24": (0.000, 0), "ln_age_25_44": (-0.002, 0),
                          "ln_age_45_64": (0.002, 0), "ln_age_65_plus": (0.046, 0), "ln_race_white": (0.028, 0),
                          "ln_race_black": (-0.068, 0), "ln_race_aian": (0.059, 0), "ln_race_asian_pi": (0.207, 2),
                          "ln_deaths_unintentional": (-0.090, 0), "ln_deaths_suicide": (-0.024, 0),
                          "ln_deaths_homicide": (-0.034, 0), "ln_deaths_undetermined": (-0.025, 0),
                          "ln_deaths_legal_intervention": (-0.209, 1), "ln_deaths_terrorism": (0.004, 0)},
    "stock_trafficking": {"lndeaths_total": (-0.059, 3), "lndeaths_male": (-0.061, 3), "lndeaths_female": (-0.151, 3),
                          "ln_age_0_17": (-0.073, 2), "ln_age_18_24": (-0.099, 2), "ln_age_25_44": (-0.064, 3),
                          "ln_age_45_64": (-0.031, 0), "ln_age_65_plus": (-0.119, 3), "ln_race_white": (-0.046, 2),
                          "ln_race_black": (0.067, 0), "ln_race_aian": (-0.097, 0), "ln_race_asian_pi": (0.007, 0),
                          "ln_deaths_unintentional": (-0.096, 0), "ln_deaths_suicide": (-0.031, 0),
                          "ln_deaths_homicide": (-0.188, 3), "ln_deaths_undetermined": (0.077, 0),
                          "ln_deaths_legal_intervention": (0.238, 1), "ln_deaths_terrorism": (0.001, 0)},
    "stock_untraceable": {"lndeaths_total": (-0.033, 2), "lndeaths_male": (-0.037, 3), "lndeaths_female": (-0.034, 0),
                          "ln_age_0_17": (-0.050, 2), "ln_age_18_24": (-0.086, 1), "ln_age_25_44": (-0.034, 2),
                          "ln_age_45_64": (0.018, 0), "ln_age_65_plus": (-0.086, 3), "ln_race_white": (-0.019, 0),
                          "ln_race_black": (-0.093, 2), "ln_race_aian": (-0.036, 0), "ln_race_asian_pi": (-0.084, 0),
                          "ln_deaths_unintentional": (-0.128, 2), "ln_deaths_suicide": (0.009, 0),
                          "ln_deaths_homicide": (-0.095, 2), "ln_deaths_undetermined": (0.136, 2),
                          "ln_deaths_legal_intervention": (0.091, 0), "ln_deaths_terrorism": (0.004, 0)},
    "stock_wait_period": {"lndeaths_total": (-0.034, 2), "lndeaths_male": (-0.033, 2), "lndeaths_female": (-0.102, 0),
                          "ln_age_0_17": (-0.072, 1), "ln_age_18_24": (-0.077, 1), "ln_age_25_44": (-0.040, 1),
                          "ln_age_45_64": (-0.024, 0), "ln_age_65_plus": (-0.016, 0), "ln_race_white": (-0.006, 0),
                          "ln_race_black": (0.015, 0), "ln_race_aian": (0.151, 2), "ln_race_asian_pi": (-0.194, 2),
                          "ln_deaths_unintentional": (-0.026, 0), "ln_deaths_suicide": (-0.065, 0),
                          "ln_deaths_homicide": (0.020, 0), "ln_deaths_undetermined": (-0.067, 0),
                          "ln_deaths_legal_intervention": (-0.296, 3), "ln_deaths_terrorism": (-0.001, 0)},
}

# ==================== Panels B & C: firearm types and policy attributes ====================
GUN_GROUPS = [("Gun Types", "Gun Types", ["stock_hl_handgun", "stock_hl_both", "stock_hl_longgun"])]
GUN_LABELS = {
    "stock_hl_handgun": "Handgun only",
    "stock_hl_both": "Both",
    "stock_hl_longgun": "Long gun only",
}
DATA_GUN = {
    "stock_hl_handgun": {"lndeaths_total": (-0.002, 0), "lndeaths_male": (0.000, 0), "lndeaths_female": (-0.030, 3),
                         "ln_age_0_17": (0.009, 0), "ln_age_18_24": (0.006, 0), "ln_age_25_44": (0.000, 0),
                         "ln_age_45_64": (0.005, 0), "ln_age_65_plus": (-0.016, 2), "ln_race_white": (-0.004, 0),
                         "ln_race_black": (0.017, 0), "ln_race_aian": (-0.026, 2), "ln_race_asian_pi": (-0.022, 0),
                         "ln_deaths_unintentional": (-0.026, 0), "ln_deaths_suicide": (-0.011, 2),
                         "ln_deaths_homicide": (-0.008, 0), "ln_deaths_undetermined": (0.029, 0),
                         "ln_deaths_legal_intervention": (0.042, 0), "ln_deaths_terrorism": (-0.001, 0)},
    "stock_hl_both": {"lndeaths_total": (-0.002, 0), "lndeaths_male": (-0.003, 0), "lndeaths_female": (-0.017, 1),
                      "ln_age_0_17": (0.005, 0), "ln_age_18_24": (-0.013, 0), "ln_age_25_44": (0.003, 0),
                      "ln_age_45_64": (0.003, 0), "ln_age_65_plus": (-0.022, 3), "ln_race_white": (-0.003, 0),
                      "ln_race_black": (0.013, 0), "ln_race_aian": (-0.012, 0), "ln_race_asian_pi": (0.080, 3),
                      "ln_deaths_unintentional": (-0.009, 0), "ln_deaths_suicide": (0.003, 0),
                      "ln_deaths_homicide": (-0.020, 2), "ln_deaths_undetermined": (0.028, 0),
                      "ln_deaths_legal_intervention": (0.076, 3), "ln_deaths_terrorism": (0.001, 0)},
    "stock_hl_longgun": {"lndeaths_total": (-0.033, 3), "lndeaths_male": (-0.033, 3), "lndeaths_female": (-0.022, 0),
                         "ln_age_0_17": (-0.082, 3), "ln_age_18_24": (-0.046, 3), "ln_age_25_44": (-0.035, 3),
                         "ln_age_45_64": (-0.042, 3), "ln_age_65_plus": (0.020, 1), "ln_race_white": (-0.024, 3),
                         "ln_race_black": (-0.058, 3), "ln_race_aian": (0.003, 0), "ln_race_asian_pi": (-0.074, 3),
                         "ln_deaths_unintentional": (-0.016, 0), "ln_deaths_suicide": (-0.026, 3),
                         "ln_deaths_homicide": (-0.045, 3), "ln_deaths_undetermined": (-0.052, 1),
                         "ln_deaths_legal_intervention": (-0.057, 2), "ln_deaths_terrorism": (-0.001, 0)},
}

EFF_GROUPS = [("Policy Effects", "Policy Effects", ["stock_eff_permissive", "stock_eff_restrictive"])]
EFF_LABELS = {
    "stock_eff_permissive": "Permissive Effect",
    "stock_eff_restrictive": "Restrictive Effect",
}
DATA_EFF = {
    "stock_eff_permissive": {"lndeaths_total": (0.020, 3), "lndeaths_male": (0.022, 3), "lndeaths_female": (0.008, 0),
                             "ln_age_0_17": (0.030, 3), "ln_age_18_24": (0.046, 3), "ln_age_25_44": (0.017, 3),
                             "ln_age_45_64": (0.023, 3), "ln_age_65_plus": (0.006, 0), "ln_race_white": (0.017, 3),
                             "ln_race_black": (0.004, 0), "ln_race_aian": (-0.028, 1), "ln_race_asian_pi": (0.006, 0),
                             "ln_deaths_unintentional": (0.058, 3), "ln_deaths_suicide": (0.013, 3),
                             "ln_deaths_homicide": (0.039, 3), "ln_deaths_undetermined": (0.054, 1),
                             "ln_deaths_legal_intervention": (0.072, 2), "ln_deaths_terrorism": (0.003, 0)},
    "stock_eff_restrictive": {"lndeaths_total": (-0.011, 3), "lndeaths_male": (-0.010, 3),
                              "lndeaths_female": (-0.022, 3), "ln_age_0_17": (-0.017, 3), "ln_age_18_24": (-0.017, 3),
                              "ln_age_25_44": (-0.008, 3), "ln_age_45_64": (-0.009, 3), "ln_age_65_plus": (-0.009, 3),
                              "ln_race_white": (-0.009, 3), "ln_race_black": (-0.005, 0), "ln_race_aian": (-0.012, 2),
                              "ln_race_asian_pi": (0.010, 0), "ln_deaths_unintentional": (-0.017, 2),
                              "ln_deaths_suicide": (-0.009, 3), "ln_deaths_homicide": (-0.024, 3),
                              "ln_deaths_undetermined": (0.007, 0), "ln_deaths_legal_intervention": (0.031, 3),
                              "ln_deaths_terrorism": (-0.000, 0)},
}


# ==================== Prefer machine-readable coefficients ====================
# export_coefficients.py reconstructs every coefficient above from data.dta
# (two-way FE + HC1 vce, matching do.do's reghdfe).  If that CSV is present,
# use it so the figure is fully recomputable; otherwise keep the embedded
# values for backwards compatibility.
try:
    from coef_loader import load as _load_coefficients
    _coefs = _load_coefficients()
    if _coefs:
        DATA_POL = _coefs["legal_subcat"]
        DATA_GUN = _coefs["gun_type"]
        DATA_EFF = _coefs["policy_attr"]
        print("[coef] loaded from 01-data/figure_coefficients.csv")
except Exception as _e:
    print(f"[coef] using embedded coefficients ({_e})")


# ==================== Plotting function ====================
def plot_combined(outdir: Path):
    plt.rcParams.update({
        "font.family": FONT_FAMILY_EN,
        "font.size": FONT_SIZE,
        "axes.unicode_minus": False,
    })

    # Prepare data groups
    datasets = [
        (POLICY_GROUPS, POLICY_LABELS, DATA_POL),
        (GUN_GROUPS, GUN_LABELS, DATA_GUN),
        (EFF_GROUPS, EFF_LABELS, DATA_EFF)
    ]

    # 1. Global colour scale, shared by all three panels
    global_vmax = 0.01
    for groups, _, d_dict in datasets:
        for _, _, vars_list in groups:
            for v in vars_list:
                for val, _ in d_dict.get(v, {}).values():
                    global_vmax = max(global_vmax, abs(val))
    global_vmax = float(np.ceil(global_vmax * 100) / 100)

    # 2. Create canvas; panel heights follow row counts (20 : 3 : 2)
    # Larger canvas to accommodate 24-pt labels
    fig, axes = plt.subplots(3, 1, figsize=(32, 32), gridspec_kw={'height_ratios': [20, 3.5, 2.5]})
    fig.subplots_adjust(top=0.92, left=0.14, right=0.90, bottom=0.10, hspace=0.08)

    n_c = len(COLUMNS)
    cmap = plt.get_cmap("RdBu").copy()  # negative: red; positive: blue
    cmap.set_bad("#F0F0F0")

    im = None

    for i, (groups, labels, d_dict) in enumerate(datasets):
        ax = axes[i]
        variables = [v for _, _, vs in groups for v in vs]
        n_r = len(variables)

        coef = np.full((n_r, n_c), np.nan)
        stars = np.zeros_like(coef, dtype=int)
        for row, v in enumerate(variables):
            d = d_dict.get(v, {})
            for col, (key, *_rest) in enumerate(COLUMNS):
                if key in d:
                    coef[row, col], stars[row, col] = d[key]

        # Draw heatmap using the shared global_vmax
        im = ax.imshow(coef, cmap=cmap, vmin=-global_vmax, vmax=global_vmax, aspect="auto")

        # Row labels (subcategory names)
        ax.set_yticks(range(n_r))
        ax.set_yticklabels([labels[v] for v in variables], fontsize=FONT_SIZE)
        ax.tick_params(axis='y', length=0)

        # Show significance stars only; no numeric values
        for row in range(n_r):
            for col in range(n_c):
                v = coef[row, col]
                if np.isnan(v):
                    continue

                if stars[row, col] > 0:
                    txt = "*" * stars[row, col]
                    color = "white" if abs(v) > 0.85 * global_vmax else "#222222"
                    ax.text(col, row, txt, ha="center", va="center", fontsize=CELL_FONTSIZE, color=color,
                            fontweight="bold")

        # Column labels
        ax.xaxis.tick_bottom()
        if i == 0:
            # Panel a: broad groups on top
            ax.set_xticks([])
            col_spans = {}
            for j, c in enumerate(COLUMNS):
                g = c[2]
                col_spans.setdefault(g, [j, j])[1] = j
            for g, (s, e) in col_spans.items():
                mid = (s + e) / 2
                ax.text(mid, 1.02, g, transform=ax.get_xaxis_transform(),
                        ha="center", va="bottom", fontsize=FONT_SIZE, color="#222222")
        elif i == 1:
            # Panel b: hide column labels
            ax.set_xticks([])
        elif i == 2:
            # Panel c: outcome labels at the bottom
            ax.set_xticks(range(n_c))
            ax.set_xticklabels([c[1] for c in COLUMNS],
                               rotation=45, ha="right", rotation_mode="anchor", fontsize=FONT_SIZE)
            ax.tick_params(axis='x', length=0, pad=5)

        # Vertical separators between outcome groups
        for j in range(1, n_c):
            if COLUMNS[j][2] != COLUMNS[j - 1][2]:
                ax.axvline(j - 0.5, color="#888888", lw=1.0)

        # Broad-category labels on the right (rotated -90 deg)
        row_start = 0
        for g in groups:
            if row_start > 0:
                ax.axhline(row_start - 0.5, color="#888888", lw=1.0)
            row_end = row_start + len(g[2]) - 1
            mid = (row_start + row_end) / 2
            ax.text(1.005, mid, g[1], transform=ax.get_yaxis_transform(),
                    ha="left", va="center", rotation=-90, fontsize=FONT_SIZE, color="#222222")
            row_start = row_end + 1

        # Panel letters (a, b, c)
        letter = chr(97 + i)
        ax.text(-0.08, 1.02, letter, transform=ax.transAxes,
                ha="right", va="bottom", fontsize=FONT_SIZE + 2,
                fontweight="bold", fontname="Times New Roman")

    # Shared colour bar below panel c
    cbar_label = "Coefficient"
    cbar = fig.colorbar(im, ax=axes, orientation='horizontal', fraction=0.015, pad=0.06, aspect=40)
    cbar.set_label(cbar_label, fontsize=FONT_SIZE, labelpad=5)
    cbar.ax.tick_params(labelsize=FONT_SIZE)

    # Export
    filename = "fig4_heterogeneous_effects.tif"
    tif_path = outdir / filename

    try:
        with open(tif_path, "wb") as f:
            fig.savefig(f, dpi=300, format="tiff", pil_kwargs={"compression": "tiff_lzw"}, bbox_inches="tight")
    except OSError as e:
        print(f"[warn] Direct write failed ({e}); using temporary file...")
        tmp = outdir / "_tmp_fig.tif"
        with open(tmp, "wb") as f:
            fig.savefig(f, dpi=300, format="tiff", pil_kwargs={"compression": "tiff_lzw"}, bbox_inches="tight")
        os.replace(tmp, tif_path)

    plt.close(fig)
    print(f"Saved TIFF: {tif_path}")

    # Preview (notebook or viewer)
    img = Image.open(tif_path)
    try:
        from IPython import get_ipython
        from IPython.display import display
        if get_ipython() is not None:
            display(img)
            return tif_path
    except ImportError:
        pass
    img.show()
    return tif_path


if __name__ == "__main__":
    plot_combined(OUTDIR)