from __future__ import annotations

import re
from typing import Any

from app.state import ContractState


def entities_node(state: ContractState) -> ContractState:
    """Extract parties, dates, and financial terms using regex heuristics."""
    text = state.get("raw_text", "")
    entities: dict[str, Any] = {}

    # Parties: "between <PartyA> and <PartyB>"
    party_match = re.search(
        r"between\s+([A-Z][^,\n]{3,60?})\s+(?:\([^)]+\)\s+)?and\s+([A-Z][^,\n]{3,60?})"
        r"[\s,\.]",
        text,
        re.IGNORECASE,
    )
    if party_match:
        entities["party_a"] = party_match.group(1).strip()
        entities["party_b"] = party_match.group(2).strip()

    # Dates (written-out form)
    date_matches = re.findall(
        r"\b(?:January|February|March|April|May|June|July|August|"
        r"September|October|November|December)\s+\d{1,2},\s+\d{4}\b",
        text,
    )
    if date_matches:
        entities["dates"] = list(dict.fromkeys(date_matches))  # deduplicate, preserve order

    # Currency values
    currency_matches = re.findall(r"\$[\d,]+(?:\.\d{2})?", text)
    if currency_matches:
        entities["currency_values"] = list(dict.fromkeys(currency_matches))

    print(f"[entities] Extracted keys: {list(entities.keys())}")
    return {**state, "entities": entities}
