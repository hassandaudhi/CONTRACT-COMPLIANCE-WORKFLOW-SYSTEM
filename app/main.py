"""
FastAPI application.

Run with:
  uvicorn app.main:app --reload

Then test with:
  curl -X POST http://localhost:8000/analyze \\
    -H "Content-Type: application/json" \\
    -d '{"text": "...", "auto_approve": false}'
"""
from __future__ import annotations

import uuid

from fastapi import FastAPI, HTTPException

from app.checkpoint import checkpoint_manager
from app.graph import graph
from app.schemas import AnalyzeRequest, AnalyzeResponse, RedlineItem, RiskItem

app = FastAPI(
    title="Contract Compliance Engine",
    description="Governance-first LLM orchestration for contract risk assessment",
    version="1.0.0",
)


@app.get("/health", tags=["Health"])
def health_check() -> dict:
    return {"status": "ok"}


@app.post("/analyze", response_model=AnalyzeResponse, tags=["Analysis"])
def analyze_contract(request: AnalyzeRequest) -> AnalyzeResponse:
    """
    Analyze a contract for risks and optionally generate redlines.

    - If `thread_id` is provided, the system loads any existing checkpoint for
      that thread (enabling the two-run approval flow).
    - Set `approved=True` (or `auto_approve=True`) to bypass the approval gate
      and generate redlines + the full report.
    """
    thread_id = request.thread_id or str(uuid.uuid4())[:8]
    approved = request.approved or request.auto_approve

    # ── Load checkpoint if a thread_id was supplied ────────────────────────────
    state: dict | None = None
    if request.thread_id:
        state = checkpoint_manager.load(request.thread_id)

    if state is None:
        state = {
            "raw_text": request.text,
            "clauses": [],
            "entities": {},
            "risk_score": 0,
            "risks": [],
            "risk_raw_output": "",
            "redlines": [],
            "report_md": "",
            "needs_approval": False,
            "approved": approved,
            "validation_ok": False,
            "repair_attempts": 0,
            "errors": [],
            "thread_id": thread_id,
        }
    else:
        state["approved"] = approved

    # ── Run the graph ──────────────────────────────────────────────────────────
    try:
        result = graph.invoke(state)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc

    # ── Persist checkpoint ─────────────────────────────────────────────────────
    checkpoint_manager.save(thread_id, dict(result))

    # ── Build response ─────────────────────────────────────────────────────────
    return AnalyzeResponse(
        risk_score=result.get("risk_score", 0),
        needs_approval=result.get("needs_approval", False),
        approved=result.get("approved", False),
        risks=[RiskItem(**r) for r in result.get("risks", [])],
        redlines=[RedlineItem(**r) for r in result.get("redlines", [])],
        report_md=result.get("report_md", ""),
        errors=result.get("errors", []),
    )
