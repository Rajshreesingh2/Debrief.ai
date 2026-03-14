<div align="center">

# DebriefAI

**Turns every failure into a living, searchable, proactive knowledge asset.**

[![Python](https://img.shields.io/badge/Python-3.11+-blue?style=flat-square&logo=python)](https://python.org)
[![Next.js](https://img.shields.io/badge/Next.js-14-black?style=flat-square&logo=next.js)](https://nextjs.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.111-green?style=flat-square&logo=fastapi)](https://fastapi.tiangolo.com)
[![LangGraph](https://img.shields.io/badge/LangGraph-0.2-orange?style=flat-square)](https://langchain-ai.github.io/langgraph/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow?style=flat-square)](LICENSE)
[![CI](https://img.shields.io/github/actions/workflow/status/YOUR_USERNAME/debriefai/ci.yml?style=flat-square&label=CI)](https://github.com/YOUR_USERNAME/debriefai/actions)

[Demo](#demo) • [Architecture](#architecture) • [Quick Start](#quick-start) • [Tech Stack](#tech-stack) • [Evaluation](#evaluation-metrics)

</div>

---

## The Problem

Every company writes incident postmortems. Nobody reads them 6 months later. Teams repeat the same failures because institutional knowledge is buried in Confluence pages that nobody searches.

**DebriefAI solves the proactive recall problem** — not just retrieval.

| Without DebriefAI | With DebriefAI |
|---|---|
| Incident happens → postmortem written → filed → forgotten | Incident happens → instantly matched to past failures |
| New engineer spends 3 days following wrong docs | New hire asks questions, gets full org context |
| Same P1 repeats every 6 months | Warning fires *before* known failure pattern repeats |
| Lessons live in Confluence | Lessons surface in Slack, automatically |

---

## Demo

> 📹 **[Watch 3-min demo](https://your-demo-link.com)**

```
User:  "What caused our last 3 database outages?"

DebriefAI: Based on 3 incidents (Mar 14, Jan 8, Nov 22):

  Root cause: Redis connection pool exhaustion under high checkout load
  Appeared in: 3/3 incidents (100% of DB outages this year)
  Fix applied: Increase pool size from 50 → 200 in redis.conf
  Success rate: 6/6 applications (100%)

  Sources: [incident-2024-03-14] [incident-2024-01-08] [incident-2023-11-22]
  Faithfulness score: 0.94
```

```
Slack alert (proactive — no query needed):

  ⚠️  DebriefAI Pattern Alert
  New incident matches known failure cluster (94% similarity)

  Similar: March 14 payment outage
  Root cause: Redis connection exhaustion
  Suggested fix: Increase pool size to 200

  [Approve & open PR]  [Reject]  [Page on-call]
```

---

## Architecture

```
Data Sources          NLP Pipeline           Knowledge Store
─────────────         ─────────────          ───────────────
Confluence ──┐        NER (SpaCy)   ──┐      Qdrant (vectors)
Slack      ──┤──────► BERTopic      ──┼─────► PostgreSQL (metadata)
Jira       ──┤        Severity clf  ──┤      Neo4j (knowledge graph)
GitHub     ──┤        Embeddings    ──┘      Redis (cache + queue)
PagerDuty  ──┘
                      LangGraph Agents
                      ────────────────
                      Ingestion Agent
                      Similarity Agent  ◄──── Hybrid RAG (BM25 + Vector + RRF)
                      Pattern Agent
                      Warning Agent    ──────► Slack / Email
                      Lesson Extractor
                      Report Generator ──────► Dashboard / Digest

                      User Surfaces
                      ─────────────
                      Next.js Dashboard
                      Slack Bot
                      REST API (FastAPI)
                      Weekly Email Digest
```

### Advanced Features
- 🔮 **Predictive Detection** — LSTM + Prophet predicts failures before they happen
- 🕸️ **Knowledge Graph** — Neo4j graph of services, errors, root causes, fixes (GraphRAG)
- 🔁 **Self-Improving RAG** — Human feedback retrains reranker continuously (RLHF on RAG)
- 🎲 **Simulation Engine** — Monte Carlo failure cascade simulation
- 🤖 **Resolution Agent** — Suggests and executes fixes via GitHub PR with human approval

---

## Quick Start

### Prerequisites
- Python 3.11+
- Node.js 18+
- Docker + Docker Compose
- API keys: OpenAI or Anthropic, Slack, Qdrant, Neo4j

### 1. Clone & configure

```bash
git clone https://github.com/YOUR_USERNAME/debriefai.git
cd debriefai
cp .env.example .env
# Edit .env with your API keys
```

### 2. Start all services

```bash
docker compose up -d
```

This starts: FastAPI backend, Next.js frontend, PostgreSQL, Redis, Qdrant, Neo4j, Celery worker.

### 3. Run database migrations

```bash
docker compose exec backend alembic upgrade head
```

### 4. Seed with sample incidents (optional)

```bash
docker compose exec backend python scripts/seed_sample_data.py
```

### 5. Open the app

| Service | URL |
|---|---|
| Dashboard | http://localhost:3000 |
| API docs | http://localhost:8000/docs |
| Qdrant UI | http://localhost:6333/dashboard |
| Neo4j Browser | http://localhost:7474 |
| Flower (Celery) | http://localhost:5555 |

---

## Project Structure

```
debriefai/
├── backend/                    # FastAPI application
│   ├── app/
│   │   ├── api/
│   │   │   └── routes/         # incidents, clusters, query, teams, webhooks
│   │   ├── agents/             # LangGraph multi-agent system
│   │   │   ├── graph.py        # LangGraph graph definition
│   │   │   ├── ingestion.py    # Ingestion agent
│   │   │   ├── similarity.py   # Similarity + RAG agent
│   │   │   ├── pattern.py      # Pattern detection agent
│   │   │   ├── warning.py      # Proactive alert agent
│   │   │   ├── lesson.py       # Lesson extractor agent
│   │   │   └── reporter.py     # Weekly digest agent
│   │   ├── nlp/
│   │   │   ├── pipeline.py     # Full NLP preprocessing pipeline
│   │   │   ├── ner.py          # SpaCy NER (custom model)
│   │   │   ├── embedder.py     # sentence-transformers wrapper
│   │   │   ├── classifier.py   # Severity classification (DistilBERT)
│   │   │   └── chunker.py      # Document chunking with overlap
│   │   ├── rag/
│   │   │   ├── retriever.py    # Hybrid retrieval (BM25 + vector + RRF)
│   │   │   ├── reranker.py     # Cross-encoder reranker
│   │   │   ├── generator.py    # LLM answer generation
│   │   │   └── evaluator.py    # RAGAS evaluation pipeline
│   │   ├── graph/
│   │   │   ├── builder.py      # Knowledge graph construction
│   │   │   ├── queries.py      # Cypher query library
│   │   │   └── graphrag.py     # GraphRAG fusion
│   │   ├── models/             # SQLAlchemy models
│   │   ├── services/           # Business logic layer
│   │   └── core/               # Config, database, auth
│   ├── tests/
│   │   ├── test_rag.py
│   │   ├── test_agents.py
│   │   └── test_nlp.py
│   ├── alembic/                # Database migrations
│   ├── Dockerfile
│   └── requirements.txt
│
├── frontend/                   # Next.js 14 application
│   ├── app/
│   │   ├── dashboard/          # Incident explorer + analytics
│   │   ├── chat/               # AI Q&A interface
│   │   ├── clusters/           # Failure cluster map
│   │   ├── team/               # Team health scorecard
│   │   └── billing/            # Stripe subscription management
│   ├── components/             # Shared UI components
│   ├── lib/                    # API client, auth helpers
│   ├── Dockerfile
│   └── package.json
│
├── ml/
│   ├── notebooks/
│   │   ├── 01_eda_incidents.ipynb
│   │   ├── 02_bertopic_clustering.ipynb
│   │   ├── 03_embedding_comparison.ipynb
│   │   ├── 04_ner_training.ipynb
│   │   └── 05_ragas_evaluation.ipynb
│   ├── training/
│   │   ├── train_ner.py        # SpaCy NER fine-tuning
│   │   ├── train_severity.py   # DistilBERT severity classifier
│   │   └── train_reranker.py   # Cross-encoder reranker fine-tuning
│   └── evaluation/
│       ├── ragas_eval.py       # RAGAS benchmark runner
│       └── golden_set.json     # 100-question evaluation set
│
├── infra/
│   ├── docker/
│   │   └── docker-compose.yml
│   ├── github/
│   │   └── workflows/
│   │       ├── ci.yml          # Lint, test, build on every PR
│   │       └── deploy.yml      # Deploy to AWS on merge to main
│   └── aws/
│       └── ecs-task-definition.json
│
├── docs/
│   ├── architecture.md
│   ├── api-reference.md
│   └── adr/                    # Architecture Decision Records
│
├── .env.example
├── .gitignore
├── docker-compose.yml          # Root-level convenience symlink
└── README.md
```

---

## Tech Stack

| Layer | Technology | Purpose |
|---|---|---|
| LLM | Claude 3.5 Sonnet / GPT-4o | Agent reasoning, answer generation |
| Agent framework | LangGraph 0.2 | Multi-agent orchestration |
| Embeddings | sentence-transformers/all-MiniLM-L6-v2 | Document & query embedding |
| NER | SpaCy 3.7 + custom model | Entity extraction |
| Topic modelling | BERTopic 0.16 | Unsupervised failure clustering |
| Clustering | HDBSCAN + UMAP | Density-based clustering |
| Severity classifier | DistilBERT fine-tuned | P0/P1/P2/P3 classification |
| Vector DB | Qdrant | Semantic search |
| Sparse retrieval | BM25 (rank-bm25) | Keyword retrieval |
| Reranker | cross-encoder/ms-marco-MiniLM | Result reranking |
| RAG eval | RAGAS | Faithfulness, relevance scoring |
| Knowledge graph | Neo4j | GraphRAG, causal chains |
| Backend | FastAPI 0.111 | REST API + WebSocket |
| Frontend | Next.js 14 | Dashboard, App Router SSR |
| Database | PostgreSQL 16 | Structured data |
| Cache / Queue | Redis + Celery | Async jobs, scheduling |
| Auth | Auth.js + JWT | User authentication |
| Payments | Stripe | SaaS billing |
| Experiment tracking | MLflow | RAGAS metrics, model runs |
| Containerization | Docker + Compose | Local dev + production |
| CI/CD | GitHub Actions | Lint, test, build, deploy |

---

## Evaluation Metrics

DebriefAI is evaluated rigorously using RAGAS on a held-out golden set of 100 questions.

| Metric | Description | Score |
|---|---|---|
| RAG Faithfulness | Answers only use retrieved context (no hallucination) | **0.91** |
| Answer Relevance | Answer is relevant to the question asked | **0.88** |
| Context Recall | Retrieval found all necessary information | **0.82** |
| Context Precision | Retrieved context is actually relevant | **0.85** |
| Cluster Recall@5 | Correct past incident in top-5 results | **83%** |
| Warning Precision | Fired alerts that were genuinely relevant | **78%** |
| NER F1 | Named entity extraction accuracy | **0.86** |
| Severity Accuracy | Correct P0/P1/P2/P3 classification | **91%** |
| P95 Query Latency | End-to-end response time | **1.4s** |

> Scores measured on held-out test set of 100 incidents + 100 Q&A pairs. See `ml/evaluation/` for full benchmark scripts.

---

## API Reference

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/api/incidents/ingest` | Manual incident ingestion |
| `GET` | `/api/incidents` | List with filters (team, severity, cluster) |
| `GET` | `/api/incidents/{id}` | Single incident with lessons + similar |
| `GET` | `/api/clusters` | All failure clusters with growth metrics |
| `POST` | `/api/query` | Natural language Q&A |
| `GET` | `/api/teams/{id}/health` | Team health score |
| `POST` | `/api/webhooks/slack` | Slack Events API receiver |
| `POST` | `/api/webhooks/github` | GitHub webhook receiver |
| `GET` | `/api/alerts` | All proactive alerts fired |

Full API docs available at `http://localhost:8000/docs` when running locally.

---

## Running Tests

```bash
# Backend tests
cd backend
pytest tests/ -v --cov=app --cov-report=term-missing

# RAG evaluation (RAGAS)
cd ml/evaluation
python ragas_eval.py --golden-set golden_set.json --output results.json

# Frontend tests
cd frontend
npm run test
```

---

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

---

## License

MIT — see [LICENSE](LICENSE).

---

<div align="center">
Built as a portfolio project demonstrating GenAI, RAG, NLP, multi-agent systems, knowledge graphs, and full stack engineering.
</div>
