## 1. Overview
The system is structured into modular components with clear responsibilities, enabling monitoring, experimentation, and governance.

This project implements a production-style Retrieval-Augmented Generation (RAG) system with full operational components.

The system includes:

Retrieval-Augmented Generation (RAG)

Multi-step agent workflow

Monitoring and observability

A/B testing for configuration comparison

Drift detection (PSI-based)

Anomaly detection

Governance, audit trail, and risk documentation

All outputs are generated from real local execution using a 7B open-weight model (qwen2.5:7b) served through Ollama.

## 2. Environment
Runtime

OS: Windows

Shell: PowerShell

Python: 3.12

Models

Embedding model: sentence-transformers/all-MiniLM-L6-v2

Generator model: qwen2.5:7b

Infrastructure

Ollama local LLM server

FAISS vector index

FastAPI monitoring service

## 3. Setup Instructions

Install dependencies

pip install -r requirements.txt

Install and run model

ollama pull qwen2.5:7b

ollama serve

## 4. Running the System
RAG Pipeline

python src/rag/rag_pipeline.py

Generated outputs:

logs/rag_eval_results.json

logs/chunking_experiment_results.json

Agent Controller

python src/agent/agent_controller.py

Generated outputs:

logs/agent_run_summary.json

logs/agent_traces/

Monitoring Simulation

uvicorn src.monitoring.instrumentation:app --port 8010

python src/monitoring/simulate_traffic.py --base-url 

http://127.0.0.1:8010 --n 300

A/B Testing

python src/ab_test/simulation.py

Drift Detection

python src/drift/drift_detection.py

Anomaly Detection

python src/drift/anomaly_detection.py

## 5. Final RAG Configuration

Chunk size: 512

Overlap: 80

Top-k: 3

Retriever: FAISS index

Generator: qwen2.5:7b (Ollama)

## 6. RAG Evaluation Results

Precision@k: 0.5667

Recall@k: 0.7667

Retrieval latency: 0.0207 seconds

Generation latency: 177.9963 seconds

End-to-end latency: 178.017 seconds

Key Observations

Retrieval is fast and not a bottleneck

Generation dominates latency

Recall is higher than precision, introducing noise

Metrics are collected and monitored through the monitoring module and are used by evaluation, A/B testing, and drift detection components.

## 7. Agent System Results
Tool Usage

10 out of 10 tasks used the retriever_tool

Failures

1 out of 10 tasks resulted in a generation timeout

Latency

Fastest: 110.13 seconds

Slowest: 602.09 seconds

Average: approximately 241 seconds

## 8. Monitoring Results

Request Summary

Total requests: 300

Successful requests: 233

Failed requests: 67

Success rate: approximately 77.7%

Latency Analysis

Most requests fall within 300–600 seconds

Retrieval latency is negligible

Generation dominates overall latency

Error Breakdown

transient_timeout: 15

generation_error: 20

possible_generation_or_grounding_failure: 32

Failures are primarily related to generation and grounding.

Monitoring runs as a FastAPI service and continuously collects metrics from the RAG pipeline and agent controller.

## 9. A/B Testing Results

Success-rate difference (B − A): 0.0450

Two-sided p-value: 0.317422

Interpretation

The result is not statistically significant

Variant B shows directional improvement but higher latency

Decision

Recommendation: run_more_data

## 10. Drift Detection

Significant drift is observed in the following features:

Query length (increasing)

Retrieval score (decreasing)

Response length (increasing)

This indicates a meaningful distribution shift.

## 11. Anomaly Detection

Total records: 300

Flagged records: 72

Flag rate: 24.00%

Detected Patterns

High latency

Low retrieval count

Generation errors

Long queries

## 12. Architecture Overview

RAG Pipeline

Documents

→ Chunking

→ Embedding

→ FAISS Index

→ Retrieval

→ LLM Generation

→ Grounded Answer

Agent Workflow

Task

→ Tool Selection

→ Retrieval

→ Summarization

→ Answer

→ Trace Logging

## 13. Repository Structure
src/

  rag/

  agent/

  monitoring/

  ab_test/

  drift/

logs/

visualizations/

docs/

README.md

requirements.txt

## 14. Component Mapping

Component 1: Retrieval System

- Function: retrieve relevant context for queries
- Code: src/rag/*

- Outputs: logs/rag_eval_results.json

- Metrics: precision@k, recall@k, retrieval latency

Component 2: Generation System

- Function: generate final answers using retrieved context

- Code: src/rag/rag_pipeline.py (LLM stage)

- Outputs: logs/agent_run_summary.json

- Metrics: generation latency, failure rate

Component 3: Agent Controller

- Function: orchestrate tool usage and workflow routing

- Code: src/agent/*

- Outputs: logs/agent_traces/

- Metrics: tool usage distribution, success rate

Component 4: Monitoring System

- Function: collect runtime metrics and system performance

- Code: src/monitoring/*

- Outputs: logs/monitoring_log.json

- Metrics: request count, latency distribution, success rate

Component 5: A/B Testing System

- Function: compare system variants statistically

- Code: src/ab_test/*

- Outputs: logs/ab_test_results.json

- Metrics: success rate difference, p-value

Component 6: Drift Detection

- Function: detect distribution shifts in queries and outputs

- Code: src/drift/*

- Outputs: logs/drift_summary.json

- Metrics: PSI scores, feature drift trends

Component 7: Anomaly Detection

- Function: flag abnormal system behavior

- Code: src/drift/anomaly_detection.py

- Outputs: logs/anomaly_summary.json

- Metrics: anomaly rate, flagged patterns

Component 8: Governance & Audit

- Function: ensure traceability and documentation

- Docs: docs/*

- Outputs: logs/audit_trail.json

## 15. Governance and Audit

The system includes:

Model card

Governance review

CTO memo

Recommendation memo

Audit trail logging

Audit logs track:

Model versioning

Monitoring rollout

Drift detection triggers

Anomaly detection events

A/B testing decisions

## 16. Limitations
High generation latency due to local inference

No reranking in retrieval pipeline

Small dataset size

Simple agent routing logic

Simulated traffic instead of real production data

## 17. Failure Analysis

Observed failure:

LLM timeout at approximately 600 seconds

Insight:

Retrieval can succeed while generation fails

Retrieval reliability and generation reliability are separate concerns

## 18. Lessons Learned
Retrieval quality directly impacts generation quality

LLM inference is the main latency bottleneck

A/B testing requires statistical validation, not just averages

Systems can degrade under distribution shift even if still functional

Monitoring and anomaly detection improve operational visibility

Governance and auditability are necessary for real-world deployment

## 19. Final Assessment

This system demonstrates:

End-to-end RAG pipeline

Agent-based retrieval workflow

Monitoring and observability

Statistical A/B testing

Drift and anomaly detection

Governance and audit documentation

Final Recommendation

Keep the system as an experimental deployment

Continue optimization and validation

Do not deploy in high-stakes production environments yet

## 20. Reproducibility
pip install -r requirements.txt

ollama pull qwen2.5:7b

ollama serve

python src/rag/rag_pipeline.py

python src/agent/agent_controller.py

python src/monitoring/simulate_traffic.py

python src/ab_test/simulation.py

python src/drift/drift_detection.py

python src/drift/anomaly_detection.py

All results can be reproduced locally.