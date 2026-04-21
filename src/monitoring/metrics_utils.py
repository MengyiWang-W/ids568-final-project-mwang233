from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List
import json
import random
from datetime import datetime, timezone

BASE_DIR = Path(__file__).resolve().parents[2]
LOG_DIR = BASE_DIR / "logs"


def _safe_load_json(path: Path, default: Any) -> Any:
    if not path.exists():
        return default
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def _token_count(text: str) -> int:
    if not text:
        return 0
    return len(text.split())


def load_rag_eval_results() -> Dict[str, Any]:
    return _safe_load_json(LOG_DIR / "rag_eval_results.json", {})


def load_agent_run_summary() -> List[Dict[str, Any]]:
    return _safe_load_json(LOG_DIR / "agent_run_summary.json", [])


def build_baseline_samples() -> List[Dict[str, Any]]:
    """
    Build a synthetic-traffic baseline from existing Milestone 6 artifacts.

    Source 1:
      logs/rag_eval_results.json
    Source 2:
      logs/agent_run_summary.json

    These become telemetry seeds for monitoring simulation.
    """
    rag_data = load_rag_eval_results()
    agent_summary = load_agent_run_summary()

    samples: List[Dict[str, Any]] = []

    rag_results = rag_data.get("results", [])
    rag_summary = rag_data.get("summary", {})

    avg_retrieval = float(rag_summary.get("avg_retrieval_latency_sec", 0.02) or 0.02)
    avg_generation = float(rag_summary.get("avg_generation_latency_sec", 1.0) or 1.0)

    for item in rag_results:
        retrieved = item.get("retrieved", [])
        answer = item.get("answer", "")
        query = item.get("query", "")

        samples.append(
            {
                "query": query,
                "query_length_tokens": _token_count(query),
                "retrieval_latency_sec": float(item.get("retrieval_latency_sec", avg_retrieval) or avg_retrieval),
                "generation_latency_sec": float(item.get("generation_latency_sec", avg_generation) or avg_generation),
                "end_to_end_latency_sec": float(item.get("end_to_end_latency_sec", avg_retrieval + avg_generation) or (avg_retrieval + avg_generation)),
                "retrieval_result_count": len(retrieved),
                "empty_retrieval": 1 if len(retrieved) == 0 else 0,
                "response_length_tokens": _token_count(answer),
                "failure_type": item.get("failure_type", "none"),
                "source": "rag_eval_results"
            }
        )

    for item in agent_summary:
        task = item.get("task", "")
        total_latency = float(item.get("total_latency_sec", avg_generation) or avg_generation)
        failure_type = item.get("failure_type", "none")

        samples.append(
            {
                "query": task,
                "query_length_tokens": _token_count(task),
                "retrieval_latency_sec": avg_retrieval,
                "generation_latency_sec": max(total_latency - avg_retrieval, 0.01),
                "end_to_end_latency_sec": total_latency,
                "retrieval_result_count": 3,
                "empty_retrieval": 0,
                "response_length_tokens": 45,
                "failure_type": failure_type,
                "source": "agent_run_summary"
            }
        )

    if not samples:
        raise RuntimeError(
            "No baseline samples found. Expected logs/rag_eval_results.json "
            "and/or logs/agent_run_summary.json."
        )

    return samples


def jitter(value: float, pct: float = 0.15, floor: float = 0.0001) -> float:
    """
    Apply bounded multiplicative noise to simulate traffic variation.
    """
    if value <= 0:
        return floor
    factor = random.uniform(1 - pct, 1 + pct)
    return max(value * factor, floor)


def jitter_int(value: int, low: int = -1, high: int = 1, floor: int = 0) -> int:
    return max(value + random.randint(low, high), floor)


def append_monitoring_record(record: Dict[str, Any]) -> None:
    """
    Append one JSON line to logs/monitoring_log.json.
    This keeps the log simple and audit-friendly.
    """
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    record = dict(record)
    record["timestamp_utc"] = datetime.now(timezone.utc).isoformat()

    path = LOG_DIR / "monitoring_log.json"
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")