"""
Pydantic models for reports and battlecards.
=============================================
Defines schemas for the Reporting Agent output.
"""

from __future__ import annotations

from typing import Optional
from pydantic import BaseModel, Field


# ---------------------------------------------------------------------------
# Battlecard
# ---------------------------------------------------------------------------
class Battlecard(BaseModel):
    """Sales battlecard for competitive selling."""
    company_name: str = Field(..., description="Target competitor name")
    elevator_pitch: str = Field(default="", description="Quick company summary for reps")
    strengths_vs_us: list[str] = Field(default_factory=list, description="Where the competitor is strong")
    weaknesses_vs_us: list[str] = Field(default_factory=list, description="Where the competitor is weak")
    win_themes: list[str] = Field(default_factory=list, description="Key angles to win against them")
    loss_reasons: list[str] = Field(default_factory=list, description="Common reasons deals are lost to them")
    objection_handling: list[dict] = Field(
        default_factory=list,
        description="List of {objection, response} pairs for sales reps",
    )
    talking_points: list[str] = Field(default_factory=list, description="Go-to talking points in deals")
    pricing_intel: Optional[str] = Field(default=None, description="Known pricing information")
    target_personas: list[str] = Field(default_factory=list, description="Who they sell to")


# ---------------------------------------------------------------------------
# Intelligence Report
# ---------------------------------------------------------------------------
class IntelligenceReport(BaseModel):
    """Full competitive intelligence report."""
    company_name: str
    report_title: str = Field(default="", description="Report title")
    executive_overview: str = Field(default="", description="High-level overview for leadership")
    market_landscape: str = Field(default="", description="Current market context")
    competitive_positioning: str = Field(default="", description="How the competitor is positioned")
    product_analysis: str = Field(default="", description="Deep-dive into products/services")
    go_to_market_strategy: str = Field(default="", description="Their GTM approach")
    financial_outlook: str = Field(default="", description="Financial health / trajectory")
    strategic_implications: str = Field(default="", description="What this means for our business")
    key_takeaways: list[str] = Field(default_factory=list, description="Top 5 takeaways")


# ---------------------------------------------------------------------------
# Executive Summary
# ---------------------------------------------------------------------------
class ExecutiveSummary(BaseModel):
    """C-level executive summary — concise and action-oriented."""
    company_name: str
    one_liner: str = Field(default="", description="Single-sentence summary")
    key_findings: list[str] = Field(default_factory=list, description="Top findings")
    recommended_actions: list[str] = Field(default_factory=list, description="Immediate next steps")
    risk_summary: str = Field(default="", description="Risk posture summary")
    opportunity_summary: str = Field(default="", description="Opportunity summary")
    confidence_level: str = Field(default="medium", description="Confidence in analysis: low, medium, high")


# ---------------------------------------------------------------------------
# Recommendations (output of Recommendation Agent)
# ---------------------------------------------------------------------------
class StrategicRecommendation(BaseModel):
    """A single strategic recommendation."""
    category: str = Field(..., description="Category: strategic, sales, gtm, product")
    title: str = Field(..., description="Short recommendation headline")
    description: str = Field(..., description="Detailed recommendation")
    priority: str = Field(default="medium", description="Priority: low, medium, high, critical")
    timeline: Optional[str] = Field(default=None, description="Suggested timeline")
    expected_impact: Optional[str] = Field(default=None, description="Expected outcome")


class RecommendationResult(BaseModel):
    """Full output from the Recommendation Agent."""
    company: str
    strategic_recommendations: list[StrategicRecommendation] = Field(default_factory=list)
    sales_recommendations: list[StrategicRecommendation] = Field(default_factory=list)
    gtm_actions: list[StrategicRecommendation] = Field(default_factory=list)
    executive_summary: str = Field(default="", description="Brief summary of all recommendations")
    status: str = Field(default="success")


# ---------------------------------------------------------------------------
# Full Report Response
# ---------------------------------------------------------------------------
class ReportResponse(BaseModel):
    """Complete response from POST /report."""
    company: str
    battlecard: Battlecard
    intelligence_report: IntelligenceReport
    executive_summary: ExecutiveSummary
    status: str = Field(default="success")
