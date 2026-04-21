# src/drift/psi.py

from __future__ import annotations
import numpy as np


def calculate_psi(reference: np.ndarray, current: np.ndarray, n_bins: int = 10) -> float:
    """
    Compute Population Stability Index (PSI) between a reference distribution
    and a current/production distribution.

    Interpretation:
    - PSI < 0.1   : no significant change
    - 0.1 <= PSI < 0.2 : moderate drift
    - PSI >= 0.2  : significant drift
    """
    reference = np.asarray(reference, dtype=float)
    current = np.asarray(current, dtype=float)

    _, bin_edges = np.histogram(reference, bins=n_bins)
    ref_counts, _ = np.histogram(reference, bins=bin_edges)
    cur_counts, _ = np.histogram(current, bins=bin_edges)

    ref_pct = (ref_counts + 1) / (len(reference) + n_bins)
    cur_pct = (cur_counts + 1) / (len(current) + n_bins)

    psi = np.sum((cur_pct - ref_pct) * np.log(cur_pct / ref_pct))
    return float(psi)


def psi_label(psi_value: float) -> str:
    if psi_value < 0.1:
        return "no significant change"
    if psi_value < 0.2:
        return "moderate drift"
    return "significant drift"