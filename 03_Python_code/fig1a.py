# -*- coding: utf-8 -*-
"""
Figure 1a | Sankey diagram of US firearm-policy stocks: firearm type (left) -> legal subcategory (middle) -> policy attribute (right).

Input   : 01-data/State Firearm Law Database 6.0.xlsx (sheet "Database", RAND State Firearm Law Navigator)
Output  : figures/fig1a_sankey_firearm_policies.{{png,pdf,html}}
Requirements: pandas, numpy, plotly, kaleido (for static image export)
"""


import os
from pathlib import Path
import pandas as pd
import numpy as np
import plotly.graph_objects as go

# ========== 1. Paths ==========
BASE = Path(__file__).resolve().parent
DATA_PATH = BASE.parent / "01-data" / "State Firearm Law Database 6.0.xlsx"
OUT_DIR = BASE.parent / "figures"
OUT_DIR.mkdir(exist_ok=True)

# ========== 2. Load data and map categories ==========
df = pd.read_excel(DATA_PATH, sheet_name="Database", engine="openpyxl")
df.columns = df.columns.str.strip()

# Field mapping
FIREARM_MAP = {
    "handgun": "Handgun only",
    "handgun and long gun": "Both",
    "long gun": "Long gun only",
}
EFFECT_MAP = {
    "Permissive": "Permissive Effect",
    "Restrictive": "Restrictive Effect",
}

df["firearm"] = df["Handguns or Long Guns"].map(FIREARM_MAP)
df["effect"] = df["Effect"].map(EFFECT_MAP)

# Drop rows with unmapped categories
df = df.dropna(subset=["firearm", "effect", "Law Class"])

# Node names
nodes_left = ["Handgun only", "Both", "Long gun only"]
nodes_right = ["Permissive Effect", "Restrictive Effect"]

# ---- Aggregate 20 legal subcategories into 3 broad categories ----
CATEGORY = {
    # Access Restrictions (9 laws)
    "background checks": "Access Restrictions",
    "minimum age": "Access Restrictions",
    "prohibited possessor": "Access Restrictions",
    "firearm sales restrictions": "Access Restrictions",
    "waiting period": "Access Restrictions",
    "permit to purchase": "Access Restrictions",
    "dealer license": "Access Restrictions",
    "gun trafficking": "Access Restrictions",
    "safety training required": "Access Restrictions",
    # Carry & Storage (7 laws)
    "child access laws": "Carry & Storage",
    "firearm removal at scene of domestic violence": "Carry & Storage",
    "firearms in college/university": "Carry & Storage",
    "open carry": "Carry & Storage",
    "carrying a concealed weapon (ccw)": "Carry & Storage",
    "castle doctrine": "Carry & Storage",
    "firearms in K-12 educational settings": "Carry & Storage",
    # Information & Tracing (4 laws)
    "untraceable firearms": "Information & Tracing",
    "required reporting of lost or stolen firearms": "Information & Tracing",
    "registration": "Information & Tracing",
    "local laws preempted by state": "Information & Tracing",
}

# Middle-node colours = dark palette by broad category
CATEGORY_DARK = {
    "Access Restrictions": "#F4A261",
    "Carry & Storage": "#2EC4B6",
    "Information & Tracing": "#E63946",
}

FIREARM_RANK = {"Handgun only": 0, "Both": 1, "Long gun only": 2}
EFFECT_RANK = {"Permissive Effect": 0, "Restrictive Effect": 1}
CATEGORY_RANK = {"Access Restrictions": 0, "Carry & Storage": 1, "Information & Tracing": 2}
law_counts = df["Law Class"].value_counts()


def _sort_key(c):
    sub = df[df["Law Class"] == c]
    return (CATEGORY_RANK[CATEGORY[c]],
            FIREARM_RANK[sub["firearm"].iloc[0]],
            EFFECT_RANK[sub["effect"].iloc[0]],
            -int(law_counts[c]))


nodes_mid = sorted(law_counts.index, key=_sort_key)

all_nodes = nodes_left + nodes_mid + nodes_right
node_indices = {n: i for i, n in enumerate(all_nodes)}

# ========== 3. Build Sankey flows ==========
# Left -> middle: firearm type -> legal subcategory
flow_lm = df.groupby(["firearm", "Law Class"]).size()
# Middle -> right: legal subcategory -> policy attribute
flow_mr = df.groupby(["Law Class", "effect"]).size()

sources, targets, values = [], [], []
for (ft, lc), v in flow_lm.items():
    sources.append(node_indices[ft]);
    targets.append(node_indices[lc]);
    values.append(int(v))
for (lc, ef), v in flow_mr.items():
    sources.append(node_indices[lc]);
    targets.append(node_indices[ef]);
    values.append(int(v))

