# IDS568 Milestone 6 - RAG & Agentic Pipeline

## 1. Overview

This project demonstrates a **production-style RAG system** with:

- Retrieval-Augmented Generation (RAG)
- Multi-tool agent workflow
- Monitoring & observability
- A/B testing
- Drift detection & anomaly detection

All outputs are generated from **real local execution** using a **7B open-weight model (`qwen2.5:7b`)** served via Ollama.

---

## 2. Environment

### Runtime
- OS: Windows
- Shell: PowerShell
- Python: 3.12

### Models
- Embedding model: `sentence-transformers/all-MiniLM-L6-v2`
- Generator model: `qwen2.5:7b`

### Serving Stack
- Ollama (`http://localhost:11434`)
- FAISS vector index

---

## 3. Setup Instructions

### Step 1 — Install dependencies
```bash
pip install -r requirements.txt
Step 2 — Install Ollama

https://ollama.com

Step 3 — Pull model
ollama pull qwen2.5:7b
Step 4 — Start server
ollama serve
4. Usage: RAG Pipeline
python src/rag/rag_pipeline.py

Outputs:

rag_eval_results.json
chunking_experiment_results.json
5. Final RAG Configuration
Chunk size: 512
Overlap: 80
Top-k: 3
Vector index: FAISS
Generator: qwen2.5:7b
6. Part 1 Results (Actual Run)
Precision@k: 0.5667
Recall@k: 0.7667
Retrieval latency: 0.0207s
Generation latency: 177.9963s
End-to-end latency: 178.017s
Key Observations
Retrieval is fast and not a bottleneck
Generation dominates latency
Recall > Precision → retrieval introduces noise
7. Usage: Agent Controller
python src/agent/agent_controller.py

Outputs:

agent_run_summary.json
agent_traces/task_01.json ... task_10.json

Each trace includes:

task
selected tool
routing reason
retrieved chunk IDs
final answer
latency
8. Part 2 Results (Actual Run)
Tool Usage

All tasks required document-grounded retrieval, and the agent consistently selected the retriever_tool.

Failures
1/10 task failed due to generation timeout
Latency
Fastest: 110.13s
Slowest: 602.08s
Average: ~241.01s
9. Architecture Overview
RAG Pipeline

Documents
→ Chunking
→ Embedding
→ FAISS
→ Retrieval
→ LLM
→ Grounded Answer

Agent Workflow

Task
→ Tool Selection
→ Retrieval
→ Summarization
→ Answer
→ Trace Logging

10. Monitoring & Observability

Monitoring is implemented using Prometheus-style metrics via FastAPI.

Run monitoring server
uvicorn src.monitoring.instrumentation:app --port 8010
Simulate traffic
python src/monitoring/simulate_traffic.py --base-url http://127.0.0.1:8010 --n 300
Key Metrics
request volume & success rate
latency distribution
retrieval vs generation latency
error breakdown
Monitoring Results
Request Volume
233 successful requests
67 errors

→ ~77.7% success rate

Latency Distribution

Most requests fall within:

300–600 seconds

→ strong tail latency due to LLM generation

Retrieval vs Generation
retrieval latency ≈ milliseconds
generation latency ≈ hundreds of seconds

→ generation is the system bottleneck

Error Breakdown
transient_timeout → 15
generation_error → 20
grounding_failure → 32

→ errors dominated by generation and grounding issues

All visualizations are generated from real metrics collected during simulation.

11. A/B Testing
python src/ab_test/simulation.py
Variants
Variant A → lower latency
Variant B → higher success rate
Statistical Result
p-value ≈ 0.31
no statistically significant difference
Conclusion

→ Recommendation: collect more data before rollout

12. Drift Detection
python src/drift/drift_detection.py
Method
Population Stability Index (PSI)
Drift Observed
query length ↑
retrieval score ↓
response length ↑

→ indicates distribution shift in production

13. Anomaly Detection
python src/drift/anomaly_detection.py
Results
Total records: 300
Flagged: ~24%
Causes
latency spikes
retrieval inconsistency
14. Repository Structure
src/
  rag/
  agent/
  monitoring/
  ab_test/
  drift/

logs/
visualizations/

README.md
requirements.txt
15. Model Deployment Notes
Model: qwen2.5:7b
Size: 7B
Inference: local CPU
Observed Performance
100–600s latency
sensitive to prompt length
impacted by retrieval size
16. Limitations
slow local inference
no reranking
small dataset
simple agent routing
no streaming
17. Failure Analysis
failure due to LLM timeout (600s)
retrieval succeeded but generation failed

→ highlights separation between retrieval success and generation reliability

18. Reproducibility
pip install -r requirements.txt
ollama pull qwen2.5:7b
ollama serve

python src/rag/rag_pipeline.py
python src/agent/agent_controller.py
python src/monitoring/simulate_traffic.py
python src/ab_test/simulation.py
python src/drift/drift_detection.py

All outputs are reproducible locally.

19. Notes
No mock data used
No external APIs
Fully local execution
All metrics and results are real
All monitoring metrics are collected via Prometheus-style instrumentation and validated through live traffic simulation.