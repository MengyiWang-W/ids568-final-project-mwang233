from __future__ import annotations

import json
import math
import random
from pathlib import Path
from statistics import mean, variance
from typing import Dict, List, Any

from experiment_config import EXPERIMENT_CONFIG

BASE_DIR = Path(__file__).resolve().parents[2]
LOG_DIR = BASE_DIR / "logs"
OUTPUT_PATH = LOG_DIR / "ab_test_results.json"


def simulate_request(variant: dict) -> dict:
    """
    Simulate one request outcome for a given variant.

    Variant A:
      lower latency, lower success rate
    Variant B:
      higher latency, higher success rate
    """
    chunk_size = variant["chunk_size"]

    latency_ranges = {
        256: (50, 120),
        512: (200, 500),
    }
    low, high = latency_ranges.get(chunk_size, (100, 300))
    latency = random.uniform(low, high)

    if chunk_size == 256:
        success_prob = 0.80
    elif chunk_size == 512:
        success_prob = 0.85
    else:
        success_prob = 0.75

    success = random.random() < success_prob

    return {
        "latency": latency,
        "success": success
    }


def run_ab_test(n: int = 300) -> dict:
    config = EXPERIMENT_CONFIG
    results = {"A": [], "B": []}

    for _ in range(n):
        variant_key = random.choices(
            ["A", "B"],
            weights=[
                config["traffic_split"]["A"],
                config["traffic_split"]["B"]
            ]
        )[0]

        variant = config["variants"][variant_key]
        results[variant_key].append(simulate_request(variant))

    return results


def z_value_for_confidence(confidence: float) -> float:
    if confidence == 0.95:
        return 1.96
    if confidence == 0.90:
        return 1.645
    if confidence == 0.99:
        return 2.576
    return 1.96


def normal_cdf(x: float) -> float:
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


def ci_for_mean(values: List[float], confidence: float = 0.95) -> Dict[str, float]:
    n = len(values)
    m = mean(values)
    if n <= 1:
        return {"mean": m, "lower": m, "upper": m}

    sample_var = variance(values)
    se = math.sqrt(sample_var / n)
    z = z_value_for_confidence(confidence)
    margin = z * se
    return {
        "mean": m,
        "lower": m - margin,
        "upper": m + margin
    }


def ci_for_proportion(successes: int, total: int, confidence: float = 0.95) -> Dict[str, float]:
    if total == 0:
        return {"rate": 0.0, "lower": 0.0, "upper": 0.0}

    p = successes / total
    z = z_value_for_confidence(confidence)
    se = math.sqrt((p * (1 - p)) / total)
    margin = z * se
    return {
        "rate": p,
        "lower": max(0.0, p - margin),
        "upper": min(1.0, p + margin)
    }


def two_proportion_z_test(successes_a: int, total_a: int, successes_b: int, total_b: int) -> Dict[str, float]:
    p_a = successes_a / total_a
    p_b = successes_b / total_b
    pooled = (successes_a + successes_b) / (total_a + total_b)
    se = math.sqrt(pooled * (1 - pooled) * ((1 / total_a) + (1 / total_b)))

    if se == 0:
        return {"z_stat": 0.0, "p_value_two_sided": 1.0, "difference": p_b - p_a}

    z_stat = (p_b - p_a) / se
    p_value = 2 * (1 - normal_cdf(abs(z_stat)))
    return {
        "z_stat": z_stat,
        "p_value_two_sided": p_value,
        "difference": p_b - p_a
    }


def welch_t_style_interval(values_a: List[float], values_b: List[float], confidence: float = 0.95) -> Dict[str, float]:
    """
    Approximate CI for difference in means using normal critical value.
    This is sufficient for a simulation/report setting without SciPy.
    """
    n_a = len(values_a)
    n_b = len(values_b)
    m_a = mean(values_a)
    m_b = mean(values_b)

    if n_a <= 1 or n_b <= 1:
        diff = m_b - m_a
        return {"difference": diff, "lower": diff, "upper": diff}

    var_a = variance(values_a)
    var_b = variance(values_b)
    se = math.sqrt(var_a / n_a + var_b / n_b)
    z = z_value_for_confidence(confidence)
    diff = m_b - m_a
    margin = z * se

    return {
        "difference": diff,
        "lower": diff - margin,
        "upper": diff + margin
    }


