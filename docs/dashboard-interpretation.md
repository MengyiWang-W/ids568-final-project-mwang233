# Monitoring Dashboard Interpretation

## Design Justification

Prometheus-style instrumentation was selected to provide production-style observability for the RAG system. The FastAPI service exposes structured metrics that simulate real monitoring behavior.

The selected metrics cover both system-level and RAG-specific behavior:

- request volume and success/error rate
- end-to-end latency
- retrieval latency
- retrieval result count
- error type breakdown
- query and response characteristics

---

## Monitoring Results

### Request Volume and Success Rate

Out of 300 total requests:

- 233 were successful  
- 67 resulted in errors  

→ Success rate ≈ **77.7%**

This indicates the system is functional but exhibits a non-trivial failure rate.

---

### Latency Distribution

Most requests fall within:

**300–600 seconds**

This shows:

- Retrieval is fast
- Generation dominates latency
- Long-tail latency is significant

---

### Retrieval vs Generation

Retrieval latency is negligible compared to generation.

→ **LLM generation is the primary bottleneck**

---

### Error Type Breakdown

- transient_timeout: 15  
- generation_error: 20  
- possible_generation_or_grounding_failure: 32  

Failures are dominated by generation and grounding issues.

---

### A/B Test Results

- Success-rate difference: 0.0450  
- p-value: 0.317422  

→ Not statistically significant  

**Recommendation: run_more_data**

---

### Anomaly Detection

- Total: 300  
- Flagged: 72  
- Rate: 24.00%  

Captures:

- high latency  
- low retrieval count  
- failures  
- long queries  

---

## Conclusion

The system demonstrates:

- strong observability design  
- clear bottleneck identification  
- meaningful anomaly detection  

However:

- latency is high  
- failure rate is non-trivial  
- system is not production-ready

Additionally, the A/B test result (p = 0.317422) indicates that the observed improvement is not statistically significant, reinforcing the decision to continue experimentation rather than immediate deployment.