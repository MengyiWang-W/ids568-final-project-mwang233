from __future__ import annotations

from pathlib import Path
from typing import Dict, List
import json

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt


BASE_DIR = Path(__file__).resolve().parents[2]
VIS_DIR = BASE_DIR / "visualizations"
LOG_DIR = BASE_DIR / "logs"

VIS_DIR.mkdir(parents=True, exist_ok=True)
LOG_DIR.mkdir(parents=True, exist_ok=True)


def calculate_psi(reference: np.ndarray, current: np.ndarray, n_bins: int = 10) -> float:
    """
    Population Stability Index (PSI)

    Interpretation commonly used in the course material:
    - < 0.1   : no significant change
    - 0.1-0.2 : moderate drift
    - > 0.2   : significant drift
    """
    reference = np.asarray(reference, dtype=float)
    current = np.asarray(current, dtype=float)

    _, bin_edges = np.histogram(reference, bins=n_bins)
    ref_counts, _ = np.histogram(reference, bins=bin_edges)
    cur_counts, _ = np.histogram(current, bins=bin_edges)

    # smoothing to avoid divide-by-zero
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


def generate_reference_data(n: int = 1000, seed: int = 42) -> pd.DataFrame:
    """
    Simulated baseline / reference distribution.

    These features are chosen to match the RAG monitoring design:
    - query_length_tokens
    - retrieval_score
    - retrieval_result_count
    - response_length_tokens
    """
    rng = np.random.default_rng(seed)

    df = pd.DataFrame(
        {
            "query_length_tokens": rng.normal(loc=8, scale=2.0, size=n).clip(3, 20),
            "retrieval_score": rng.normal(loc=0.82, scale=0.05, size=n).clip(0.55, 0.99),
            "retrieval_result_count": rng.normal(loc=3.1, scale=0.45, size=n).clip(1, 5),
            "response_length_tokens": rng.normal(loc=48, scale=8, size=n).clip(20, 90),
        }
    )

    return df


def generate_production_windows(n_per_window: int = 250, seed: int = 123) -> Dict[str, pd.DataFrame]:
    """
    Simulated production windows with increasingly drifted distributions.

    We intentionally create drift over time windows to satisfy the project requirement
    for drift visualizations over time windows.
    """
    rng = np.random.default_rng(seed)

    windows = {}

    # Window 1: mild drift
    windows["window_1"] = pd.DataFrame(
        {
            "query_length_tokens": rng.normal(loc=10, scale=2.2, size=n_per_window).clip(3, 25),
            "retrieval_score": rng.normal(loc=0.79, scale=0.06, size=n_per_window).clip(0.45, 0.99),
            "retrieval_result_count": rng.normal(loc=3.0, scale=0.50, size=n_per_window).clip(0, 5),
            "response_length_tokens": rng.normal(loc=55, scale=10, size=n_per_window).clip(20, 120),
        }
    )

    # Window 2: moderate drift
    windows["window_2"] = pd.DataFrame(
        {
            "query_length_tokens": rng.normal(loc=13, scale=2.8, size=n_per_window).clip(4, 35),
            "retrieval_score": rng.normal(loc=0.75, scale=0.07, size=n_per_window).clip(0.35, 0.99),
            "retrieval_result_count": rng.normal(loc=2.8, scale=0.65, size=n_per_window).clip(0, 5),
            "response_length_tokens": rng.normal(loc=62, scale=12, size=n_per_window).clip(20, 140),
        }
    )

    # Window 3: significant drift
    windows["window_3"] = pd.DataFrame(
        {
            "query_length_tokens": rng.normal(loc=17, scale=3.5, size=n_per_window).clip(5, 45),
            "retrieval_score": rng.normal(loc=0.69, scale=0.08, size=n_per_window).clip(0.25, 0.99),
            "retrieval_result_count": rng.normal(loc=2.5, scale=0.8, size=n_per_window).clip(0, 5),
            "response_length_tokens": rng.normal(loc=72, scale=14, size=n_per_window).clip(20, 170),
        }
    )

    return windows


def compute_window_psis(reference_df: pd.DataFrame, windows: Dict[str, pd.DataFrame]) -> pd.DataFrame:
    features = list(reference_df.columns)
    rows: List[Dict[str, object]] = []

    for window_name, prod_df in windows.items():
        for feature in features:
            psi_value = calculate_psi(reference_df[feature].values, prod_df[feature].values)
            rows.append(
                {
                    "window": window_name,
                    "feature": feature,
                    "psi": round(psi_value, 4),
                    "interpretation": psi_label(psi_value),
                    "reference_mean": round(float(reference_df[feature].mean()), 4),
                    "production_mean": round(float(prod_df[feature].mean()), 4),
                }
            )

    return pd.DataFrame(rows)


