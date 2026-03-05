from __future__ import annotations

import re

from app.state import ContractState


def segment_node(state: ContractState) -> ContractState:
    """Split the contract into logical clauses using heuristic rules."""
    text = state.get("raw_text", "")

    # Strategy 1: Split on numbered section headers (e.g., "1. TERM", "2. PAYMENT")
    section_pattern = r"\n(?=\d+[\.\)]\s+[A-Z])"
    sections = re.split(section_pattern, text)

    if len(sections) < 3:
        # Strategy 2: Split on SECTION / ARTICLE / CLAUSE keywords
        sections = re.split(
            r"\n(?=(?:SECTION|ARTICLE|CLAUSE)\s+\d+)", text, flags=re.IGNORECASE
        )

    if len(sections) < 3:
        # Strategy 3: Fall back to double-newline paragraph splitting
        sections = re.split(r"\n\s*\n", text)

    # Clean and filter out very short fragments
    clauses = [s.strip() for s in sections if s.strip() and len(s.strip()) > 30]

    if not clauses:
        clauses = [text.strip()]

    print(f"[segment] Split into {len(clauses)} clause(s)")
    return {**state, "clauses": clauses}
