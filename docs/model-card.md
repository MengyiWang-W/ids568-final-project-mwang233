# Model Card

## Model Overview

This project evaluates and monitors a Retrieval-Augmented Generation (RAG) system.

Core components:

- Generator model: `qwen2.5:7b` served locally through Ollama
- Embedding model: `all-MiniLM-L6-v2`
- Retriever: FAISS-based vector search

---

## Intended Use

- document-grounded question answering  
- educational demonstration of RAG systems  
- experimentation with monitoring, A/B testing, drift detection, and anomaly detection  

---

## Out-of-Scope Use

- medical decision support  
- legal advice  
- financial advice  
- safety-critical applications  

---

## Performance Summary

### Monitoring

- 300 simulated requests  
- 233 successful  
- 67 failed  
- success rate ≈ 77.7%  

### RAG Evaluation

- precision@k: 0.5667  
- recall@k: 0.7667  
- retrieval latency: 0.0207s  
- generation latency: 177.9963s  

### A/B Testing
- observed success-rate difference: 0.0450  
- p-value: 0.317422  
- result: not statistically significant  
- recommendation: run_more_data  

### Drift Detection

Significant drift observed in:

- query length  
- retrieval score  
- response length  

### Anomaly Detection

- total: 300  
- flagged: 72  
- rate: 24.00%  

---

## Limitations

- high generation latency  
- sensitive to query complexity  
- retrieval-dependent quality  
- simulated traffic only  

---

## Failure Modes

- generation timeout  
- grounding failure  
- retrieval degradation  
- anomalous latency spikes  

---

## Risk Considerations

- hallucination risk  
- retrieval dependency  
- distribution shift  
- user over-trust  

---

## Monitoring Controls

- Prometheus-style metrics  
- latency + error tracking  
- drift detection (PSI)  
- anomaly detection  

---

## Overall Assessment

The system demonstrates strong observability and experimental rigor but is not production-ready.