from __future__ import annotations

from app.config import RISK_THRESHOLD
from app.state import ContractState


def gate_node(state: ContractState) -> ContractState:
    """Enforce the risk-based approval policy gate."""
    risk_score = state.get("risk_score", 0)
    approved = state.get("approved", False)
    needs_approval = risk_score >= RISK_THRESHOLD

    print(
        f"[gate] risk_score={risk_score} | threshold={RISK_THRESHOLD} | "
        f"needs_approval={needs_approval} | approved={approved}"
    )

    report_md = state.get("report_md", "")

    if needs_approval and not approved:
        report_md = (
            f"# Contract Risk Assessment\n\n"
            f"**Status: ⚠️ AWAITING APPROVAL**\n\n"
            f"| Field | Value |\n"
            f"|-------|-------|\n"
            f"| Risk Score | **{risk_score}/100** |\n"
            f"| Threshold | {RISK_THRESHOLD} |\n"
            f"| Risks Found | {len(state.get('risks', []))} |\n\n"
            f"This contract has been flagged as high-risk. "
            f"Redline suggestions and the full report will only be generated after approval.\n\n"
            f"**To continue, re-run with `--approved` and `--thread-id <id>`.**"
        )

    return {
        **state,
        "needs_approval": needs_approval,
        "report_md": report_md,
    }
