from __future__ import annotations

from pathlib import Path
import random
from typing import Dict, Any, List

from fastapi import FastAPI
from prometheus_client import Counter, Histogram, Gauge, make_asgi_app

from src.monitoring.metrics_utils import (
    build_baseline_samples,
    jitter,
    jitter_int,
    append_monitoring_record,
)

BASE_DIR = Path(__file__).resolve().parents[2]
LOG_DIR = BASE_DIR / "logs"

MODEL_VERSION = "rag_qwen2.5_7b_v1"
EXPERIMENT_NAME = "monitoring_baseline_replay"

# -------------------------
# Prometheus Metrics
# -------------------------
REQUEST_TOTAL = Counter(
    "ml_requests_total",
    "Total ML/RAG requests",
    ["status", "model_version"],
)

REQUEST_LATENCY = Histogram(
    "ml_request_latency_seconds",
    "End-to-end request latency",
    ["model_version"],
    buckets=[0.01, 0.05, 0.1, 0.25, 0.5, 1, 5, 30, 60, 120, 300, 600],
)

RAG_RETRIEVAL_LATENCY = Histogram(
    "rag_retrieval_latency_seconds",
    "Vector retrieval latency",
    ["model_version"],
    buckets=[0.001, 0.005, 0.01, 0.05, 0.1, 0.25, 0.5, 1.0],
)

RAG_RETRIEVAL_RESULT_COUNT = Histogram(
    "rag_retrieval_result_count",
    "Documents returned per query",
    ["model_version"],
    buckets=[0, 1, 2, 3, 5, 10, 20],
)

RAG_EMPTY_RETRIEVAL_TOTAL = Counter(
    "rag_empty_retrieval_total",
    "Queries returning zero retrieved documents",
    ["model_version"],
)

LLM_TTFT_PROXY = Histogram(
    "llm_time_to_first_token_seconds",
    "TTFT proxy using non-streaming generation latency",
    ["model_version"],
    buckets=[0.1, 0.25, 0.5, 1, 2, 5, 10, 30, 60, 120, 300, 600],
)

LLM_RESPONSE_LENGTH_TOKENS = Histogram(
    "llm_response_length_tokens",
    "Response length distribution",
    ["model_version"],
    buckets=[10, 25, 50, 75, 100, 150, 200, 300, 500],
)

QUERY_LENGTH_TOKENS = Histogram(
    "rag_query_length_tokens",
    "Query length distribution",
    ["model_version"],
    buckets=[3, 5, 8, 12, 20, 30, 50, 80],
)

ERROR_TOTAL = Counter(
    "ml_errors_total",
    "Total request errors",
    ["failure_type", "model_version"],
)

LAST_EMPTY_RETRIEVAL_RATE = Gauge(
    "rag_empty_retrieval_rate_last",
    "Last observed empty retrieval rate (point estimate)",
    ["model_version"],
)

LAST_RETRIEVAL_RESULT_COUNT = Gauge(
    "rag_retrieval_result_count_last",
    "Last observed retrieval result count",
    ["model_version"],
)

LAST_RESPONSE_LENGTH = Gauge(
    "llm_response_length_tokens_last",
    "Last observed response length in tokens",
    ["model_version"],
)

# -------------------------
# App
# -------------------------
app = FastAPI(title="RAG Monitoring Service")
app.mount("/metrics", make_asgi_app())

BASELINE_SAMPLES: List[Dict[str, Any]] = build_baseline_samples()


