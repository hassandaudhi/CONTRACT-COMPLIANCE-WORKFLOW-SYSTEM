from __future__ import annotations

from datetime import datetime

from app.state import ContractState

_SEVERITY_ICON = {"high": "🔴", "medium": "🟡", "low": "🟢"}
_RISK_LABEL = {
    range(0, 40): "✅ LOW RISK — Minor issues identified.",
    range(40, 70): "⚠️ MEDIUM RISK — Notable issues that should be addressed.",
    range(70, 101): "🔴 HIGH RISK — Significant issues requiring immediate attention.",
}


def _risk_label(score: int) -> str:
    for rng, label in _RISK_LABEL.items():
        if score in rng:
            return label
    return "Unknown"


def report_node(state: ContractState) -> ContractState:
    """Compile the final markdown risk assessment report."""
    risks = state.get("risks", [])
    redlines = state.get("redlines", [])
    risk_score = state.get("risk_score", 0)
    entities = state.get("entities", {})
    errors = state.get("errors", [])

    lines: list[str] = []

    # ── Header ────────────────────────────────────────────────────────────────
    lines.append("# Contract Risk Assessment Report")
    lines.append(f"\n_Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}_\n")

    # ── Summary ───────────────────────────────────────────────────────────────
    lines.append("## Summary\n")
    if entities.get("party_a") and entities.get("party_b"):
        lines.append(f"- **Party A:** {entities['party_a']}")
        lines.append(f"- **Party B:** {entities['party_b']}")
    if entities.get("dates"):
        lines.append(f"- **Dates found:** {', '.join(entities['dates'])}")
    if entities.get("currency_values"):
        lines.append(f"- **Financial terms:** {', '.join(entities['currency_values'])}")

    # ── Risk Score ────────────────────────────────────────────────────────────
    lines.append(f"\n## Overall Risk Score: {risk_score}/100\n")
    lines.append(f"> {_risk_label(risk_score)}\n")

    # ── Risk Table ────────────────────────────────────────────────────────────
    if risks:
        lines.append("## Identified Risks\n")
        lines.append("| # | Severity | Type | Score | Description |")
        lines.append("|---|----------|------|-------|-------------|")
        for i, risk in enumerate(risks, 1):
            sev = risk.get("severity", "low")
            icon = _SEVERITY_ICON.get(sev, "")
            desc = risk.get("description", "")[:90].replace("|", "/")
            lines.append(
                f"| {i} | {icon} {sev.upper()} "
                f"| {risk.get('risk_type', '-')} "
                f"| {risk.get('score', 0)} "
                f"| {desc} |"
            )
    else:
        lines.append("## Identified Risks\n\n_No risks detected._\n")

    # ── Redlines ──────────────────────────────────────────────────────────────
    if redlines:
        lines.append("\n## Recommended Redlines\n")
        for i, rl in enumerate(redlines, 1):
            sev = rl.get("severity", "medium")
            icon = _SEVERITY_ICON.get(sev, "")
            lines.append(f"### Redline {i}: {icon} {rl.get('issue', 'Issue')}\n")
            original = rl.get("clause", "")[:200].replace("`", "'")
            lines.append(f"**Original clause:**\n> {original}\n")
            lines.append(f"**Suggested revision:**\n```\n{rl.get('suggestion', '')}\n```\n")

    # ── Processing Notes ──────────────────────────────────────────────────────
    if errors:
        lines.append("\n## Processing Notes\n")
        for err in errors:
            lines.append(f"- ⚠️ {err}")

    report_md = "\n".join(lines)
    print(f"[report] Report compiled ({len(report_md):,} chars)")
    return {**state, "report_md": report_md}
