# -*- coding: utf-8 -*-
"""
Figure 5 | Polar heatmap of 7 policy-interaction terms across 18 mortality outcomes.
Coefficients and significance are hard-coded from the Stata regressions (do.do).

Input   : none (coefficients embedded below, sourced from do.do regressions)
Output  : figures/fig5_polar_interactions.{tif,png}
Requirements: matplotlib, numpy, pillow
"""


import os
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image
from matplotlib.ticker import MaxNLocator

BASE = Path(__file__).resolve().parent
OUTDIR = BASE.parent / "figures"
OUTDIR.mkdir(exist_ok=True)

# ==================== Fonts and sizes ====================
FONT_FAMILY_EN = ["Times New Roman"]
FONT_SIZE = 13
RING_LABEL_FS = 10.5
STAR_FONTSIZE = 10
CBAR_TITLE_FS = 13

# ==================== Rows (radius): 7 interaction terms, inner to outer ====================
ROW_GROUPS = [
    ("Policy Cats", "Policy Categories Interactions", ["inter_acc_car", "inter_acc_tra", "inter_car_tra"]),
    ("Gun Types", "Gun Type Interactions", ["hg_both_c", "hg_long_c", "both_long_c"]),
    ("Policy Eff", "Policy Effect Interactions", ["inter_perm_res"]),
]
VARIABLES = [v for _, _, vs in ROW_GROUPS for v in vs]
assert len(VARIABLES) == 7

# Labels use the Acc / Sto / Inf shorthand
VAR_LABELS = {
    "inter_acc_car": "Acc×Sto",
    "inter_acc_tra": "Acc×Inf",
    "inter_car_tra": "Sto×Inf",
    "hg_both_c": "HG×Both",
    "hg_long_c": "HG×Long",
    "both_long_c": "Both×Long",
    "inter_perm_res": "Perm×Res",
}

# ==================== Columns (angle): 18 mortality outcomes ====================
COLUMNS = [
    ("lndeaths_total", "Total"),
    ("lndeaths_male", "Male"),
    ("lndeaths_female", "Female"),
    ("ln_age_0_17", "Age 0–17"),
    ("ln_age_18_24", "Age 18–24"),
    ("ln_age_25_44", "Age 25–44"),
    ("ln_age_45_64", "Age 45–64"),
    ("ln_age_65_plus", "Age 65+"),
    ("ln_race_white", "White"),
    ("ln_race_black", "Black"),
    ("ln_race_aian", "AIAN"),
    ("ln_race_asian_pi", "API"),  
    ("ln_deaths_unintentional", "Unintent."),
    ("ln_deaths_suicide", "Suicide"),
    ("ln_deaths_homicide", "Homicide"),
    ("ln_deaths_undetermined", "Undeter."),
    ("ln_deaths_legal_intervention", "Legal Interv."),
    ("ln_deaths_terrorism", "Terrorism"),
]

