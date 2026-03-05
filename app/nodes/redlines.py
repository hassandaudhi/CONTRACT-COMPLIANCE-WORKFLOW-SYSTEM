from __future__ import annotations

import json
import re

from langchain_core.messages import HumanMessage

from app.llm import get_llm
from app.schemas import RedlineItem
from app.state import ContractState

_REDLINE_PROMPT = """\
You are a contract attorney. The following clause has been flagged as a {severity} risk.

CLAUSE:
{clause}

IDENTIFIED RISK:
{description}

Provide a concrete, legally sound redline that mitigates this risk.
Return ONLY the following JSON object — no explanation, no markdown:
{{
  "clause": "<original clause, max 120 chars>",
  "issue": "<brief issue summary, max 80 chars>",
  "suggestion": "<full rewritten clause text that removes or mitigates the risk>",
  "severity": "{severity}"
}}"""


def _parse_json_response(text: str) -> dict:
    text = re.sub(r"```(?:json)?\s*", "", text)
    text = re.sub(r"```\s*", "", text).strip()
    start = text.find("{")
    end = text.rfind("}")
    if start != -1 and end != -1:
        text = text[start : end + 1]
    return json.loads(text)


def redlines_node(state: ContractState) -> ContractState:
    """Generate redline suggestions for high and medium severity risks."""
    risks = state.get("risks", [])
    errors = list(state.get("errors", []))
    llm = get_llm()
    redlines = []

    target_risks = [r for r in risks if r.get("severity") in ("high", "medium")]
    print(f"[redlines] Generating redlines for {len(target_risks)} high/medium risk(s)...")

    for risk in target_risks:
        try:
            prompt = _REDLINE_PROMPT.format(
                severity=risk.get("severity", "medium"),
                clause=risk.get("clause", "")[:600],
                description=risk.get("description", ""),
            )
            response = llm.invoke([HumanMessage(content=prompt)])
            data = _parse_json_response(response.content)
            item = RedlineItem(**data)
            redlines.append(item.model_dump())
        except Exception as exc:
            msg = f"Redline failed for clause '{risk.get('clause', '')[:60]}': {str(exc)[:100]}"
            errors.append(msg)
            print(f"[redlines] ⚠ {msg}")

    print(f"[redlines] Generated {len(redlines)} redline(s)")
    return {**state, "redlines": redlines, "errors": errors}
 