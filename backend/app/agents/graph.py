"""
DebriefAI LangGraph multi-agent orchestration.

Graph flow:
  NEW_INCIDENT
      │
      ▼
  ingestion_agent       ← normalizes + runs NLP pipeline
      │
      ▼
  similarity_agent      ← hybrid RAG retrieval (BM25 + vector + RRF)
      │
      ▼
  pattern_agent         ← cluster growth analysis, recurrence scoring
      │
      ├── (pattern found, confidence > threshold) ──► warning_agent → Slack alert
      │
      ▼
  lesson_extractor      ← LLM extracts structured lesson
      │
      ▼
  END (stored in DB + graph)

Weekly schedule:
  report_generator      ← digest per team, triggered by Celery beat
"""

from typing import TypedDict, Annotated, Sequence
from langgraph.graph import StateGraph, END
from langgraph.graph.message import add_messages

from app.agents.ingestion import run_ingestion
from app.agents.similarity import run_similarity
from app.agents.pattern import run_pattern
from app.agents.warning import run_warning
from app.agents.lesson import run_lesson_extractor


class IncidentState(TypedDict):
    """Shared state passed between agents."""
    incident_id: str
    raw_text: str
    processed_text: str
    entities: dict
    embeddings: list[float]
    similar_incidents: list[dict]
    cluster_id: str | None
    pattern_confidence: float
    pattern_summary: str
    lesson: dict | None
    warning_sent: bool
    messages: Annotated[Sequence, add_messages]


def route_after_pattern(state: IncidentState) -> str:
    """Route to warning agent if pattern confidence is high enough."""
    if state["pattern_confidence"] >= 0.75:
        return "warning_agent"
    return "lesson_extractor"


def build_incident_graph() -> StateGraph:
    graph = StateGraph(IncidentState)

    graph.add_node("ingestion_agent", run_ingestion)
    graph.add_node("similarity_agent", run_similarity)
    graph.add_node("pattern_agent", run_pattern)
    graph.add_node("warning_agent", run_warning)
    graph.add_node("lesson_extractor", run_lesson_extractor)

    graph.set_entry_point("ingestion_agent")

    graph.add_edge("ingestion_agent", "similarity_agent")
    graph.add_edge("similarity_agent", "pattern_agent")
    graph.add_conditional_edges(
        "pattern_agent",
        route_after_pattern,
        {
            "warning_agent": "warning_agent",
            "lesson_extractor": "lesson_extractor",
        }
    )
    graph.add_edge("warning_agent", "lesson_extractor")
    graph.add_edge("lesson_extractor", END)

    return graph.compile()


# Compiled graph — import and invoke from services
incident_pipeline = build_incident_graph()