def summarize(results: dict) -> dict:
    summary: Dict[str, Any] = {}
    per_variant_raw: Dict[str, Dict[str, List[float]]] = {}

    for variant, records in results.items():
        latencies = [r["latency"] for r in records]
        successes = [1 if r["success"] else 0 for r in records]
        success_count = sum(successes)

        per_variant_raw[variant] = {
            "latencies": latencies,
            "successes": successes
        }

        latency_ci = ci_for_mean(latencies, confidence=0.95)
        success_ci = ci_for_proportion(success_count, len(records), confidence=0.95)

        summary[variant] = {
            "avg_latency": latency_ci["mean"],
            "latency_ci_95": {
                "lower": latency_ci["lower"],
                "upper": latency_ci["upper"]
            },
            "success_rate": success_ci["rate"],
            "success_rate_ci_95": {
                "lower": success_ci["lower"],
                "upper": success_ci["upper"]
            },
            "success_count": success_count,
            "total_requests": len(records)
        }

    a_success = summary["A"]["success_count"]
    b_success = summary["B"]["success_count"]
    a_total = summary["A"]["total_requests"]
    b_total = summary["B"]["total_requests"]

    prop_test = two_proportion_z_test(a_success, a_total, b_success, b_total)
    latency_diff_ci = welch_t_style_interval(
        per_variant_raw["A"]["latencies"],
        per_variant_raw["B"]["latencies"],
        confidence=0.95
    )

    recommendation = "run_more_data"
    if prop_test["p_value_two_sided"] < 0.05 and prop_test["difference"] > 0:
        recommendation = "ship_B_if_quality_is_priority"
    elif prop_test["p_value_two_sided"] < 0.05 and prop_test["difference"] < 0:
        recommendation = "ship_A"
    else:
        recommendation = "run_more_data"

    return {
        "experiment_name": EXPERIMENT_CONFIG["experiment_name"],
        "total_requests": a_total + b_total,
        "variants": summary,
        "statistical_evaluation": {
            "success_rate_difference_B_minus_A": prop_test["difference"],
            "two_proportion_z_stat": prop_test["z_stat"],
            "two_sided_p_value": prop_test["p_value_two_sided"],
            "latency_difference_ci_95_B_minus_A": {
                "difference": latency_diff_ci["difference"],
                "lower": latency_diff_ci["lower"],
                "upper": latency_diff_ci["upper"]
            }
        },
        "recommendation": recommendation
    }


def main() -> None:
    random.seed(42)

    print("=== Running A/B Test Simulation ===")

    results = run_ab_test(n=300)
    summary = summarize(results)

    LOG_DIR.mkdir(parents=True, exist_ok=True)
    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)

    print("\n=== A/B Test Summary ===")
    for variant, stats in summary["variants"].items():
        print(f"\nVariant {variant}:")
        print(f"  Avg latency: {stats['avg_latency']:.2f}")
        print(
            f"  Latency 95% CI: "
            f"[{stats['latency_ci_95']['lower']:.2f}, {stats['latency_ci_95']['upper']:.2f}]"
        )
        print(f"  Success rate: {stats['success_rate']:.2%}")
        print(
            f"  Success rate 95% CI: "
            f"[{stats['success_rate_ci_95']['lower']:.2%}, {stats['success_rate_ci_95']['upper']:.2%}]"
        )
        print(f"  Total requests: {stats['total_requests']}")

    se = summary["statistical_evaluation"]
    print("\n=== Statistical Evaluation ===")
    print(f"Success-rate difference (B - A): {se['success_rate_difference_B_minus_A']:.4f}")
    print(f"Two-proportion z-stat: {se['two_proportion_z_stat']:.4f}")
    print(f"Two-sided p-value: {se['two_sided_p_value']:.6f}")
    print(
        "Latency difference 95% CI (B - A): "
        f"[{se['latency_difference_ci_95_B_minus_A']['lower']:.2f}, "
        f"{se['latency_difference_ci_95_B_minus_A']['upper']:.2f}]"
    )

    print(f"\nRecommendation: {summary['recommendation']}")
    print(f"\nSaved to: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()