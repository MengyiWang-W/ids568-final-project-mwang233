# Recommendation Memo

## Executive Summary

A simulated A/B test was conducted to compare two RAG configurations derived from the chunking experiment:

- Variant A: lower-latency baseline (chunk size 256)
- Variant B: higher-quality retrieval configuration (chunk size 512)

The results show a clear trade-off:

- Variant A is substantially faster
- Variant B achieves a higher observed success rate

A statistical comparison was included so that the recommendation is based on more than descriptive averages. 

Recommendation: run more data before unconditional rollout.

---

## Findings

### Variant A
- Lower average latency
- Lower observed success rate
- Better fit for responsiveness-sensitive applications

### Variant B
- Higher average latency
- Higher observed success rate
- Better fit for quality-sensitive applications

The practical interpretation is that Variant B improves reliability directionally, but imposes a large performance cost.

---

## Statistical Interpretation

The simulated A/B result shows:

- Success-rate difference (B − A): 0.0450
- Two-sided p-value: 0.317422

This means the observed improvement in success rate is **not statistically significant** at the 0.05 level in the current run.

At the same time, the latency increase for Variant B is large and clearly material.

---

## Decision

**Recommendation: run more data before unconditional rollout of Variant B.**

This recommendation is appropriate because:

1. Variant B is clearly slower
2. Variant B is directionally better on success rate
3. The observed success-rate improvement is not statistically significant in the current run
4. The decision should depend on product priorities, not a single metric
5. The simulated setting is useful for decision support, but a larger or segmented analysis would strengthen rollout confidence

---

## If Deployment Must Proceed Now

If an immediate decision is required:

- **Ship Variant A** for latency-sensitive use cases
- **Evaluate Variant B further** for quality-sensitive use cases before broader rollout

A hybrid deployment strategy may also be appropriate:
- Use Variant A as the default path
- Escalate to stronger retrieval settings for more complex or higher-stakes queries

---

## Next Actions

1. Run a larger A/B simulation or live shadow test
2. Add groundedness scoring in the evaluation loop
3. Add query-complexity segmentation
4. Reduce Variant B latency through caching or batching
5. Revisit launch once both quality and latency trade-offs are better quantified