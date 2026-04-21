# Drift Diagnostic Report

## Overview

This report analyzes distribution shifts between reference data and production data using the Population Stability Index (PSI).

To simulate real-world deployment conditions, production data is evaluated across multiple time windows:

- Window 1: Mild drift
- Window 2: Moderate drift
- Window 3: Significant drift

The goal is to detect how system behavior evolves over time and identify potential risks to model performance. A companion anomaly detection step is also included to flag unusual request-level behavior in the monitoring log.

---

## Drift Detection Results

### PSI Across Time Windows

![drift_time](../visualizations/drift_time_windows.png)

The figure above shows PSI values for key features across production time windows.

| Feature | Window 1 | Window 2 | Window 3 |
|--------|----------|----------|----------|
| query_length_tokens | 1.0622 | 2.4259 | 2.8664 |
| response_length_tokens | 0.6567 | 1.1366 | 2.2314 |
| retrieval_score | 0.3233 | 0.8126 | 2.2068 |
| retrieval_result_count | 0.1259 | 0.4121 | 0.8409 |

### Interpretation

- PSI < 0.1 → No significant change
- 0.1 ≤ PSI < 0.2 → Moderate drift
- PSI ≥ 0.2 → Significant drift

All major monitored features exceed the significant-drift threshold in later windows.

---

## Distribution Shift Analysis

### Query Length Shift

![query_shift](../visualizations/drift_query_length_distribution.png)

Production queries are significantly longer than reference queries.

- Reference mean: ~7.95 tokens
- Production mean (window 3): ~17.29 tokens

This indicates a shift toward more complex user queries.

### Retrieval Score Shift

![retrieval_shift](../visualizations/drift_retrieval_score_distribution.png)

Retrieval scores decrease in production:

- Reference mean: ~0.82
- Production mean (window 3): ~0.68

This suggests degradation in retrieval quality under new input conditions.

---

## Anomaly Detection

![anomaly](../visualizations/anomaly_flags.png)

Anomaly detection complements drift detection by flagging unusual request-level behavior in the monitoring log.

The anomaly detector uses simple operational rules such as:

- unusually high end-to-end latency
- unusually low retrieval result count
- explicit error cases
- unusually long queries

In the current run:

- total records: 300
- flagged records: 72
- flag rate: 24.00%

Drift detection captures distributional shift across windows, while anomaly detection captures individual suspicious events.

---

## Impact on System Performance

The observed drift has direct system-level consequences:

- Longer queries increase semantic complexity
- Retrieval quality declines for out-of-distribution inputs
- Generated responses become longer
- End-to-end latency increases

These findings are consistent with monitoring results, which show:

- high latency
- increased error rates
- variability in response times

---

## Root Cause Hypothesis

The drift is likely driven by a combination of factors:

- shift in user behavior toward longer and more complex queries
- embedding model not optimized for longer inputs
- fixed chunking strategy not adapting to query length
- retrieval pipeline sensitivity to semantic distribution changes

---

## Recommended Actions

### 1. Retrieval Optimization
- Fine-tune or replace the embedding model for the new query distribution
- Introduce query rewriting or normalization

### 2. Adaptive Chunking
- Implement dynamic chunk sizing based on query length
- Adjust overlap to improve context coverage

### 3. Retrieval Strategy Enhancement
- Increase Top-K retrieval selectively
- Add re-ranking to improve precision

### 4. Monitoring and Alerting
- Continuously track PSI values
- Set alerts for PSI > 0.2
- Monitor query length distribution over time
- Review anomaly flags alongside drift reports

---

## Conclusion

Significant drift is observed across all monitored features, particularly query length, retrieval score, and response length.

The system remains operational but shows performance degradation under evolving data conditions. This highlights the importance of:

- continuous monitoring
- adaptive system design
- regular model updates
- combining drift and anomaly detection for operational review

Drift detection plays a critical role in maintaining long-term system reliability.