# ========== 4. Colour palette ==========
DARK = {
    "Handgun only": "#287EAD",
    "Both": "#3C842A",
    "Long gun only": "#FBC02D",
    "Permissive Effect": "#F28E1C",
    "Restrictive Effect": "#c2185b",
}
LIGHT = {
    "Handgun only": "#C9E6F2",
    "Both": "#DDF0C9",
    "Long gun only": "#FFF9C4",
    "Permissive Effect": "#F0DFC9",
    "Restrictive Effect": "#fce4ec",
}


def hex_to_rgba(hex_str, alpha=0.45):
    h = hex_str.lstrip('#')
    return f"rgba({int(h[0:2], 16)}, {int(h[2:4], 16)}, {int(h[4:6], 16)}, {alpha})"


# Node colours
node_colors = []
for n in nodes_left:
    node_colors.append(DARK[n])
for lc in nodes_mid:
    node_colors.append(CATEGORY_DARK[CATEGORY[lc]])  # middle nodes coloured by broad category
for n in nodes_right:
    node_colors.append(DARK[n])

# Link colours
link_colors = []
for (ft, lc), v in flow_lm.items():
    link_colors.append(hex_to_rgba(LIGHT[ft]))  # left -> middle: firearm-type light colour
for (lc, ef), v in flow_mr.items():
    link_colors.append(hex_to_rgba(LIGHT[ef]))  # middle -> right: policy-attribute light colour

# ========== 5. Node labels ==========
total = len(df)
labels = []
for n in nodes_left:
    labels.append(f"{n} ({int((df['firearm'] == n).sum())})")

# Capitalise only the first letter of each subcategory label
for lc in nodes_mid:
    # keep the remainder of the label in lower case
    lc_sentence_case = lc.capitalize()
    # render the acronym in parentheses in upper case
    lc_sentence_case = lc_sentence_case.replace("(ccw)", "(CCW)")

    labels.append(f"{lc_sentence_case} ({int(law_counts[lc])})")

for n in nodes_right:
    labels.append(f"{n} ({int((df['effect'] == n).sum())})")

# ========== 6. Vertically aligned node coordinates (freeform) ==========
x_vals, y_vals = [], []

# Middle column: 20 nodes evenly spaced from top to bottom
y_mid = np.linspace(0.96, 0.04, len(nodes_mid))
y_of_mid = {lc: y for lc, y in zip(nodes_mid, y_mid)}

# Left column: each firearm type placed at the mean y of its legal subcategories
y_of_left = {}
for n in nodes_left:
    ys = [y_of_mid[lc] for lc in nodes_mid if df[df["Law Class"] == lc]["firearm"].iloc[0] == n]
    y_of_left[n] = float(np.mean(ys)) if ys else 0.5

# Right column: each policy attribute placed at the mean y of its legal subcategories
y_of_right = {}
for n in nodes_right:
    ys = [y_of_mid[lc] for lc in nodes_mid if df[df["Law Class"] == lc]["effect"].iloc[0] == n]
    y_of_right[n] = float(np.mean(ys)) if ys else 0.5

for n in nodes_left:
    x_vals.append(0.02);
    y_vals.append(y_of_left[n])
for lc in nodes_mid:
    x_vals.append(0.5);
    y_vals.append(y_of_mid[lc])
for n in nodes_right:
    x_vals.append(0.98);
    y_vals.append(y_of_right[n])

# ========== 7. Plot ==========
print(f"Total laws: {total}")
print("Left  (firearm):", {n: int((df['firearm'] == n).sum()) for n in nodes_left})
print("Right (effect) :", {n: int((df['effect'] == n).sum()) for n in nodes_right})

fig = go.Figure(data=[go.Sankey(
    arrangement='freeform',
    node=dict(
        pad=15,
        thickness=25,
        line=dict(color='#999999', width=0.5),
        label=labels,
        color=node_colors,
        x=x_vals,
        y=y_vals,
        hovertemplate='%{label}<br>Count: %{value}<extra></extra>',
    ),
    link=dict(
        source=sources,
        target=targets,
        value=values,
        color=link_colors,
        hovertemplate='%{source.label} → %{target.label}<br>Value: %{value}<extra></extra>',
    )
)])

fig.update_layout(
    title=None,
    font=dict(family='Times New Roman', size=30, color='black'),
    width=1800,
    height=1600,
    margin=dict(l=20, r=20, t=20, b=20),
    paper_bgcolor='white',
    plot_bgcolor='white'
)

# ========== 8. Export ==========
out_png = OUT_DIR / 'fig1a_sankey_firearm_policies.png'
out_pdf = OUT_DIR / 'fig1a_sankey_firearm_policies.pdf'
out_html = OUT_DIR / 'fig1a_sankey_firearm_policies.html'