def save_summary_json(reference_df: pd.DataFrame, windows: Dict[str, pd.DataFrame], psi_df: pd.DataFrame) -> None:
    out = {
        "reference_summary": {
            col: {
                "mean": round(float(reference_df[col].mean()), 4),
                "std": round(float(reference_df[col].std()), 4),
            }
            for col in reference_df.columns
        },
        "production_windows_summary": {
            window_name: {
                col: {
                    "mean": round(float(df[col].mean()), 4),
                    "std": round(float(df[col].std()), 4),
                }
                for col in df.columns
            }
            for window_name, df in windows.items()
        },
        "psi_results": psi_df.to_dict(orient="records"),
    }

    with open(LOG_DIR / "drift_summary.json", "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)


def plot_time_window_psi(psi_df: pd.DataFrame) -> None:
    """
    Plot PSI over time windows for each feature.
    """
    features = psi_df["feature"].unique()

    plt.figure(figsize=(10, 6))
    for feature in features:
        subset = psi_df[psi_df["feature"] == feature].copy()
        plt.plot(subset["window"], subset["psi"], marker="o", label=feature)

    plt.axhline(0.1, linestyle="--")
    plt.axhline(0.2, linestyle="--")
    plt.title("Feature Drift (PSI) Across Production Time Windows")
    plt.xlabel("Production Window")
    plt.ylabel("PSI")
    plt.legend()
    plt.tight_layout()
    plt.savefig(VIS_DIR / "drift_time_windows.png", dpi=200)
    plt.close()


def plot_reference_vs_latest(reference_df: pd.DataFrame, latest_df: pd.DataFrame) -> None:
    """
    Distribution comparison for the most important feature:
    query_length_tokens
    """
    plt.figure(figsize=(10, 6))
    plt.hist(reference_df["query_length_tokens"], bins=20, alpha=0.7, label="reference")
    plt.hist(latest_df["query_length_tokens"], bins=20, alpha=0.7, label="production_window_3")
    plt.title("Reference vs Production Query Length Distribution")
    plt.xlabel("Query Length (tokens)")
    plt.ylabel("Count")
    plt.legend()
    plt.tight_layout()
    plt.savefig(VIS_DIR / "drift_query_length_distribution.png", dpi=200)
    plt.close()


def plot_retrieval_score_shift(reference_df: pd.DataFrame, latest_df: pd.DataFrame) -> None:
    plt.figure(figsize=(10, 6))
    plt.hist(reference_df["retrieval_score"], bins=20, alpha=0.7, label="reference")
    plt.hist(latest_df["retrieval_score"], bins=20, alpha=0.7, label="production_window_3")
    plt.title("Reference vs Production Retrieval Score Distribution")
    plt.xlabel("Retrieval Score")
    plt.ylabel("Count")
    plt.legend()
    plt.tight_layout()
    plt.savefig(VIS_DIR / "drift_retrieval_score_distribution.png", dpi=200)
    plt.close()


def print_console_summary(psi_df: pd.DataFrame) -> None:
    print("=== Drift Detection Summary ===")
    print(psi_df.pivot(index="feature", columns="window", values="psi"))
    print("\nMost drifted features by latest window:")
    latest = psi_df[psi_df["window"] == "window_3"].sort_values("psi", ascending=False)
    print(latest[["feature", "psi", "interpretation", "reference_mean", "production_mean"]].to_string(index=False))


def main() -> None:
    reference_df = generate_reference_data()
    windows = generate_production_windows()

    psi_df = compute_window_psis(reference_df, windows)
    save_summary_json(reference_df, windows, psi_df)

    plot_time_window_psi(psi_df)
    plot_reference_vs_latest(reference_df, windows["window_3"])
    plot_retrieval_score_shift(reference_df, windows["window_3"])

    print_console_summary(psi_df)

    print("\nSaved files:")
    print(f"- {LOG_DIR / 'drift_summary.json'}")
    print(f"- {VIS_DIR / 'drift_time_windows.png'}")
    print(f"- {VIS_DIR / 'drift_query_length_distribution.png'}")
    print(f"- {VIS_DIR / 'drift_retrieval_score_distribution.png'}")


if __name__ == "__main__":
    main()