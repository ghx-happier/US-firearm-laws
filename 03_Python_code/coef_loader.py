# -*- coding: utf-8 -*-
"""Load machine-readable coefficients produced by export_coefficients.py.

If 01-data/figure_coefficients.csv is absent, callers fall back to their
embedded coefficients, so the plotting scripts remain backwards compatible.
"""

from pathlib import Path
import pandas as pd

BASE = Path(__file__).resolve().parent
CSV = BASE.parent / "01-data" / "figure_coefficients.csv"


def load():
    """Return {panel: {variable: {outcome: (coef, stars)}}} or None if missing."""
    if not CSV.exists():
        return None
    df = pd.read_csv(CSV)
    panels = {}
    for panel, g in df.groupby("panel"):
        d = {}
        for _, r in g.iterrows():
            d.setdefault(r.variable, {})[r.outcome] = (float(r.coef), int(r.stars))
        panels[panel] = d
    return panels
