from __future__ import annotations

from typing import Literal, Optional

from pydantic import BaseModel


class RiskItem(BaseModel):
    clause: str
    risk_type: str
    severity: Literal["high", "medium", "low"]
    description: str
    score: int


class RiskOutput(BaseModel):
    risks: list[RiskItem]
    overall_score: int


class RedlineItem(BaseModel):
    clause: str
    issue: str
    suggestion: str
    severity: Literal["high", "medium", "low"]


class AnalyzeRequest(BaseModel):
    text: str
    auto_approve: bool = False
    thread_id: Optional[str] = None
    approved: bool = False


class AnalyzeResponse(BaseModel):
    risk_score: int
    needs_approval: bool
    approved: bool
    risks: list[RiskItem]
    redlines: list[RedlineItem]
    report_md: str
    errors: list[str]
