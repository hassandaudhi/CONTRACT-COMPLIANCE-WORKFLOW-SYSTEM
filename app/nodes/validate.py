from __future__ import annotations

import re

from pydantic import ValidationError

from app.schemas import RiskOutput
from app.state import ContractState

MAX_REPAIR_ATTEMPTS = 3


def _extract_json(text: str) -> str:
    """Strip markdown fences and extract the outermost JSON object."""
    # Remove ```json ... ``` or ``` ... ``` wrappers
    text = re.sub(r"```(?:json)?\s*", "", text)
    text = re.sub(r"```\s*", "", text)
    # Trim to the outermost { ... }
    start = text.find("{")
    end = text.rfind("}")
    if start != -1 and end != -1 and end > start:
        return text[start : end + 1]
    return text.strip()


def validate_node(state: ContractState) -> ContractState:
    """Validate the LLM JSON output against RiskOutput schema."""
    # Pass-through when resuming from a checkpoint that already succeeded
    if state.get("validation_ok") and state.get("risks"):
        print("[validate] Already validated — passing through")
        return state

    raw = state.get("risk_raw_output", "")
    repair_attempts = state.get("repair_attempts", 0)
    errors = list(state.get("errors", []))

    # Hard cap: give up after MAX_REPAIR_ATTEMPTS cycles
    if repair_attempts >= MAX_REPAIR_ATTEMPTS:
        msg = (
            f"Max repair attempts ({MAX_REPAIR_ATTEMPTS}) reached. "
            "Risk analysis is incomplete — proceeding with empty risk list."
        )
        errors.append(msg)
        print(f"[validate] ⚠ {msg}")
        return {
            **state,
            "validation_ok": True,
            "risks": [],
            "risk_score": 0,
            "errors": errors,
        }

    cleaned = _extract_json(raw)
    try:
        parsed = RiskOutput.model_validate_json(cleaned)
        risks = [r.model_dump() for r in parsed.risks]
        print(
            f"[validate] ✓ Validation passed — {len(risks)} risk(s), "
            f"overall_score={parsed.overall_score}"
        )
        return {
            **state,
            "validation_ok": True,
            "risks": risks,
            "risk_score": parsed.overall_score,
            "errors": errors,
        }
    except (ValidationError, Exception) as exc:
        repair_attempts += 1
        error_msg = f"Validation attempt {repair_attempts} failed: {str(exc)[:300]}"
        errors.append(error_msg)
        print(f"[validate] ✗ {error_msg}")
        return {
            **state,
            "validation_ok": False,
            "repair_attempts": repair_attempts,
            "errors": errors,
        }
