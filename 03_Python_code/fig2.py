# -*- coding: utf-8 -*-
"""
Figure 2 | National ridgeline plot of firearm deaths across 18 outcomes, 1999-2024.

Input   : 01-data/counterfactual_policy_effects_18outcomes.xlsx (exported by do.do; observed and counterfactual deaths)
Output  : figures/fig2_national_ridgeline.{png,pdf}
Requirements: pandas, numpy, matplotlib, openpyxl
"""


import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# ==================== Global font settings ====================
plt.rcParams.update({
    "font.family": "Times New Roman",
    "font.size": 14,
    "axes.unicode_minus": False,
})

# ==================== 1. Load and process data ====================
from pathlib import Path
BASE = Path(__file__).resolve().parent
DATA_PATH = BASE.parent / "01-data" / "counterfactual_policy_effects_18outcomes.xlsx"
OUT_DIR = BASE.parent / "figures"
OUT_DIR.mkdir(exist_ok=True)
print("Loading data...")
df = pd.read_excel(DATA_PATH, engine='openpyxl')

# Restrict to the study period
df = df[(df["year"] >= 1999) & (df["year"] <= 2024)]

# Eighteen outcome variables
y_vars = [
    "deaths_total",
    "deaths_male", "deaths_female",
    "age_0_17", "age_18_24", "age_25_44", "age_45_64", "age_65_plus",
    "race_white", "race_black", "race_aian", "race_asian_pi",
    "deaths_unintentional", "deaths_suicide", "deaths_homicide",
    "deaths_undetermined", "deaths_legal_intervention", "deaths_terrorism"
]

LABEL_MAP = {
    "deaths_total": "Total",
    "deaths_male": "Male", "deaths_female": "Female",
    "age_0_17": "Age 0-17", "age_18_24": "Age 18-24", "age_25_44": "Age 25-44",
    "age_45_64": "Age 45-64", "age_65_plus": "Age 65+",
    "race_white": "White", "race_black": "Black", "race_aian": "AIAN", "race_asian_pi": "API",
    "deaths_unintentional": "Unintentional", "deaths_suicide": "Suicide",
    "deaths_homicide": "Homicide", "deaths_undetermined": "Undetermined",
    "deaths_legal_intervention": "Legal Interv.", "deaths_terrorism": "Terrorism"
}

# National totals by year
df_national = df.groupby("year")[y_vars].sum().reset_index()
years = df_national["year"].values

# Maximum total deaths, used as the scale reference
max_total = df_national["deaths_total"].max()

# Reverse order so Total appears at the bottom
y_vars_plot = y_vars[::-1]

# ==================== 2. Plot ====================
fig, ax = plt.subplots(figsize=(15, 20), facecolor="white")
ax.set_facecolor("#f8f9fa")

custom_colors = [
    "#287EAD",  # 0: Total
    "#3C842A",  # 1: Sex
    "#FBC02D",  # 2: Age
    "#F28E1C",  # 3: Race
    "#c2185b"  # 4: Cause
]

spacing = 2.0
peak_height = 1.5
time_span = 2024 - 1999  # 25-year span

for i, var in enumerate(y_vars_plot):
    vals = df_national[var].values
    max_val = np.max(vals)

    if var == "deaths_total":
        c_idx = 0
    elif var in ["deaths_male", "deaths_female"]:
        c_idx = 1
    elif var.startswith("age"):
        c_idx = 2
    elif var.startswith("race"):
        c_idx = 3
    else:
        c_idx = 4

    color = custom_colors[c_idx]
    baseline = i * spacing

    # Background bar length capped at the 1999-2024 span (25 years)
    ratio = max_val / max_total if max_total > 0 else 0
    bar_length = ratio * time_span
    ax.barh(baseline + 0.2, bar_length, left=1999, height=0.4,
            color=color, alpha=0.15, edgecolor='none', zorder=1)

    # Normalise within each outcome
    if np.max(vals) > np.min(vals):
        norm_vals = (vals - np.min(vals)) / (np.max(vals) - np.min(vals))
    else:
        norm_vals = np.zeros_like(vals)

    y_draw = baseline + norm_vals * peak_height

    # Draw the ridgeline
    ax.plot(years, y_draw, color=color, linewidth=1.5, alpha=0.9, zorder=10 + i)
    ax.fill_between(years, baseline, y_draw, color=color, alpha=0.6, zorder=10 + i)

    # Left-hand label
    ax.text(1997.5, baseline + 0.2, LABEL_MAP[var],
            ha='right', va='bottom', fontsize=14, color='#333333',
            zorder=20)

    # Maximum value placed just after the 2024 tick
    ax.text(2024.3, baseline + 0.2, f"{int(max_val)}",
            ha='left', va='bottom', fontsize=14, color='#333333',
            zorder=20)

# ==================== 3. Axes formatting ====================
ax.set_xlim(1998, 2026)  # leave room for the value labels
ax.set_xticks([1999, 2004, 2009, 2014, 2019, 2024])
ax.tick_params(axis='x', labelsize=14, pad=10)
ax.set_xlabel("Year", fontsize=16, labelpad=15)

# Hide the y-axis
ax.set_yticks([])
ax.set_ylim(-0.5, len(y_vars_plot) * spacing + 0.5)

# Remove borders
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
ax.spines['left'].set_visible(False)
ax.spines['bottom'].set_color('#333333')
ax.spines['bottom'].set_linewidth(1.5)

# Add baselines
for i in range(len(y_vars_plot)):
    ax.axhline(i * spacing, color='#dddddd', linewidth=0.8, zorder=0)

# Widen left margin so long labels are not clipped
plt.subplots_adjust(
    left=0.22,
    bottom=0.08,
    right=0.92,
    top=0.98
)

# ==================== 4. Export ====================
out_png = OUT_DIR / "fig2_national_ridgeline.png"
out_pdf = OUT_DIR / "fig2_national_ridgeline.pdf"

plt.savefig(str(out_png), dpi=300, facecolor="white")
plt.savefig(str(out_pdf), dpi=300, facecolor="white")

print(f"Saved: {out_png}")
plt.show()