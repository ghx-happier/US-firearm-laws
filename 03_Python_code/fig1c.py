# -*- coding: utf-8 -*-
"""
Figure 1c | Time series of state-level firearm-policy stocks, 1999-2024 (8 panels, one row).

Input   : 01-data/policy_stock_annual.xlsx (state-year policy stocks; renamed from the Chinese-named source file)
Output  : figures/fig1c_policy_stock_timeseries.{png,pdf}
Requirements: pandas, numpy, matplotlib, openpyxl
"""


import os
from pathlib import Path
import math
import numpy as np
import pandas as pd
import matplotlib
import matplotlib.pyplot as plt
import matplotlib.colors as mcolors
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.ticker import FuncFormatter

# ==================== Global font settings ====================
matplotlib.rcParams.update({
    "font.family": "Times New Roman",
    "font.size": 14,
    "axes.titlesize": 14,
    "axes.labelsize": 14,
    "xtick.labelsize": 14,
    "ytick.labelsize": 14,
    "axes.unicode_minus": False,
    "font.weight": "normal",
    "axes.titleweight": "normal",
    "axes.labelweight": "normal",
})

# ==================== Paths ====================
BASE = Path(__file__).resolve().parent
DATA_PATH = BASE.parent / "01-data" / "policy_stock_annual.xlsx"
OUT_DIR = BASE.parent / "figures"
OUT_DIR.mkdir(exist_ok=True)

# ==================== 1. Load and process data ====================
print("Loading data...")
df = pd.read_excel(DATA_PATH, engine='openpyxl')
df.columns = df.columns.str.strip()

# Clean state names and abbreviate long ones
df['State'] = df['State'].astype(str).str.strip()
state_map = {
    "District of Columbia": "D.C.",
    "Puerto Rico": "P.R.",
}
df['State'] = df['State'].replace(state_map)

df = df[df["year"].between(1999, 2024)].copy()

# ==================== 2. Aggregate the three broad legal categories ====================
def safe_sum(cols, dataframe):
    valid_cols = [c for c in cols if c in dataframe.columns]
    if not valid_cols:
        return pd.Series(0, index=dataframe.index)
    return dataframe[valid_cols].sum(axis=1)

cols_access = ['stock_permit_purch', 'stock_bg_checks', 'stock_sales_restr', 'stock_trafficking',
               'stock_min_age', 'stock_prohib_poss', 'stock_safety_training', 'stock_wait_period', 'stock_dealer_lic']
cols_carry = ['stock_child_access', 'stock_dv_removal', 'stock_college', 'stock_open_carry',
              'stock_ccw', 'stock_castle', 'stock_k12']
cols_info = ['stock_untraceable', 'stock_lost_stolen_rpt', 'stock_registration', 'stock_preemption']

df['stock_cat_access'] = safe_sum(cols_access, df)
df['stock_cat_carry']  = safe_sum(cols_carry, df)
df['stock_cat_info']   = safe_sum(cols_info, df)

states = sorted(df['State'].unique())
state_idx = {s: i for i, s in enumerate(states)}
N_STATES = len(states)
YEARS = sorted(df['year'].unique())

# ==================== 3. Define the eight panels ====================
SECTORS = [
    ("stock_cat_access", "#FFD166", "#F4A261", "Access Restrictions"),
    ("stock_cat_carry",  "#B5EAD7", "#2EC4B6", "Carry & Storage"),
    ("stock_cat_info",   "#FFB3B3", "#E63946", "Information & Tracing"),
    ("stock_hl_handgun", "#C9E6F2", "#287EAD", "Handgun only"),
    ("stock_hl_both",    "#DDF0C9", "#3C842A", "Both"),
    ("stock_hl_longgun", "#FFF9C4", "#FBC02D", "Long gun only"),
    ("stock_eff_permissive", "#F0DFC9", "#F28E1C", "Permissive Effect"),
    ("stock_eff_restrictive", "#fcecec", "#c2185b", "Restrictive Effect"),
]

# Colourbar tick years
CBAR_TICKS = [1999, 2007, 2015, 2024]

def get_cmap(light, dark):
    return LinearSegmentedColormap.from_list("", [light, dark])

def yr_color(cmap, year):
    t = (year - min(YEARS)) / (max(YEARS) - min(YEARS)) if max(YEARS) > min(YEARS) else 0.5
    return cmap(t)

def format_xtick(x, pos):
    if abs(x - round(x)) < 1e-6:
        return str(int(round(x)))
    return f"{x:.1f}"