# ==================== Coefficient data ====================
DATA = {
    "inter_acc_car": {
        "lndeaths_total": (-0.001, 0), "lndeaths_male": (-0.001, 0), "lndeaths_female": (-0.002, 0),
        "ln_age_0_17": (-0.001, 0), "ln_age_18_24": (-0.003, 2), "ln_age_25_44": (-0.001, 0),
        "ln_age_45_64": (0.002, 2), "ln_age_65_plus": (-0.003, 3), "ln_race_white": (-0.001, 2),
        "ln_race_black": (-0.002, 0), "ln_race_aian": (-0.003, 2), "ln_race_asian_pi": (0.005, 2),
        "ln_deaths_unintentional": (-0.004, 2), "ln_deaths_suicide": (0.000, 0), "ln_deaths_homicide": (-0.007, 3),
        "ln_deaths_undetermined": (0.000, 0), "ln_deaths_legal_intervention": (0.007, 3),
        "ln_deaths_terrorism": (-0.000, 0),
    },
    "inter_acc_tra": {
        "lndeaths_total": (-0.001, 3), "lndeaths_male": (-0.001, 3), "lndeaths_female": (-0.000, 0),
        "ln_age_0_17": (-0.005, 3), "ln_age_18_24": (-0.002, 0), "ln_age_25_44": (-0.001, 0),
        "ln_age_45_64": (-0.001, 2), "ln_age_65_plus": (-0.000, 0), "ln_race_white": (-0.001, 1),
        "ln_race_black": (-0.006, 3), "ln_race_aian": (0.002, 0), "ln_race_asian_pi": (-0.014, 3),
        "ln_deaths_unintentional": (0.002, 0), "ln_deaths_suicide": (-0.001, 3), "ln_deaths_homicide": (0.005, 3),
        "ln_deaths_undetermined": (-0.007, 3), "ln_deaths_legal_intervention": (-0.013, 3),
        "ln_deaths_terrorism": (-0.000, 0),
    },
    "inter_car_tra": {
        "lndeaths_total": (-0.001, 0), "lndeaths_male": (-0.002, 0), "lndeaths_female": (-0.001, 0),
        "ln_age_0_17": (0.003, 0), "ln_age_18_24": (-0.003, 0), "ln_age_25_44": (-0.002, 0),
        "ln_age_45_64": (-0.004, 1), "ln_age_65_plus": (0.005, 0), "ln_race_white": (0.001, 0),
        "ln_race_black": (0.007, 2), "ln_race_aian": (0.000, 0), "ln_race_asian_pi": (0.018, 1),
        "ln_deaths_unintentional": (-0.000, 0), "ln_deaths_suicide": (-0.001, 0), "ln_deaths_homicide": (-0.003, 0),
        "ln_deaths_undetermined": (0.010, 0), "ln_deaths_legal_intervention": (0.002, 0),
        "ln_deaths_terrorism": (0.001, 0),
    },
    "hg_both_c": {
        "lndeaths_total": (-0.003, 3), "lndeaths_male": (-0.003, 3), "lndeaths_female": (-0.001, 0),
        "ln_age_0_17": (-0.002, 3), "ln_age_18_24": (-0.003, 3), "ln_age_25_44": (-0.003, 3),
        "ln_age_45_64": (-0.002, 3), "ln_age_65_plus": (-0.002, 3), "ln_race_white": (-0.003, 3),
        "ln_race_black": (-0.007, 3), "ln_race_aian": (-0.002, 0), "ln_race_asian_pi": (-0.002, 0),
        "ln_deaths_unintentional": (-0.008, 3), "ln_deaths_suicide": (-0.001, 0), "ln_deaths_homicide": (-0.007, 3),
        "ln_deaths_undetermined": (0.005, 1), "ln_deaths_legal_intervention": (0.000, 0),
        "ln_deaths_terrorism": (0.000, 0),
    },
    "hg_long_c": {
        "lndeaths_total": (0.000, 0), "lndeaths_male": (0.000, 0), "lndeaths_female": (-0.007, 2),
        "ln_age_0_17": (-0.002, 1), "ln_age_18_24": (-0.003, 0), "ln_age_25_44": (0.001, 0),
        "ln_age_45_64": (0.002, 1), "ln_age_65_plus": (-0.003, 2), "ln_race_white": (0.000, 0),
        "ln_race_black": (0.002, 0), "ln_race_aian": (0.003, 0), "ln_race_asian_pi": (0.004, 0),
        "ln_deaths_unintentional": (0.001, 0), "ln_deaths_suicide": (-0.001, 0), "ln_deaths_homicide": (-0.003, 0),
        "ln_deaths_undetermined": (-0.002, 0), "ln_deaths_legal_intervention": (-0.002, 0),
        "ln_deaths_terrorism": (0.000, 0),
    },
    "both_long_c": {
        "lndeaths_total": (0.001, 2), "lndeaths_male": (0.001, 2), "lndeaths_female": (0.001, 0),
        "ln_age_0_17": (0.001, 0), "ln_age_18_24": (0.000, 0), "ln_age_25_44": (0.001, 3),
        "ln_age_45_64": (0.001, 1), "ln_age_65_plus": (-0.000, 0), "ln_race_white": (0.001, 1),
        "ln_race_black": (0.002, 1), "ln_race_aian": (-0.002, 0), "ln_race_asian_pi": (-0.002, 0),
        "ln_deaths_unintentional": (0.006, 3), "ln_deaths_suicide": (0.000, 0), "ln_deaths_homicide": (0.004, 2),
        "ln_deaths_undetermined": (-0.005, 1), "ln_deaths_legal_intervention": (-0.002, 0),
        "ln_deaths_terrorism": (-0.000, 0),
    },
    "inter_perm_res": {
        "lndeaths_total": (0.000, 0), "lndeaths_male": (0.000, 0), "lndeaths_female": (-0.002, 1),
        "ln_age_0_17": (-0.001, 0), "ln_age_18_24": (-0.001, 0), "ln_age_25_44": (0.000, 0),
        "ln_age_45_64": (0.002, 2), "ln_age_65_plus": (-0.003, 3), "ln_race_white": (-0.000, 0),
        "ln_race_black": (0.000, 0), "ln_race_aian": (-0.001, 0), "ln_race_asian_pi": (0.004, 0),
        "ln_deaths_unintentional": (0.004, 2), "ln_deaths_suicide": (0.001, 0), "ln_deaths_homicide": (-0.004, 2),
        "ln_deaths_undetermined": (0.003, 1), "ln_deaths_legal_intervention": (0.003, 0),
        "ln_deaths_terrorism": (0.000, 0),
    },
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
        DATA = {}
        for _panel in ("policy_cat_inter", "gun_type_inter", "policy_eff_inter"):
            DATA.update(_coefs[_panel])
        print("[coef] loaded from 01-data/figure_coefficients.csv")
except Exception as _e:
    print(f"[coef] using embedded coefficients ({_e})")


def build_matrices():
    coef = np.full((len(VARIABLES), len(COLUMNS)), np.nan)
    stars = np.zeros_like(coef, dtype=int)
    for i, v in enumerate(VARIABLES):
        d = DATA.get(v, {})
        for j, (key, *_rest) in enumerate(COLUMNS):
            if key in d:
                coef[i, j], stars[i, j] = d[key]
    return coef, stars


# ==================== Export configuration ====================
CBAR_LABEL = "Coefficient"
OUTFILE_STEM = "fig5_polar_interactions"


def _save_fig(fig, path: Path, dpi=300):
    """Save via a temporary file to avoid path-handling issues."""
    fmt = path.suffix.lstrip(".").lower()
    pil_kwargs = {"compression": "tiff_lzw"} if fmt == "tiff" else {}
    tmp_path = path.parent / f"_tmp_save_{os.getpid()}.{fmt}"

    fig.savefig(tmp_path, dpi=dpi, format=fmt, bbox_inches="tight", pil_kwargs=pil_kwargs)
    if path.exists():
        try:
            path.unlink()
        except Exception:
            pass
    os.replace(tmp_path, path)
    return path


def _show_image(path: Path):
    img = Image.open(path)
    try:
        from IPython import get_ipython
        from IPython.display import display
        if get_ipython() is not None:
            display(img)
            return
    except ImportError:
        pass
    img.show()


def plot_polar_heatmap(outdir: Path):
    coef, stars = build_matrices()
    n_r, n_c = coef.shape

    vmax = float(np.ceil(np.nanmax(np.abs(coef)) * 100) / 100)
    if vmax <= 0:
        vmax = 0.01
    cmap = plt.get_cmap("RdBu")

    plt.rcParams.update({
        "font.family": FONT_FAMILY_EN,
        "font.size": FONT_SIZE,
        "axes.unicode_minus": False,
    })

    fig = plt.figure(figsize=(11, 11))
    ax = fig.add_subplot(111, projection="polar")
    ax.set_position([0.02, 0.02, 0.90, 0.84])

    ax.set_theta_zero_location('N')
    ax.set_theta_direction(1)

    gap_units = 3
    unit = 2 * np.pi / (n_c + gap_units)
    width = unit
    gap = gap_units * unit

    theta = width / 2 + width * np.arange(n_c)
    gap_mid = n_c * unit + gap / 2

    r_min = 0.6
    ring_w = 1.0
    r_outer = r_min + n_r * ring_w

    ax.set_rlim(0, r_outer + 1.6)

    # 1. Draw the grid cells
    for i in range(n_r):
        for j in range(n_c):
            v = coef[i, j]
            color = cmap((v + vmax) / (2 * vmax)) if not np.isnan(v) else "#F0F0F0"
            ax.bar(theta[j], ring_w, bottom=r_min + i * ring_w, width=width,
                   color=color, edgecolor="#666666", linewidth=0.4, zorder=2)

            if not np.isnan(v) and stars[i, j] > 0:
                txt = "*" * stars[i, j]
                # Rotate significance stars tangentially
                phi = np.degrees(theta[j]) % 360
                rot_deg = phi
                rot_deg = rot_deg % 360
                if 90 < rot_deg < 270:
                    rot_deg += 180
                rot_deg = (rot_deg + 180) % 360 - 180

                txt_color = "white" if abs(v) > 0.75 * vmax else "black"
                ax.text(theta[j], r_min + i * ring_w + ring_w / 2, txt,
                        ha='center', va='center', rotation=rot_deg,
                        rotation_mode='anchor',
                        fontsize=STAR_FONTSIZE, color=txt_color,
                        fontweight="bold", zorder=3)

    # 2. Central circle
    circ = np.linspace(0, 2 * np.pi, 361)
    ax.plot(circ, np.full_like(circ, r_min), color="#666666", lw=0.6, zorder=4)

    # 3. Outer sector labels (tangential)
    lab_r = r_outer + 0.8  # leave a gap
    for j in range(n_c):
        mid = theta[j]
        phi = np.degrees(mid) % 360

        # Tangential rotation
        rot = phi
        rot = rot % 360
        if 90 < rot < 270:
            rot += 180
        rot = (rot + 180) % 360 - 180
        # -------------------------

        ax.text(mid, lab_r, COLUMNS[j][1],
                ha='center', va='center', rotation=rot, rotation_mode='anchor',
                fontsize=FONT_SIZE, color="black", zorder=5)

    # 4. Interaction labels in the top gap (horizontal)
    lbl_theta = unit * -0.05
    for i in range(n_r):
        ax.text(lbl_theta, r_min + i * ring_w + ring_w / 2,
                VAR_LABELS[VARIABLES[i]],
                ha='left', va='center', rotation=0,
                fontsize=RING_LABEL_FS, color="black", zorder=5)

    # 5. Colour bar
    sm = plt.cm.ScalarMappable(cmap=cmap, norm=plt.Normalize(-vmax, vmax))
    sm.set_array([])

    fig.canvas.draw()
    px, py = ax.transData.transform((gap_mid, r_outer + 0.4))
    cx, cy = px / fig.bbox.width, py / fig.bbox.height
    cb_w, cb_h = 0.22, 0.013

    # Position offset
    cax = fig.add_axes([cx - cb_w / 2 + 0.03, cy - 0.06, cb_w, cb_h])

    cbar = fig.colorbar(sm, cax=cax, orientation='horizontal')
    cbar.ax.tick_params(labelsize=10, length=2.5, pad=2)
    cbar.outline.set_visible(False)
    cbar.locator = MaxNLocator(nbins=5)
    cbar.update_ticks()
    fig.text(cx + 0.03, cy - 0.06 + cb_h + 0.012, CBAR_LABEL, fontsize=CBAR_TITLE_FS,
             ha='center', va='bottom', color="black")

    # Hide polar grid and frame
    ax.spines['polar'].set_visible(False)
    ax.grid(False)
    ax.set_xticks([])
    ax.set_yticks([])

    # ==================== Export ====================
    tif_path = _save_fig(fig, outdir / (OUTFILE_STEM + ".tif"), dpi=300)
    png_path = _save_fig(fig, outdir / (OUTFILE_STEM + ".png"), dpi=200)
    plt.close(fig)
    print(f"Saved: {tif_path}")
    print(f"Saved: {png_path}")
    return tif_path, png_path


if __name__ == "__main__":
    plot_polar_heatmap(OUTDIR)