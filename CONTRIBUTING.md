# Contributing to DebriefAI

Thank you for your interest in contributing. This document outlines the process for contributing code, reporting issues, and suggesting features.

---

## Getting Started

### 1. Fork and clone

```bash
git clone https://github.com/YOUR_USERNAME/debriefai.git
cd debriefai
git remote add upstream https://github.com/ORIGINAL_USERNAME/debriefai.git
```

### 2. Set up local environment

```bash
cp .env.example .env
# Fill in your API keys

docker compose up -d
cd backend && pip install -r requirements.txt -r requirements-dev.txt
cd frontend && npm install
```

### 3. Create a feature branch

Always branch from `develop`, not `main`.

```bash
git checkout develop
git pull upstream develop
git checkout -b feat/your-feature-name
```

---

## Branch Naming

| Type | Pattern | Example |
|---|---|---|
| Feature | `feat/description` | `feat/add-neo4j-graph-builder` |
| Bug fix | `fix/description` | `fix/qdrant-connection-retry` |
| Documentation | `docs/description` | `docs/update-api-reference` |
| Refactor | `refactor/description` | `refactor/rag-retriever-cleanup` |
| ML experiment | `ml/description` | `ml/bertopic-hyperparameter-tuning` |

---

## Commit Messages

Follow [Conventional Commits](https://www.conventionalcommits.org/):

```
type(scope): short description

feat(rag): add BM25 sparse retrieval to hybrid pipeline
fix(agents): handle empty similarity results in pattern agent
docs(readme): add RAGAS evaluation scores table
test(nlp): add NER extraction unit tests
refactor(graph): extract cypher queries into query library
```

---

## Pull Request Process

1. Make sure all CI checks pass (lint, type check, tests)
2. Write or update tests for any changed code
3. Update the README if you add new environment variables or features
4. Reference the relevant issue in your PR description: `Closes #42`
5. Request review from at least one other contributor

### PR Title Format

```
feat(agents): add autonomous resolution agent with GitHub PR creation
```

---

## Code Style

### Python (backend + ml)
- Formatter: **ruff** (`ruff format .`)
- Linter: **ruff** (`ruff check .`)
- Type checker: **mypy** (`mypy app/`)
- Docstrings: Google style for all public functions and classes

### TypeScript (frontend)
- Formatter: **Prettier** (`npm run format`)
- Linter: **ESLint** (`npm run lint`)
- Type checker: **tsc** (`npm run type-check`)

Run all checks before pushing:

```bash
# Backend
cd backend
ruff check . && ruff format . && mypy app/ && pytest tests/ -v

# Frontend
cd frontend
npm run lint && npm run type-check && npm run build
```

---

## Testing

### Backend

```bash
cd backend
pytest tests/ -v --cov=app --cov-report=term-missing
```

Tests live in `backend/tests/`. Match the structure of `backend/app/`:
- `tests/test_rag.py` for `app/rag/`
- `tests/test_agents.py` for `app/agents/`
- `tests/test_nlp.py` for `app/nlp/`

### ML evaluation

After any change to the RAG pipeline, run the RAGAS evaluation and include scores in your PR:

```bash
cd ml/evaluation
python ragas_eval.py --golden-set golden_set.json --output results.json
```

---

## Reporting Issues

Use the GitHub issue tracker. Include:

- **Environment**: OS, Python version, Docker version
- **What you expected** to happen
- **What actually happened**
- **Steps to reproduce**
- **Logs** if available (redact any API keys)

---

## Security Issues

Do **not** open a public issue for security vulnerabilities. Email `security@debriefai.com` instead with:
- Description of the vulnerability
- Steps to reproduce
- Potential impact

We will respond within 48 hours.

---

## Questions

Open a [GitHub Discussion](https://github.com/YOUR_USERNAME/debriefai/discussions) for questions that aren't bug reports or feature requests.
