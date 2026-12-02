# -*- coding: utf-8 -*-
"""
Figure 3 | Combined panel: (a) forest plot of baseline coefficients and (b-n) observed versus counterfactual deaths.

Input   : 01-data/counterfactual_policy_effects_18outcomes.xlsx (exported by do.do)
Output  : figures/fig3_forest_counterfactual.tif
Requirements: pandas, numpy, matplotlib, openpyxl, pillow
"""


import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
from matplotlib.lines import Line2D

# ========== Fonts and global settings ==========
plt.rcParams['axes.unicode_minus'] = False
plt.rcParams['font.size'] = 26
plt.rcParams['font.family'] = 'Times New Roman'

# ========== Load counterfactual data ==========
from pathlib import Path
BASE = Path(__file__).resolve().parent
DATA_PATH = BASE.parent / "01-data" / "counterfactual_policy_effects_18outcomes.xlsx"
OUT_DIR = BASE.parent / "figures"
OUT_DIR.mkdir(exist_ok=True)
df = pd.read_excel(DATA_PATH, engine='openpyxl')
df_mean = df.groupby('year').mean().reset_index()
df_mean = df_mean[(df_mean['year'] >= 1999) & (df_mean['year'] <= 2024)].reset_index(drop=True)
years = df_mean['year'].values.astype(int)

# ========== Colour palette ==========
COLOR_PALETTE = [
    # 0. Total: blue from the ridgeline plot
    {'real': '#287EAD', 'cf': '#64B5F6', 'fill': '#BBDEFB'},
    # 1. Sex: green from the ridgeline plot
    {'real': '#3C842A', 'cf': '#81C784', 'fill': '#C8E6C9'},
    # 2. Age: dark gold for higher contrast
    {'real': '#D4A017', 'cf': '#E6C229', 'fill': '#F9E79F'},
    # 3. Race: orange from the ridgeline plot
    {'real': '#F28E1C', 'cf': '#FFB74D', 'fill': '#FFE0B2'},
    # 4. Cause: pink from the ridgeline plot
    {'real': '#c2185b', 'cf': '#F06292', 'fill': '#F8BBD0'}
]
COLOR_NSIG = "#999999"
COLOR_ZERO = "#222222"

# ========== Forest-plot data ==========
ROWS = [
    ("total", -0.010, 0.001, "***"), ("male", -0.010, 0.002, "***"), ("female", -0.022, 0.005, "***"),
    ("age0_17", -0.017, 0.003, "***"), ("age18_24", -0.016, 0.004, "***"), ("age25_44", -0.008, 0.002, "***"),
    ("age45_64", -0.008, 0.002, "***"), ("age65plus", -0.009, 0.003, "***"),
    ("white", -0.009, 0.002, "***"), ("black", -0.004, 0.005, ""),
    ("aian", -0.012, 0.006, "**"), ("asian", 0.010, 0.008, ""),
    ("unint", -0.016, 0.008, "**"), ("suicide", -0.009, 0.002, "***"), ("homicide", -0.023, 0.005, "***"),
    ("undet", 0.007, 0.009, ""), ("legal", 0.031, 0.020, ""), ("terror", -0.000, 0.000, ""),
]
LABELS_EN = {
    "total": "Total deaths", "male": "Male", "female": "Female",
    "age0_17": "Age 0–17", "age18_24": "Age 18–24", "age25_44": "Age 25–44",
    "age45_64": "Age 45–64", "age65plus": "Age 65+",
    "white": "White", "black": "Black", "aian": "AIAN", "asian": "API",
    "unint": "Unintentional", "suicide": "Suicide", "homicide": "Homicide",
    "undet": "Undetermined", "legal": "Legal interv.", "terror": "Terrorism",
}

# ========== Counterfactual-panel configuration ==========
vars_info = [
    ("lndeaths_total", "deaths_total", "Total Deaths"),
    ("lndeaths_male", "deaths_male", "Male"),
    ("lndeaths_female", "deaths_female", "Female"),
    ("ln_age_0_17", "age_0_17", "Age 0-17"),
    ("ln_age_18_24", "age_18_24", "Age 18-24"),
    ("ln_age_25_44", "age_25_44", "Age 25-44"),
    ("ln_age_45_64", "age_45_64", "Age 45-64"),
    ("ln_age_65_plus", "age_65_plus", "Age 65+"),
    ("ln_race_white", "race_white", "White"),
    ("ln_race_aian", "race_aian", "AIAN"),
    ("ln_deaths_unintentional", "deaths_unintentional", "Unintentional"),
    ("ln_deaths_suicide", "deaths_suicide", "Suicide"),
    ("ln_deaths_homicide", "deaths_homicide", "Homicide"),
]

# ========== Figure layout ==========
fig = plt.figure(figsize=(28, 28))
gs = gridspec.GridSpec(5, 4, figure=fig, hspace=0.3, wspace=0.2)

# =========================================================
# (a) Forest plot
# =========================================================
ax_a = fig.add_subplot(gs[0:3, 0:2])

keys = [r[0] for r in ROWS]
coefs = np.array([r[1] for r in ROWS])
ses = np.array([r[2] for r in ROWS])
stars = [r[3] for r in ROWS]
ses = np.where(ses < 1e-8, 1e-6, ses)
lo = coefs - 1.96 * ses
hi = coefs + 1.96 * ses
is_sig = [s != "" for s in stars]

y_pos = np.arange(len(ROWS))[::-1]