def nice_ticks(vmin, vmax, n=6):
    if vmax <= vmin:
        return [float(vmin)]
    span = vmax - vmin
    raw_step = span / max(n - 1, 1)
    mag = 10.0 ** math.floor(math.log10(raw_step))
    norm = raw_step / mag
    if norm < 1.5:
        step = 1.0 * mag
    elif norm < 3:
        step = 2.0 * mag
    elif norm < 7:
        step = 5.0 * mag
    else:
        step = 10.0 * mag
    start = math.floor(vmin / step) * step
    ticks = []
    x = start
    while x <= vmax + step * 0.5:
        ticks.append(round(x, 6))
        x += step
        if len(ticks) > 30:
            break
    return ticks

# ==================== 4. Plot ====================
fig_h = max(14, N_STATES * 0.4 + 6)
fig = plt.figure(figsize=(45, fig_h), facecolor="white")

N_PANEL = len(SECTORS)
gs = fig.add_gridspec(1, N_PANEL, left=0.10, right=0.99,
                      top=0.92, bottom=0.12,
                      wspace=0.16)
axes = [fig.add_subplot(gs[0, i]) for i in range(N_PANEL)]

for ax_i, (sector, light, dark, title) in enumerate(SECTORS):
    ax = axes[ax_i]
    cmap = get_cmap(light, dark)
    ax.set_facecolor("white")

    sub = df[["year", "State", sector]].dropna()

    for s in states:
        pdata = sub[sub["State"] == s].sort_values("year")
        y_pos = state_idx[s]
        for _, row_data in pdata.iterrows():
            c = yr_color(cmap, int(row_data["year"]))
            ax.scatter(row_data[sector], y_pos, color=c, s=100, marker='o',
                       linewidths=0, zorder=3, alpha=0.95)

    if max(YEARS) in YEARS:
        med_last = df.loc[df["year"] == max(YEARS), sector].median()
        med_color = cmap(1.0)
        ax.axvline(med_last, color=med_color, lw=1.8, linestyle="--",
                   zorder=5, alpha=0.85)

    data_max = float(df[sector].max())
    ticks = nice_ticks(0.0, data_max, n=6)

    step_guess = ticks[1] - ticks[0] if len(ticks) > 1 else 1.0
    pad = step_guess * 0.4
    ax.set_xlim(0.0 - pad, ticks[-1] + pad)
    ax.set_ylim(-0.6, N_STATES - 0.4)
    ax.invert_yaxis()

    for spine in ax.spines.values():
        spine.set_visible(True)
        spine.set_linewidth(0.9)
        spine.set_color("#333333")

    ax.tick_params(left=False, labelsize=14)
    ax.set_xlabel("")
    ax.set_yticks([])
    ax.set_xticks(ticks)
    ax.xaxis.set_major_formatter(FuncFormatter(format_xtick))

    ax.set_title(title, fontsize=14, fontfamily="Times New Roman", pad=15)

    cb_ax = ax.inset_axes([0.10, -0.08, 0.80, 0.015])
    norm = mcolors.Normalize(vmin=min(YEARS), vmax=max(YEARS))
    sm = plt.cm.ScalarMappable(cmap=cmap, norm=norm)
    sm.set_array([])
    cb = fig.colorbar(sm, cax=cb_ax, orientation="horizontal")

    valid_cb_ticks = [t for t in CBAR_TICKS if min(YEARS) <= t <= max(YEARS)]
    cb.set_ticks(valid_cb_ticks)
    cb.ax.tick_params(labelsize=14)
    cb.ax.xaxis.set_tick_params(which="both", labelsize=14)
    cb.ax.set_xlabel("")

# ==================== 5. Shared y-axis state labels ====================
gs_pos = gs[0, 0].get_position(fig)
state_ax = fig.add_axes([0.0, gs_pos.y0, gs_pos.x0 - 0.005, gs_pos.height])
state_ax.set_xlim(0, 1)
state_ax.set_ylim(-0.6, N_STATES - 0.4)
state_ax.invert_yaxis()
state_ax.axis("off")

for s in states:
    y = state_idx[s]
    state_ax.text(1.0, y, s,
                  ha="right", va="center",
                  fontsize=14, fontfamily="Times New Roman")

# ==================== 6. Export ====================
out_png = OUT_DIR / "fig1c_policy_stock_timeseries.png"
out_pdf = OUT_DIR / "fig1c_policy_stock_timeseries.pdf"

try:
    plt.savefig(str(out_png), dpi=300, bbox_inches="tight", facecolor="white")
    plt.savefig(str(out_pdf), dpi=300, bbox_inches="tight", facecolor="white")
    print("Saved:", out_png)
    print("Saved:", out_pdf)
except Exception as e:
    print(f"Export failed: {e}")

plt.show()