from __future__ import annotations

from langchain_core.messages import HumanMessage

from app.llm import get_llm
from app.state import ContractState

_RISK_PROMPT = """\
You are a senior contract risk analyst. Analyze the contract clauses below and identify all contractual risks.

CONTRACT CLAUSES:
{clauses}

Return ONLY a valid JSON object — no explanation, no markdown fences, no extra text. Use exactly this schema:
{{
  "risks": [
    {{
      "clause": "<verbatim opening of the risky clause, max 120 chars>",
      "risk_type": "<one of: liability|termination|ip|payment|indemnification|auto_renewal|confidentiality|other>",
      "severity": "<one of: high|medium|low>",
      "description": "<concise explanation of why this is risky>",
      "score": <integer 0-100>
    }}
  ],
  "overall_score": <integer 0-100, weighted average of individual scores>
}}

Focus on: unlimited liability, unfair unilateral termination, IP ownership transfer, auto-renewal with no opt-out, weak indemnification, payment penalty clauses.
Identify ALL significant risks. Return at least one risk if any concern exists."""


def risk_node(state: ContractState) -> ContractState:
    """Call Gemini to produce a structured JSON risk report."""
    # Skip LLM call when resuming from a checkpoint with valid cached results
    if state.get("validation_ok") and state.get("risks"):
        print("[risk] Cached results present — skipping LLM call")
        return state

    clauses = state.get("clauses", [])
    clauses_text = "\n\n---\n\n".join(clauses)
    prompt = _RISK_PROMPT.format(clauses=clauses_text)

    print(f"[risk] Sending {len(clauses)} clause(s) to LLM for analysis...")
    llm = get_llm()
    response = llm.invoke([HumanMessage(content=prompt)])
    raw_output = response.content
    print(f"[risk] Received {len(raw_output):,} chars from LLM")

    return {
        **state,
        "risk_raw_output": raw_output,
        "repair_attempts": 0,
        "validation_ok": False,
    }
