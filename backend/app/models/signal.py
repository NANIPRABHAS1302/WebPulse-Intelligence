"""
Pydantic models for competitive analysis signals.
===================================================
Defines SWOT analysis, competitive signals, and full analysis result schemas.
"""

from __future__ import annotations

from typing import Optional
from pydantic import BaseModel, Field


# ---------------------------------------------------------------------------
# SWOT Analysis
# ---------------------------------------------------------------------------
class SWOTAnalysis(BaseModel):
    """Classic SWOT breakdown."""
    strengths: list[str] = Field(default_factory=list, description="Internal strengths")
    weaknesses: list[str] = Field(default_factory=list, description="Internal weaknesses")
    opportunities: list[str] = Field(default_factory=list, description="External opportunities")
    threats: list[str] = Field(default_factory=list, description="External threats")


# ---------------------------------------------------------------------------
# Competitive Signal
# ---------------------------------------------------------------------------
class CompetitiveSignal(BaseModel):
    """A single competitive intelligence signal detected from research data."""
    signal_type: str = Field(..., description="Category: pricing, product, hiring, partnership, expansion, etc.")
    title: str = Field(..., description="Short signal headline")
    description: str = Field(..., description="Detailed explanation of the signal")
    impact: str = Field(default="medium", description="Impact level: low, medium, high, critical")
    source: Optional[str] = Field(default=None, description="Where this signal was found")
    recommended_action: Optional[str] = Field(default=None, description="Suggested response to this signal")


# ---------------------------------------------------------------------------
# Risk & Opportunity Assessments
# ---------------------------------------------------------------------------
class RiskAssessment(BaseModel):
    """Risk evaluation from the analysis agent."""
    risk_level: str = Field(default="medium", description="Overall risk: low, medium, high")
    key_risks: list[str] = Field(default_factory=list, description="Top risks identified")
    mitigation_strategies: list[str] = Field(default_factory=list, description="Suggested mitigations")


class OpportunityAssessment(BaseModel):
    """Opportunity evaluation from the analysis agent."""
    opportunity_level: str = Field(default="medium", description="Overall opportunity: low, medium, high")
    key_opportunities: list[str] = Field(default_factory=list, description="Top opportunities identified")
    capture_strategies: list[str] = Field(default_factory=list, description="How to capitalize")


# ---------------------------------------------------------------------------
# Full Analysis Result
# ---------------------------------------------------------------------------
class AnalysisResult(BaseModel):
    """Complete output from the Analysis Agent."""
    company: str
    swot: SWOTAnalysis = Field(default_factory=SWOTAnalysis)
    competitive_signals: list[CompetitiveSignal] = Field(default_factory=list)
    risk_assessment: RiskAssessment = Field(default_factory=RiskAssessment)
    opportunity_assessment: OpportunityAssessment = Field(default_factory=OpportunityAssessment)
    market_trends: list[str] = Field(default_factory=list, description="Relevant market trends")
    status: str = Field(default="success")