for i, y in enumerate(y_pos):
    c, l_i, h_i, sig = coefs[i], lo[i], hi[i], is_sig[i]

    if i == 0:
        row_pal = COLOR_PALETTE[0]
    elif i in [1, 2]:
        row_pal = COLOR_PALETTE[1]
    elif i in [3, 4, 5, 6, 7]:
        row_pal = COLOR_PALETTE[2]
    elif i in [8, 9, 10, 11]:
        row_pal = COLOR_PALETTE[3]
    else:
        row_pal = COLOR_PALETTE[4]

    color = row_pal['real'] if sig else COLOR_NSIG

    ax_a.plot([l_i, h_i], [y, y], color=color, lw=2.2, solid_capstyle="butt", zorder=2)
    ax_a.plot(c, y, "o", color=color, markersize=10 if sig else 8, markeredgecolor="black", markeredgewidth=0.6,
              zorder=3)

ax_a.axvline(0, color=COLOR_ZERO, linestyle="--", lw=1.2, alpha=0.75, zorder=1)
for br in [3, 8, 12]:
    ax_a.axhline(len(ROWS) - br - 0.5, color="#CCCCCC", lw=0.8, zorder=0)

ax_a.set_yticks(y_pos)
ax_a.set_yticklabels([LABELS_EN[k] for k in keys], fontsize=26)
ax_a.set_xlabel("Coefficient (Stock)", fontsize=26)
ax_a.spines["top"].set_visible(False)
ax_a.spines["right"].set_visible(False)
ax_a.spines["left"].set_linewidth(1.2)
ax_a.spines["bottom"].set_linewidth(1.2)
ax_a.tick_params(axis="both", direction="in", length=6, width=1.2, labelsize=26)

ax_a.text(-0.12, 1.05, "a", transform=ax_a.transAxes, fontsize=30, fontweight="bold")

# Adjust panel position
pos = ax_a.get_position()
width_scale = 0.85
new_width = pos.width * width_scale
new_x0 = pos.x0 + (pos.width - new_width) / 2
new_y0 = pos.y0 + pos.height * 0.075
height_scale = 0.89
new_height = pos.height * height_scale
ax_a.set_position([new_x0, new_y0, new_width, new_height])

# =========================================================
# (b)-(n) 13 counterfactual panels
# =========================================================
positions = [
    (0, 2), (0, 3),
    (1, 2), (1, 3),
    (2, 2), (2, 3),
    (3, 0), (3, 1), (3, 2), (3, 3),
    (4, 0), (4, 1), (4, 2)
]

for i, pos_b in enumerate(positions):
    ax_b = fig.add_subplot(gs[pos_b[0], pos_b[1]])
    y_ln, y_real, title = vars_info[i]

    if i == 0:
        pal = COLOR_PALETTE[0]
    elif i in [1, 2]:
        pal = COLOR_PALETTE[1]
    elif i in [3, 4, 5, 6, 7]:
        pal = COLOR_PALETTE[2]
    elif i in [8, 9]:
        pal = COLOR_PALETTE[3]
    else:
        pal = COLOR_PALETTE[4]

    real_vals = df_mean[y_real].values
    cf_vals = df_mean[f"f_{y_ln}"].values
    eff_vals = df_mean[f"eff_{y_ln}"].values

    ax_b.plot(years, real_vals, '-', color=pal['real'], linewidth=1.8)
    ax_b.plot(years, cf_vals, '--', color=pal['cf'], linewidth=1.8)
    ax_b.fill_between(years, real_vals, cf_vals, color=pal['fill'], alpha=0.6, linewidth=0)

    mean_pct = np.nanmean(eff_vals) * 100
    if np.isnan(mean_pct): mean_pct = 0
    ax_b.text(0.3, 0.9, f'Effect\n{abs(mean_pct):.1f}%', transform=ax_b.transAxes, fontsize=26, ha='left', va='top')

    ax_b.set_title(title, fontsize=26, pad=8)
    ax_b.spines['top'].set_visible(False)
    ax_b.spines['right'].set_visible(False)
    ax_b.spines['left'].set_linewidth(0.8)
    ax_b.spines['bottom'].set_linewidth(0.8)
    ax_b.tick_params(axis='both', direction='in', length=4, width=0.8, labelsize=26)

    if pos_b[1] == 0 or (pos_b[1] == 2 and pos_b[0] < 3):
        ax_b.set_ylabel('Deaths', fontsize=26)

    ax_b.set_xticks([1999, 2004, 2009, 2014, 2019, 2024])
    ax_b.set_xlim(1998, 2025)

    if pos_b[0] == 4:
        ax_b.set_xlabel('Year', fontsize=26)
        ax_b.tick_params(axis='x', labelbottom=True)
    else:
        ax_b.set_xlabel('')
        ax_b.tick_params(axis='x', labelbottom=False)

    letter = chr(98 + i)
    ax_b.text(-0.15, 1.05, f"{letter}", transform=ax_b.transAxes, fontsize=30, fontweight="bold")

# =========================================================
# Legend in the bottom-right panel
# =========================================================
ax_legend = fig.add_subplot(gs[4, 3])
ax_legend.axis('off')

legend_b = [
    Line2D([0], [0], color='black', linewidth=2.5, linestyle='-'),
    Line2D([0], [0], color='black', linewidth=2.5, linestyle='--'),
]
ax_legend.legend(legend_b, ['With Policy', 'Without Policy'],
                 loc='center', frameon=False, fontsize=26,
                 handlelength=2.5, labelspacing=1.5)

# ========== Export ==========
out_dir = OUT_DIR

outpath_tif = out_dir / "fig3_forest_counterfactual.tif"

fig.savefig(str(outpath_tif), dpi=300, format="tiff",
            pil_kwargs={"compression": "tiff_lzw"},
            bbox_inches='tight', facecolor='white')

print(f'Saved TIF: {outpath_tif}')
plt.close()