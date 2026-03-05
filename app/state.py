from __future__ import annotations

from typing import Any, Optional, TypedDict


class ContractState(TypedDict, total=False):
    # Input
    raw_text: str
    thread_id: Optional[str]

    # Processing
    clauses: list[str]
    entities: dict[str, Any]

    # Risk analysis
    risk_score: int
    risks: list[dict]
    risk_raw_output: str

    # Validation / repair loop
    validation_ok: bool
    repair_attempts: int

    # Governance
    needs_approval: bool
    approved: bool

    # Outputs
    redlines: list[dict]
    report_md: str

    # Diagnostics
    errors: list[str]
