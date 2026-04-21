# Risk Matrix

| Risk                        | Likelihood | Impact | Mitigation                  |
| --------------------------- | ---------- | ------ | --------------------------- |
| High latency                | High       | High   | Optimize model inference    |
| Retrieval failure           | Medium     | High   | Improve embedding + ranking |
| Drift in query distribution | High       | Medium | Continuous monitoring       |
| Hallucination               | Medium     | High   | Improve grounding           |
| Timeout errors              | Medium     | Medium | Add retry and caching       |
