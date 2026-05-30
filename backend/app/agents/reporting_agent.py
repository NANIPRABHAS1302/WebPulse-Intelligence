"""
Reporting Agent
================
Generates professional battlecards, intelligence reports, and
executive summaries using Gemini AI.
"""

import json
import logging

from app.services.gemini_service import gemini_service
from app.utils.prompts import REPORT_PROMPT
from app.utils.helpers import truncate_text, display_company_name
from app.models.competitor import CompetitorProfile
from app.models.signal import AnalysisResult
from app.models.report import (
    ReportResponse,
    Battlecard,
    IntelligenceReport,
    ExecutiveSummary,
    RecommendationResult,
)

logger = logging.getLogger("webpulse.agent.reporting")


class ReportingAgent:
    """
    Intelligence Report Writer.
    
    Synthesizes all upstream agent outputs into polished deliverables:
    battlecard, intelligence report, and executive summary.
    """

    def __init__(self):
        self.gemini = gemini_service

    def generate_report(
        self,
        company_name: str,
        profile: CompetitorProfile,
        analysis: AnalysisResult,
        recommendations: RecommendationResult,
    ) -> ReportResponse:
        """
        Generate the full report package.
        
        Args:
            company_name: Name of the company.
            profile: CompetitorProfile from Research Agent.
            analysis: AnalysisResult from Analysis Agent.
            recommendations: RecommendationResult from Recommendation Agent.
            
        Returns:
            ReportResponse with battlecard, intelligence report, and executive summary.
        """
        logger.info("📋 Reporting Agent starting for: %s", company_name)

        # Serialize inputs
        research_text = json.dumps(profile.model_dump(), indent=2, default=str)
        analysis_text = json.dumps(analysis.model_dump(), indent=2, default=str)
        recommendation_text = json.dumps(recommendations.model_dump(), indent=2, default=str)

        research_text = truncate_text(research_text, 3000)
        analysis_text = truncate_text(analysis_text, 4000)
        recommendation_text = truncate_text(recommendation_text, 3000)

        prompt = REPORT_PROMPT.format(
            company_name=display_company_name(company_name),
            research_data=research_text,
            analysis_data=analysis_text,
            recommendation_data=recommendation_text,
        )

        try:
            result = self.gemini.generate_json_response(prompt)
            logger.info("✅ Reporting Agent completed for: %s", company_name)
            return self._parse_report(company_name, result)

        except Exception as e:
            logger.error("❌ Reporting Agent failed for %s: %s", company_name, str(e))
            display_name = display_company_name(company_name)
            return ReportResponse(
                company=display_name,
                battlecard=Battlecard(company_name=display_name),
                intelligence_report=IntelligenceReport(
                    company_name=display_name,
                    executive_overview="Report generation encountered an error. Please retry.",
                ),
                executive_summary=ExecutiveSummary(
                    company_name=display_name,
                    one_liner="Report generation failed — please try again.",
                ),
            )

    def _parse_report(self, company_name: str, data: dict) -> ReportResponse:
        """Parse Gemini JSON into a ReportResponse."""
        display_name = display_company_name(company_name)

        # Parse battlecard
        bc_data = data.get("battlecard", {})
        battlecard = Battlecard(
            company_name=bc_data.get("company_name", display_name),
            elevator_pitch=bc_data.get("elevator_pitch", ""),
            strengths_vs_us=bc_data.get("strengths_vs_us", []),
            weaknesses_vs_us=bc_data.get("weaknesses_vs_us", []),
            win_themes=bc_data.get("win_themes", []),
            loss_reasons=bc_data.get("loss_reasons", []),
            objection_handling=bc_data.get("objection_handling", []),
            talking_points=bc_data.get("talking_points", []),
            pricing_intel=bc_data.get("pricing_intel"),
            target_personas=bc_data.get("target_personas", []),
        )

        # Parse intelligence report
        ir_data = data.get("intelligence_report", {})
        intelligence_report = IntelligenceReport(
            company_name=ir_data.get("company_name", display_name),
            report_title=ir_data.get("report_title", f"Intelligence Report: {display_name}"),
            executive_overview=ir_data.get("executive_overview", ""),
            market_landscape=ir_data.get("market_landscape", ""),
            competitive_positioning=ir_data.get("competitive_positioning", ""),
            product_analysis=ir_data.get("product_analysis", ""),
            go_to_market_strategy=ir_data.get("go_to_market_strategy", ""),
            financial_outlook=ir_data.get("financial_outlook", ""),
            strategic_implications=ir_data.get("strategic_implications", ""),
            key_takeaways=ir_data.get("key_takeaways", []),
        )

        # Parse executive summary
        es_data = data.get("executive_summary", {})
        executive_summary = ExecutiveSummary(
            company_name=es_data.get("company_name", display_name),
            one_liner=es_data.get("one_liner", ""),
            key_findings=es_data.get("key_findings", []),
            recommended_actions=es_data.get("recommended_actions", []),
            risk_summary=es_data.get("risk_summary", ""),
            opportunity_summary=es_data.get("opportunity_summary", ""),
            confidence_level=es_data.get("confidence_level", "medium"),
        )

        return ReportResponse(
            company=display_name,
            battlecard=battlecard,
            intelligence_report=intelligence_report,
            executive_summary=executive_summary,
        )


# ---------------------------------------------------------------------------
# Module-level singleton
# ---------------------------------------------------------------------------
reporting_agent = ReportingAgent()
