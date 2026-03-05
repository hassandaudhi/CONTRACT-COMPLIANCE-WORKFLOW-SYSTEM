from __future__ import annotations

from langchain_core.messages import HumanMessage

from app.llm import get_llm
from app.state import ContractState

_REPAIR_PROMPT = """\
The JSON below is either malformed or does not match the required schema. Fix it.

INVALID JSON:
{invalid_json}

VALIDATION ERROR:
{error}

Required schema (return ONLY this structure, no extra text, no markdown):
{{
  "risks": [
    {{
      "clause": "string",
      "risk_type": "string",
      "severity": "high|medium|low",
      "description": "string",
      "score": integer
    }}
  ],
  "overall_score": integer
}}

Return ONLY the corrected raw JSON object. Nothing else."""


def repair_node(state: ContractState) -> ContractState:
    """Ask the LLM to fix a malformed JSON risk output."""
    invalid_json = state.get("risk_raw_output", "")
    errors = state.get("errors", [])
    last_error = errors[-1] if errors else "Unknown validation error"
    attempt = state.get("repair_attempts", 0)

    print(f"[repair] Repair attempt {attempt} — asking LLM to fix JSON...")

    prompt = _REPAIR_PROMPT.format(
        invalid_json=invalid_json[:3000],
        error=last_error,
    )

    llm = get_llm()
    response = llm.invoke([HumanMessage(content=prompt)])
    print(f"[repair] Received repaired output ({len(response.content):,} chars)")

    # Overwrite raw output; validate_node will re-check on the next iteration
    return {**state, "risk_raw_output": response.content}
