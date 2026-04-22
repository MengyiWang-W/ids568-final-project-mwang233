# IDS568 Milestone 6 - RAG & Agentic System

## 1. Overview

This project implements a **production-style Retrieval-Augmented Generation (RAG) system** with full operational support, including:

- Retrieval-Augmented Generation (RAG)
- Multi-step agent workflow
- Monitoring & observability
- A/B testing for model configuration
- Drift detection (PSI-based)
- Anomaly detection
- Governance, audit trail, and risk documentation

All results are generated from **real local execution** using a **7B open-weight model (`qwen2.5:7b`)** served via Ollama.

---

## 2. System Architecture

### RAG Pipeline

Documents  
→ Chunking  
→ Embedding  
→ FAISS Index  
→ Retrieval  
→ LLM Generation  
→ Grounded Answer  

### Agent Workflow

Task  
→ Tool Selection  
→ Retrieval  
→ Summarization  
→ Answer  
→ Trace Logging  

---

## 3. Environment

### Runtime
- OS: Windows
- Python: 3.12
- Shell: PowerShell

### Models
- Embedding: `sentence-transformers/all-MiniLM-L6-v2`
- Generator: `qwen2.5:7b`

### Infrastructure
- Ollama (local LLM server)
- FAISS vector database
- FastAPI monitoring service

---

## 4. Setup Instructions

```bash
pip install -r requirements.txt
ollama pull qwen2.5:7b
ollama serve
5. Running the System
RAG Pipeline
python src/rag/rag_pipeline.py
Agent Controller
python src/agent/agent_controller.py

Outputs:

logs/rag_eval_results.json
logs/agent_run_summary.json
logs/agent_traces/
6. RAG Evaluation Results
Precision@k: 0.5667
Recall@k: 0.7667
Retrieval latency: 0.0207s
Generation latency: 177.9963s
End-to-end latency: 178.017s
Key Observations
Retrieval is not a bottleneck
Generation dominates latency
Recall > Precision → introduces noise
7. Agent System Results
All tasks correctly routed to retriever_tool
1/10 failure (generation timeout)
Latency range: 110s – 602s
Average latency: ~241s
8. Monitoring & Observability
Start Monitoring Service
uvicorn src.monitoring.instrumentation:app --port 8010
Simulate Traffic
python src/monitoring/simulate_traffic.py --base-url http://127.0.0.1:8010 --n 300
Monitoring Results
Total requests: 300
Success: 233
Error: 67
Success rate: ~77.7%
Latency Analysis
Most requests: 300–600 seconds
Retrieval: negligible latency
Generation: dominant cost

→ LLM inference is the primary bottleneck

Error Breakdown
transient_timeout: 15
generation_error: 20
possible_generation_or_grounding_failure: 32

→ Failures are dominated by generation and grounding issues

9. A/B Testing
python src/ab_test/simulation.py
Results
Success-rate difference: 0.0450
p-value: 0.317422
Conclusion
Not statistically significant
Recommendation: run_more_data
10. Drift Detection
python src/drift/drift_detection.py
Method
Population Stability Index (PSI)
Observed Drift
Query length ↑
Retrieval score ↓
Response length ↑

→ Indicates distribution shift

11. Anomaly Detection
python src/drift/anomaly_detection.py
Results
Total records: 300
Flagged: 72
Flag rate: 24.00%
Causes
high latency
low retrieval count
generation errors
long queries
12. Governance & Audit

The project includes:

Model card
Risk register
Governance review
CTO memo
Audit trail logging

Audit logs track:

model versioning
monitoring rollout
drift detection triggers
anomaly detection
A/B testing decisions
13. Repository Structure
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
14. Model Deployment Notes
Model: qwen2.5:7b
Size: 7B
Inference: local CPU
Performance
100–600s latency
highly sensitive to prompt length
impacted by retrieval size
15. Limitations
slow local inference
no reranking
small dataset
simple agent routing
no streaming
16. Failure Analysis

Observed failure:

LLM timeout (~600s)

Insight:

→ Retrieval can succeed while generation fails
→ Separation between retrieval reliability and generation reliability

17. Reproducibility
pip install -r requirements.txt
ollama pull qwen2.5:7b
ollama serve

python src/rag/rag_pipeline.py
python src/agent/agent_controller.py
python src/monitoring/simulate_traffic.py
python src/ab_test/simulation.py
python src/drift/drift_detection.py
python src/drift/anomaly_detection.py

All outputs are reproducible locally.

18. Final Assessment

The system demonstrates:

production-style observability
measurable experimentation (A/B testing)
drift and anomaly detection
governance and auditability

However:

generation latency is high
failure rate is non-trivial
system is not production-ready

→ Recommended as experimental deployment only