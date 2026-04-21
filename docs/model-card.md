# Model Card

## Model Overview

This project evaluates and monitors a Retrieval-Augmented Generation (RAG) system.

Core components:

- Generator model: `qwen2.5:7b` served locally through Ollama
- Embedding model: `all-MiniLM-L6-v2`
- Retriever: FAISS-based vector search
- Retrieval configuration selected from prior chunking experiments

---

## Intended Use

This system is intended for:

- document-grounded question answering
- educational demonstrations of RAG system operations
- experimentation with monitoring, A/B testing, drift detection, and anomaly detection

---

## Out-of-Scope Use

This system is not intended for:

- medical decision support
- legal advice
- financial advice
- safety-critical or compliance-critical autonomous decisions
- use cases requiring guaranteed factual correctness

---

## Training Data / Source Data Description

The generator model is a pretrained open-weight model and was not trained from scratch in this project.

The system uses a local document corpus as retrieval context, including course materials and assignment-related files. Retrieved context is used at inference time to ground responses rather than retraining the model itself.

The relevant data sources in this project include:

- pretrained model knowledge embedded in `qwen2.5:7b`
- local course-related retrieval documents
- milestone-derived evaluation logs
- simulated monitoring traffic
- synthetic drift windows
- anomaly flags derived from monitoring logs

---

## Performance Summary

### Monitoring
- 300 simulated monitoring requests
- 238 successful requests
- 62 failed requests
- approximately 79% success rate

### RAG Evaluation Summary
- average precision@k: 0.5667
- average recall@k: 0.7667
- average retrieval latency: 0.0207 seconds
- average generation latency: 177.9963 seconds
- average end-to-end latency: 178.017 seconds

### A/B Testing
- Variant A: lower latency, lower observed success rate
- Variant B: higher latency, higher observed success rate
- the observed success-rate gap was not statistically significant in the current simulated run
- current recommendation: run more data

### Drift Detection
Significant drift is observed in:
- query length
- retrieval score
- retrieval result count
- response length

### Anomaly Detection
- 300 records analyzed
- 72 records flagged
- 24.00% flag rate

---

## Limitations

- generation latency is high
- performance is sensitive to query length and complexity
- system quality depends heavily on retrieval quality
- simulated traffic is useful for observability design but is not a substitute for real production traffic
- groundedness is improved by retrieval but not guaranteed

---

## Failure Modes

Observed or plausible failure modes include:

- generation timeout
- possible generation or grounding failure
- retrieval-quality degradation under drift
- incomplete answers when relevant chunks are not retrieved
- agent outputs that depend on weak retrieved context
- anomalous requests causing unusually large latency or degraded retrieval behavior

---

## Ethical Risks and Considerations

Potential risks include:

- hallucinated or weakly grounded answers
- misleading outputs when retrieval fails
- over-trust by users who assume retrieval guarantees correctness
- performance degradation under changing input distributions
- incomplete handling of sensitive or policy-restricted requests if deployed without stronger controls

The major limitations in this model card connect directly to the governance and risk documents in this repository.

---

## Monitoring and Risk Controls

The project includes:

- Prometheus-style instrumentation
- monitoring logs
- error-rate tracking
- latency tracking
- drift detection using PSI
- anomaly detection for unusual request-level behavior
- governance and risk documentation

These controls improve observability but do not eliminate model risk.

---

## Overall Assessment

This system is appropriate as an educational, experimental, and evaluation-focused RAG deployment. It demonstrates strong operational visibility, but it is not production-ready for high-stakes environments without further optimization, stronger controls, and clearer deployment boundaries.