"""
RAGAS evaluation pipeline for DebriefAI RAG system.

Evaluates:
- Faithfulness:      Does answer only use retrieved context? (hallucination check)
- Answer Relevance:  Is the answer relevant to the question?
- Context Recall:    Did retrieval find all necessary information?
- Context Precision: Is retrieved context actually relevant (no noise)?

Usage:
    python ragas_eval.py --golden-set golden_set.json --output results.json
    python ragas_eval.py --golden-set golden_set.json --log-mlflow
"""

import json
import argparse
import mlflow
from datetime import datetime
from datasets import Dataset
from ragas import evaluate
from ragas.metrics import (
    faithfulness,
    answer_relevancy,
    context_recall,
    context_precision,
)


def load_golden_set(path: str) -> list[dict]:
    """
    Golden set format:
    [
      {
        "question": "What caused the March 14 payment outage?",
        "ground_truth": "Redis connection pool exhaustion under high checkout load.",
        "answer": "...",           # filled at eval time
        "contexts": ["...", "..."] # filled at eval time
      },
      ...
    ]
    """
    with open(path) as f:
        return json.load(f)


def run_rag_on_golden_set(golden_set: list[dict], api_url: str) -> list[dict]:
    """Call DebriefAI's /api/query endpoint for each question."""
    import httpx

    results = []
    for item in golden_set:
        resp = httpx.post(
            f"{api_url}/api/query",
            json={"query": item["question"]},
            timeout=30.0,
        )
        data = resp.json()
        results.append({
            "question": item["question"],
            "answer": data["answer"],
            "contexts": data["source_chunks"],
            "ground_truth": item["ground_truth"],
        })
    return results


def evaluate_rag(results: list[dict]) -> dict:
    """Run RAGAS evaluation on query results."""
    dataset = Dataset.from_list(results)

    scores = evaluate(
        dataset,
        metrics=[
            faithfulness,
            answer_relevancy,
            context_recall,
            context_precision,
        ],
    )

    return {
        "faithfulness": float(scores["faithfulness"]),
        "answer_relevancy": float(scores["answer_relevancy"]),
        "context_recall": float(scores["context_recall"]),
        "context_precision": float(scores["context_precision"]),
        "evaluated_at": datetime.utcnow().isoformat(),
        "n_questions": len(results),
    }


def log_to_mlflow(scores: dict, run_name: str = "ragas-eval"):
    """Log scores to MLflow for tracking over time."""
    mlflow.set_experiment("debriefai-rag")
    with mlflow.start_run(run_name=run_name):
        mlflow.log_metrics({
            "faithfulness": scores["faithfulness"],
            "answer_relevancy": scores["answer_relevancy"],
            "context_recall": scores["context_recall"],
            "context_precision": scores["context_precision"],
        })
        mlflow.log_param("n_questions", scores["n_questions"])
        mlflow.log_param("evaluated_at", scores["evaluated_at"])
    print("Scores logged to MLflow.")


def print_report(scores: dict):
    print("\n" + "═" * 50)
    print("  DebriefAI — RAGAS Evaluation Report")
    print("═" * 50)
    print(f"  Questions evaluated:  {scores['n_questions']}")
    print(f"  Evaluated at:         {scores['evaluated_at']}")
    print("─" * 50)
    print(f"  Faithfulness:         {scores['faithfulness']:.3f}  (target > 0.85)")
    print(f"  Answer relevancy:     {scores['answer_relevancy']:.3f}  (target > 0.80)")
    print(f"  Context recall:       {scores['context_recall']:.3f}  (target > 0.75)")
    print(f"  Context precision:    {scores['context_precision']:.3f}  (target > 0.80)")
    print("═" * 50)

    if scores["faithfulness"] < 0.75:
        print("\n  ⚠️  WARNING: Faithfulness below 0.75 — hallucination risk HIGH")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--golden-set", required=True, help="Path to golden_set.json")
    parser.add_argument("--output", help="Save results to JSON file")
    parser.add_argument("--api-url", default="http://localhost:8000")
    parser.add_argument("--log-mlflow", action="store_true")
    args = parser.parse_args()

    golden_set = load_golden_set(args.golden_set)
    print(f"Loaded {len(golden_set)} questions from golden set.")

    print("Running RAG queries...")
    results = run_rag_on_golden_set(golden_set, args.api_url)

    print("Computing RAGAS scores...")
    scores = evaluate_rag(results)

    print_report(scores)

    if args.output:
        with open(args.output, "w") as f:
            json.dump({"scores": scores, "results": results}, f, indent=2)
        print(f"\nFull results saved to {args.output}")

    if args.log_mlflow:
        log_to_mlflow(scores)
