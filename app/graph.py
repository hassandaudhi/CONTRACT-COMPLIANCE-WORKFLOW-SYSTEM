from __future__ import annotations

from langgraph.graph import END, StateGraph

from app.nodes.entities import entities_node
from app.nodes.gate import gate_node
from app.nodes.ingest import ingest_node
from app.nodes.redlines import redlines_node
from app.nodes.repair import repair_node
from app.nodes.report import report_node
from app.nodes.risk import risk_node
from app.nodes.segment import segment_node
from app.nodes.validate import validate_node
from app.state import ContractState


# ── Routing functions ──────────────────────────────────────────────────────────

def validate_router(state: ContractState) -> str:
    """Route to 'repair' if validation failed, otherwise continue to 'gate'."""
    if not state.get("validation_ok", False):
        return "repair"
    return "gate"


def gate_router(state: ContractState) -> str:
    """Halt at END if approval is needed but not yet granted; otherwise proceed."""
    if state.get("needs_approval", False) and not state.get("approved", False):
        return "end"
    return "redlines"


# ── Graph construction ─────────────────────────────────────────────────────────

def build_graph() -> StateGraph:
    workflow = StateGraph(ContractState)

    # Register nodes
    workflow.add_node("ingest", ingest_node)
    workflow.add_node("segment", segment_node)
    workflow.add_node("entities", entities_node)
    workflow.add_node("risk", risk_node)
    workflow.add_node("validate", validate_node)
    workflow.add_node("repair", repair_node)
    workflow.add_node("gate", gate_node)
    workflow.add_node("redlines", redlines_node)
    workflow.add_node("report", report_node)

    # Linear path
    workflow.set_entry_point("ingest")
    workflow.add_edge("ingest", "segment")
    workflow.add_edge("segment", "entities")
    workflow.add_edge("entities", "risk")
    workflow.add_edge("risk", "validate")

    # Validate ↔ Repair loop
    workflow.add_conditional_edges(
        "validate",
        validate_router,
        {"repair": "repair", "gate": "gate"},
    )
    workflow.add_edge("repair", "validate")

    # Governance gate
    workflow.add_conditional_edges(
        "gate",
        gate_router,
        {"end": END, "redlines": "redlines"},
    )

    # Terminal path
    workflow.add_edge("redlines", "report")
    workflow.add_edge("report", END)

    return workflow.compile()


# Module-level compiled graph — import and call graph.invoke(state)
graph = build_graph()
