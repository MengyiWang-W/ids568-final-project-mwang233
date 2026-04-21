# Monitoring Dashboard Interpretation

## Design Justification

Prometheus and Grafana were selected because they provide a standard open-source monitoring stack for production-style services. Prometheus collects structured metrics from the instrumented FastAPI service, while Grafana provides visual dashboards for request health, latency, error behavior, and retrieval-specific signals.

The selected metrics were chosen to cover both service-level and RAG-specific observability:

- request volume and success/error rate
- end-to-end latency
- retrieval latency
- retrieval result count
- error type breakdown
- empty retrieval rate
- query and response length behavior

This design follows the monitoring goals of tracking latency, throughput, error behavior, integrity-related signals, and model degradation indicators in production-style ML/LLM systems. 

---

## Grafana Dashboard

![grafana](../visualizations/grafana_dashboard.png)

The Grafana dashboard visualizes simulated traffic emitted by the monitoring service and scraped through Prometheus. It provides the production-style dashboard view required for system health monitoring.

---

## Figure 1: Request Volume and Success Rate

![fig1](../visualizations/fig1_request_volume_and_success_rate.png)

Out of 300 total requests, 238 were successful and 62 resulted in errors, yielding a success rate of approximately 79%. This indicates that the system is functional but exhibits a non-trivial failure rate.

---

## Figure 2: Request Latency Distribution

![fig2](../visualizations/fig2_request_latency_distribution.png)

The latency distribution shows that most requests fall within the 300–600 second range, with a noticeable long tail. This suggests that the system experiences high end-to-end latency, primarily driven by slow generation.

---

## Figure 3: Retrieval vs Generation Latency

![fig3](../visualizations/fig3_retrieval_vs_generation_latency.png)

Retrieval latency is minimal, while generation latency dominates overall response time. This confirms that the LLM generation step is the primary bottleneck in the system.

---

## Figure 4: Error Type Distribution

![fig4](../visualizations/fig4_error_type_distribution.png)

Most failures are related to generation errors or grounding issues, while a smaller portion is due to transient timeouts. This indicates that model reliability and output grounding are key system challenges.

---

## Figure 5: A/B Statistical Evaluation

![ab_test](../visualizations/ab_test_statistical_results.png)

The A/B evaluation compares two chunking-based variants. Variant B shows a higher observed success rate, but also a much larger latency cost. The current run includes confidence intervals and a two-proportion significance test, and the result supports further testing rather than unconditional rollout.

---

## Figure 6: Anomaly Detection

![anomaly](../visualizations/anomaly_flags.png)

The anomaly detector flagged 72 out of 300 monitoring records, corresponding to a 24.00% flag rate. These flags represent unusual request-level events such as very high latency, low retrieval result count, explicit failures, or unusually long queries.

---

## Key System Insights

### System Health

The system processes requests successfully in most cases but shows a relatively high failure rate, indicating instability under certain conditions.

### Bottlenecks

- Generation dominates latency
- Retrieval overhead is negligible
- Tail latency is significant

This confirms that optimizing the LLM inference process is critical.

### Data and Retrieval Stability

The retrieval component shows stable behavior, with no evidence of sustained empty retrieval spikes. This suggests that the embedding and vector search pipeline is functioning consistently under the simulated workload.

### Link to Drift Detection

Component 4 shows that query length and retrieval score drift significantly over time. Sustained increases in latency or error rate may therefore reflect changing input distributions and degraded retrieval quality, not just infrastructure issues.

### Link to Anomaly Detection

Drift monitoring captures gradual distributional change, while anomaly detection highlights unusual individual requests. Together, they provide complementary coverage for production-style monitoring.

### Risks

- High latency affecting user experience
- Non-trivial error rate
- Sensitivity to input complexity
- Operational symptoms that may correlate with drift
- Request-level anomalies that may require investigation

---

## Alerting Strategy

The following thresholds would be used in production:

- Error rate > 10% → indicates system instability
- P95 latency > 300 seconds → indicates degraded performance
- Empty retrieval rate > 5% → indicates retrieval or indexing issues
- PSI > 0.2 in drift analysis → indicates significant distribution shift requiring review
- High anomaly flag rate or repeated high-latency outliers → indicates unusual request behavior requiring investigation

These thresholds are designed to detect both service degradation and data-quality risk early.

---

## Conclusion

The monitoring results demonstrate a functional RAG system with realistic production characteristics. Retrieval is efficient and comparatively stable, but overall system performance is constrained by generation latency and failure behavior. The dashboard also shows why monitoring cannot rely on a single metric: latency, error behavior, drift signals, anomaly flags, and experiment outcomes all contribute to operational understanding.

Future improvements should focus on generation efficiency, failure reduction, stronger rollout validation, and tighter coordination between dashboard monitoring, drift alerts, and anomaly review.