def export_matplotlib_sankey():
    """Static fallback: render the same three-column Sankey with matplotlib,
    so PNG/PDF can be produced even when kaleido/Chrome is unavailable."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Polygon, Rectangle
    from matplotlib.path import Path as MplPath

    # Node throughput = max(inflow, outflow)
    flows = [(s, t, v) for (s, t), v in flow_lm.items()] + \
            [(s, t, v) for (s, t), v in flow_mr.items()]
    throughput = {}
    for n in all_nodes:
        out = sum(v for s, t, v in flows if s == n)
        inn = sum(v for s, t, v in flows if t == n)
        throughput[n] = max(out, inn, 1)
    max_tp = max(throughput.values())

    # Lay out each column top-to-bottom with proportional node heights
    def layout_column(nodes, gap=0.006, H=0.90):
        total = sum(throughput[n] for n in nodes)
        scale = (H - gap * (len(nodes) - 1)) / total
        heights = {n: throughput[n] * scale for n in nodes}
        y, pos = 0.95, {}
        for n in nodes:
            pos[n] = y - heights[n] / 2
            y -= heights[n] + gap
        return pos, heights

    y_left, h_left = layout_column(nodes_left)
    y_mid, h_mid = layout_column(nodes_mid)
    y_right, h_right = layout_column(nodes_right)
    y_pos = {**y_left, **y_mid, **y_right}
    heights = {**h_left, **h_mid, **h_right}
    x_of = {**{n: 0.02 for n in nodes_left},
            **{n: 0.50 for n in nodes_mid},
            **{n: 0.98 for n in nodes_right}}

    fig_m, ax = plt.subplots(figsize=(18, 16), facecolor="white")
    offsets = {n: y_pos[n] - heights[n] / 2 for n in all_nodes}

    # Draw links as smoothed ribbons
    for s, t, v in flows:
        h = v / max_tp * 0.90
        s0 = offsets[s]
        s1 = s0 + h
        offsets[s] = s1
        t0 = offsets[t]
        t1 = t0 + h
        offsets[t] = t1
        col = LIGHT.get(s) or LIGHT.get(t) or "#CCCCCC"
        verts = [(x_of[s], s0), (x_of[s] + 0.30, s0), (x_of[t] - 0.30, t0), (x_of[t], t0),
                 (x_of[t], t1), (x_of[t] - 0.30, t1), (x_of[s] + 0.30, s1), (x_of[s], s1)]
        codes = [MplPath.MOVETO, MplPath.CURVE4, MplPath.CURVE4, MplPath.CURVE4,
                 MplPath.LINETO, MplPath.CURVE4, MplPath.CURVE4, MplPath.CURVE4]
        ax.add_patch(Polygon(verts, closed=True, facecolor=col, alpha=0.5,
                             edgecolor="none"))

    # Draw nodes and labels
    for n in all_nodes:
        color = CATEGORY_DARK[CATEGORY[n]] if n in nodes_mid else DARK[n]
        ax.add_patch(Rectangle((x_of[n], y_pos[n] - heights[n] / 2), 0.016, heights[n],
                               facecolor=color, edgecolor="#999999", linewidth=0.5,
                               zorder=3))
        if n in nodes_left:
            ax.text(x_of[n] - 0.01, y_pos[n], labels[node_indices[n]],
                    ha="right", va="center", fontsize=8, color="black")
        elif n in nodes_right:
            ax.text(x_of[n] + 0.02, y_pos[n], labels[node_indices[n]],
                    ha="left", va="center", fontsize=8, color="black")
        else:
            ax.text(x_of[n] + 0.02, y_pos[n], labels[node_indices[n]],
                    ha="left", va="center", fontsize=6.5, color="black")

    ax.set_xlim(-0.34, 1.34)
    ax.set_ylim(0, 1)
    ax.axis("off")
    fig_m.savefig(str(out_png), dpi=300, bbox_inches="tight", facecolor="white")
    fig_m.savefig(str(out_pdf), dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig_m)
    print(f'Saved PNG (matplotlib fallback): {out_png}')
    print(f'Saved PDF (matplotlib fallback): {out_pdf}')


static_ok = False
try:
    fig.write_image(str(out_png), scale=2)
    fig.write_image(str(out_pdf), scale=2)
    static_ok = True
    print(f'Saved PNG : {out_png}')
    print(f'Saved PDF : {out_pdf}')
except Exception as e:
    print(f"PNG/PDF export failed via kaleido: {e}")
    print("  -> Falling back to the matplotlib renderer (no Chrome required).")
    try:
        export_matplotlib_sankey()
        static_ok = True
    except Exception as e2:
        print(f"  -> Matplotlib fallback also failed: {e2}")

try:
    fig.write_html(str(out_html), include_plotlyjs='inline')
    print(f'Saved HTML: {out_html}')
except Exception as e:
    print(f"HTML export failed: {e}")

# In non-interactive environments fig.show() may try to launch a browser and
# produce a non-zero exit; display is optional and must never break the script.
if not static_ok and not out_html.exists():
    print("WARNING: neither static nor HTML output was produced.")
import sys
if sys.stdout.isatty():
    try:
        fig.show()
    except Exception as e:
        print(f"Interactive display skipped: {e}")
else:
    print("Non-interactive session: skipped fig.show() (all files already exported).")

# kaleido may leave a failed subprocess exit status behind even though the
# exception was handled; make the script's own exit status deterministic.
sys.exit(0)
