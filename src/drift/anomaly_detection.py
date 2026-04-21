from __future__ import annotations

from pathlib import Path
import json
import matplotlib.pyplot as plt


BASE_DIR = Path(__file__).resolve().parents[2]
LOG_DIR = BASE_DIR / "logs"
VIS_DIR = BASE_DIR / "visualizations"

LOG_DIR.mkdir(parents=True, exist_ok=True)
VIS_DIR.mkdir(parents=True, exist_ok=True)

MONITORING_LOG = LOG_DIR / "monitoring_log.json"
OUTPUT_JSON = LOG_DIR / "anomaly_summary.json"
OUTPUT_PLOT = VIS_DIR / "anomaly_flags.png"


def load_json_lines(path: Path) -> list[dict]:
    if not path.exists():
        raise RuntimeError(f"Missing monitoring log: {path}")

    rows = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def detect_anomalies(rows: list[dict]) -> dict:
    flagged = []

    for i, row in enumerate(rows):
        reasons = []

        latency = float(row.get("end_to_end_latency_sec", 0))
        retrieval_count = int(row.get("retrieval_result_count", 0))
        failure_type = row.get("failure_type", "none")
        query_len = int(row.get("query_length_tokens", 0))

        if latency > 500:
            reasons.append("high_latency")

        if retrieval_count <= 1:
            reasons.append("low_retrieval_result_count")

        if failure_type != "none":
            reasons.append("error_case")

        if query_len >= 15:
            reasons.append("long_query")

        if reasons:
            flagged.append(
                {
                    "index": i,
                    "query": row.get("query", ""),
                    "latency": latency,
                    "retrieval_result_count": retrieval_count,
                    "failure_type": failure_type,
                    "query_length_tokens": query_len,
                    "reasons": reasons
                }
            )

    summary = {
        "total_records": len(rows),
        "flagged_records": len(flagged),
        "flag_rate": (len(flagged) / len(rows)) if rows else 0.0,
        "flags": flagged[:50]
    }
    return summary


def save_plot(rows: list[dict], summary: dict) -> None:
    latencies = [float(r.get("end_to_end_latency_sec", 0)) for r in rows]
    flags = set(f["index"] for f in summary["flags"])

    plt.figure(figsize=(10, 5))
    xs = list(range(len(latencies)))
    ys = latencies

    normal_x = [x for x in xs if x not in flags]
    normal_y = [ys[x] for x in normal_x]

    flagged_x = [x for x in xs if x in flags]
    flagged_y = [ys[x] for x in flagged_x]

    plt.scatter(normal_x, normal_y, label="normal")
    plt.scatter(flagged_x, flagged_y, label="flagged")
    plt.axhline(500, linestyle="--", label="latency threshold")
    plt.xlabel("Request Index")
    plt.ylabel("End-to-End Latency (sec)")
    plt.title("Anomaly Flags from Monitoring Log")
    plt.legend()
    plt.tight_layout()
    plt.savefig(OUTPUT_PLOT)
    plt.close()


def main() -> None:
    rows = load_json_lines(MONITORING_LOG)
    summary = detect_anomalies(rows)

    with open(OUTPUT_JSON, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)

    save_plot(rows, summary)

    print("=== Anomaly Detection Summary ===")
    print(f"Total records: {summary['total_records']}")
    print(f"Flagged records: {summary['flagged_records']}")
    print(f"Flag rate: {summary['flag_rate']:.2%}")
    print("Saved files:")
    print(f"- {OUTPUT_JSON}")
    print(f"- {OUTPUT_PLOT}")


if __name__ == "__main__":
    main()