"""
Analysis Agent
===============
Performs deep competitive analysis including SWOT, competitive signals,
risk assessment, and opportunity assessment using Gemini AI.
"""

import json
import logging

from app.services.gemini_service import gemini_service
from app.utils.prompts import ANALYSIS_PROMPT
from app.utils.helpers import truncate_text, display_company_name
from app.models.signal import (
    AnalysisResult,
    SWOTAnalysis,
    CompetitiveSignal,
    RiskAssessment,
    OpportunityAssessment,
)
from app.models.competitor import CompetitorProfile

logger = logging.getLogger("webpulse.agent.analysis")


class AnalysisAgent:
    """
    Competitive Intelligence Analyst.
    
    Takes a CompetitorProfile and generates a comprehensive competitive
    analysis including SWOT, competitive signals, risk/opportunity assessments.
    """

    def __init__(self):
        self.gemini = gemini_service

    def analyze(self, company_name: str, profile: CompetitorProfile) -> AnalysisResult:
        """
        Run the analysis pipeline.
        
        Args:
            company_name: Name of the company.
            profile: CompetitorProfile from the Research Agent.
            
        Returns:
            AnalysisResult with SWOT, signals, risk, and opportunities.
        """
        logger.info("📊 Analysis Agent starting for: %s", company_name)

        # Serialize the profile to a readable format for the prompt
        profile_text = json.dumps(profile.model_dump(), indent=2, default=str)
        profile_text = truncate_text(profile_text, 6000)

        # Build the prompt
        prompt = ANALYSIS_PROMPT.format(
            company_name=display_company_name(company_name),
            research_data=profile_text,
        )

        try:
            result = self.gemini.generate_json_response(prompt)
            logger.info("✅ Analysis Agent completed for: %s", company_name)
            return self._parse_analysis(company_name, result)

        except Exception as e:
            logger.error("❌ Analysis Agent failed for %s: %s", company_name, str(e))
            return AnalysisResult(
                company=display_company_name(company_name),
                swot=SWOTAnalysis(
                    strengths=["Analysis could not be completed — please retry"],
                    weaknesses=[],
                    opportunities=[],
                    threats=[],
                ),
            )

    def _parse_analysis(self, company_name: str, data: dict) -> AnalysisResult:
        """Parse the Gemini JSON response into an AnalysisResult."""
        
        # Parse SWOT
        swot_data = data.get("swot", {})
        swot = SWOTAnalysis(
            strengths=swot_data.get("strengths", []),
            weaknesses=swot_data.get("weaknesses", []),
            opportunities=swot_data.get("opportunities", []),
            threats=swot_data.get("threats", []),
        )

        # Parse competitive signals
        signals = []
        for sig in data.get("competitive_signals", []):
            try:
                signals.append(CompetitiveSignal(
                    signal_type=sig.get("signal_type", "general"),
                    title=sig.get("title", "Untitled Signal"),
                    description=sig.get("description", ""),
                    impact=sig.get("impact", "medium"),
                    source=sig.get("source"),
                    recommended_action=sig.get("recommended_action"),
                ))
            except Exception as e:
                logger.warning("Failed to parse signal: %s", str(e))
                continue

        # Parse risk assessment
        risk_data = data.get("risk_assessment", {})
        risk = RiskAssessment(
            risk_level=risk_data.get("risk_level", "medium"),
            key_risks=risk_data.get("key_risks", []),
            mitigation_strategies=risk_data.get("mitigation_strategies", []),
        )

        # Parse opportunity assessment
        opp_data = data.get("opportunity_assessment", {})
        opportunity = OpportunityAssessment(
            opportunity_level=opp_data.get("opportunity_level", "medium"),
            key_opportunities=opp_data.get("key_opportunities", []),
            capture_strategies=opp_data.get("capture_strategies", []),
        )

        return AnalysisResult(
            company=display_company_name(company_name),
            swot=swot,
            competitive_signals=signals,
            risk_assessment=risk,
            opportunity_assessment=opportunity,
            market_trends=data.get("market_trends", []),
        )


# ---------------------------------------------------------------------------
# Module-level singleton
# ---------------------------------------------------------------------------
analysis_agent = AnalysisAgent()