def _sample_request() -> Dict[str, Any]:
    seed = random.choice(BASELINE_SAMPLES)

    retrieval_count = jitter_int(int(seed["retrieval_result_count"]), low=-1, high=1, floor=0)
    retrieval_latency = jitter(float(seed["retrieval_latency_sec"]), pct=0.20, floor=0.001)
    generation_latency = jitter(float(seed["generation_latency_sec"]), pct=0.12, floor=0.01)

    # Keep end-to-end coherent even when we add noise
    end_to_end = max(jitter(float(seed["end_to_end_latency_sec"]), pct=0.10, floor=0.01),
                     retrieval_latency + generation_latency)

    query_length = max(jitter_int(int(seed["query_length_tokens"]), low=-1, high=2, floor=1), 1)
    response_length = max(jitter_int(int(seed["response_length_tokens"]), low=-5, high=8, floor=1), 1)

    failure_type = seed["failure_type"]
    # Small random chance of transient error to create more realistic traffic
    if failure_type == "none" and random.random() < 0.04:
        failure_type = "transient_timeout"

    empty_retrieval = 1 if retrieval_count == 0 else 0
    status = "error" if failure_type != "none" else "success"

    return {
        "query": seed["query"],
        "query_length_tokens": query_length,
        "retrieval_latency_sec": retrieval_latency,
        "generation_latency_sec": generation_latency,
        "end_to_end_latency_sec": end_to_end,
        "retrieval_result_count": retrieval_count,
        "empty_retrieval": empty_retrieval,
        "response_length_tokens": response_length,
        "failure_type": failure_type,
        "status": status,
        "source": seed["source"],
    }


def _record_metrics(sample: Dict[str, Any]) -> None:
    REQUEST_TOTAL.labels(status=sample["status"], model_version=MODEL_VERSION).inc()
    REQUEST_LATENCY.labels(model_version=MODEL_VERSION).observe(sample["end_to_end_latency_sec"])
    RAG_RETRIEVAL_LATENCY.labels(model_version=MODEL_VERSION).observe(sample["retrieval_latency_sec"])
    RAG_RETRIEVAL_RESULT_COUNT.labels(model_version=MODEL_VERSION).observe(sample["retrieval_result_count"])
    LLM_TTFT_PROXY.labels(model_version=MODEL_VERSION).observe(sample["generation_latency_sec"])
    LLM_RESPONSE_LENGTH_TOKENS.labels(model_version=MODEL_VERSION).observe(sample["response_length_tokens"])
    QUERY_LENGTH_TOKENS.labels(model_version=MODEL_VERSION).observe(sample["query_length_tokens"])

    LAST_EMPTY_RETRIEVAL_RATE.labels(model_version=MODEL_VERSION).set(sample["empty_retrieval"])
    LAST_RETRIEVAL_RESULT_COUNT.labels(model_version=MODEL_VERSION).set(sample["retrieval_result_count"])
    LAST_RESPONSE_LENGTH.labels(model_version=MODEL_VERSION).set(sample["response_length_tokens"])

    if sample["empty_retrieval"] == 1:
        RAG_EMPTY_RETRIEVAL_TOTAL.labels(model_version=MODEL_VERSION).inc()

    if sample["status"] == "error":
        ERROR_TOTAL.labels(
            failure_type=sample["failure_type"],
            model_version=MODEL_VERSION
        ).inc()


@app.get("/health")
def health() -> Dict[str, Any]:
    return {
        "status": "ok",
        "model_version": MODEL_VERSION,
        "baseline_sample_count": len(BASELINE_SAMPLES),
        "experiment_name": EXPERIMENT_NAME,
    }


@app.get("/simulate_query")
def simulate_query(user_id: str = "user_0001") -> Dict[str, Any]:
    sample = _sample_request()
    _record_metrics(sample)

    append_monitoring_record(
        {
            "user_id": user_id,
            "model_version": MODEL_VERSION,
            "experiment_name": EXPERIMENT_NAME,
            **sample,
        }
    )

    return {
        "message": "simulated request recorded",
        "user_id": user_id,
        "status": sample["status"],
        "failure_type": sample["failure_type"],
        "retrieval_latency_sec": round(sample["retrieval_latency_sec"], 4),
        "generation_latency_sec": round(sample["generation_latency_sec"], 4),
        "end_to_end_latency_sec": round(sample["end_to_end_latency_sec"], 4),
        "retrieval_result_count": sample["retrieval_result_count"],
        "empty_retrieval": sample["empty_retrieval"],
        "response_length_tokens": sample["response_length_tokens"],
    }