# Experiment Specification: Chunking Strategy Evaluation and A/B Validation

## Objective

The objective of this experiment is to evaluate how different chunking strategies affect retrieval quality and system performance in a Retrieval-Augmented Generation (RAG) pipeline.

Specifically, the experiment measures the trade-off between:

- Retrieval quality
- End-to-end latency
- Production-style success rate
- Groundedness proxy through retrieval quality

The hypothesis is:

- Smaller chunk sizes improve latency but reduce retrieval quality
- Larger chunk sizes improve context coverage but increase generation cost
- A medium chunk size may provide the best balance between groundedness and performance

---

## Offline Experiment: Chunking Strategy Comparison

Three chunking configurations were evaluated offline using the same corpus, embedding model, retriever, generator, and Top-K setting.

| Chunk Size | Overlap |
| ---------- | ------- |
| 256        | 50      |
| 512        | 80      |
| 1024       | 120     |

All other components remained fixed:

- Embedding model: `all-MiniLM-L6-v2`
- Retrieval: FAISS
- Generator: `qwen2.5:7b` via Ollama
- Top-K retrieval: 3

### Offline Evaluation Metrics

- Precision@K
- Recall@K
- Retrieval latency
- Generation latency
- End-to-end latency

### Offline Results

| Chunk Size | Precision@K | Recall@K | Retrieval Latency (s) | Generation Latency (s) | End-to-End Latency (s) |
| ---------- | ----------- | -------- | --------------------- | ---------------------- | ---------------------- |
| 256        | 0.3333      | 0.5000   | 0.0226                | 73.0063                | 73.0288                |
| 512        | 0.4444      | 0.6667   | 0.3566                | 434.9039               | 435.2605               |
| 1024       | 0.3333      | 0.5000   | 0.1947                | 318.8697               | 319.0643               |

### Offline Interpretation

Chunk size 512 yields the highest retrieval quality but also the highest latency. Chunk size 256 provides the fastest responses but lower retrieval quality. Chunk size 1024 does not improve retrieval quality relative to 512 and still incurs substantial latency.

---

## A/B Test Mapping

Based on the offline experiment, two variants were selected for simulated production evaluation:

- **Variant A (baseline)**: chunk size 256, overlap 50
- **Variant B (improved)**: chunk size 512, overlap 80

Chunk size 1024 was excluded because it did not outperform the 512 configuration in retrieval quality and still produced large latency costs.

---

## A/B Test Design

### Hypothesis

Variant B improves success rate and groundedness-related behavior relative to Variant A, but at the cost of significantly higher latency.

### Success Metrics

The following success metrics are used:

1. **Average latency**
   - Lower latency improves responsiveness and user experience

2. **Success rate**
   - Higher success rate reduces failed or degraded responses

3. **Groundedness proxy**
   - Groundedness is approximated through the stronger offline retrieval quality of the 512-chunk configuration

4. **Decision-oriented trade-off**
   - Whether the increase in success rate is large enough to justify the latency increase

### Randomization Method

Requests are randomly assigned to variants A and B using a 50/50 split.

### Sample Size and Duration

The simulation uses **300 total requests**, split approximately evenly across A and B.

Justification:

- This is a lightweight but reproducible production-style comparison
- 300 simulated requests are sufficient to estimate directional differences in latency and success rate
- Since this is a simulation rather than a live deployment, “duration” is defined by completion of the 300-request replay

In a real deployment, the test would continue until confidence intervals narrow enough to support a stronger rollout decision.

---

## A/B Test Results

| Variant | Avg Latency | Latency 95% CI | Success Rate | Success Rate 95% CI | Requests |
| ------- | ----------- | -------------- | ------------ | ------------------- | -------- |
| A       | 84.54       | [81.05, 88.03] | 79.05%       | [72.50%, 85.61%]    | 148      |
| B       | 346.71      | [333.31, 360.11] | 83.55%     | [77.66%, 89.45%]    | 152      |

### Statistical Evaluation

- Success-rate difference (B − A): **0.0450**
- Two-proportion z-statistic: **0.9998**
- Two-sided p-value: **0.317422**
- Latency difference 95% CI (B − A): **[248.32, 276.02]**

---

## Interpretation

The A/B test confirms the same directional trade-off observed in the offline chunking experiment:

- Variant A is much faster
- Variant B has a higher observed success rate
- The latency penalty of Variant B is substantial

However, the current success-rate improvement is **not statistically significant** at the 0.05 level in this simulation run. Therefore, the result supports further testing rather than unconditional rollout.

---

## Conclusion

The experiment demonstrates that chunking strategy materially affects both retrieval quality and system-level behavior.

Offline evaluation identifies 512 as the strongest retrieval-quality configuration. The simulated A/B test then shows that this configuration has a higher observed success rate, but also much higher latency, and the current success-rate gain is not statistically significant.

Therefore:

- choose Variant A for latency-sensitive use cases
- consider Variant B for quality-sensitive use cases only after additional validation
- current recommendation: **run more data**

---

## Future Improvements

- Add a direct groundedness metric in the online simulation
- Segment A/B analysis by query complexity
- Use adaptive routing between fast and accurate paths
- Introduce caching or batching before rolling out Variant B

Final decision: run more data before any production rollout.