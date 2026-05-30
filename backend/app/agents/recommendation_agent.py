"""
Recommendation Agent
=====================
Generates strategic, sales, and GTM recommendations based on
competitive analysis results using Gemini AI.
"""

import json
import logging

from app.services.gemini_service import gemini_service
from app.utils.prompts import RECOMMENDATION_PROMPT
from app.utils.helpers import truncate_text, display_company_name
from app.models.competitor import CompetitorProfile
from app.models.signal import AnalysisResult
from app.models.report import RecommendationResult, StrategicRecommendation

logger = logging.getLogger("webpulse.agent.recommendation")


class RecommendationAgent:
    """
    GTM Strategy Consultant.
    
    Takes a CompetitorProfile and AnalysisResult, then generates
    strategic, sales, and go-to-market recommendations.
    """

    def __init__(self):
        self.gemini = gemini_service

    def recommend(
        self,
        company_name: str,
        profile: CompetitorProfile,
        analysis: AnalysisResult,
    ) -> RecommendationResult:
        """
        Generate strategic recommendations.
        
        Args:
            company_name: Name of the company.
            profile: CompetitorProfile from Research Agent.
            analysis: AnalysisResult from Analysis Agent.
            
        Returns:
            RecommendationResult with strategic, sales, and GTM recommendations.
        """
        logger.info("💡 Recommendation Agent starting for: %s", company_name)

        # Serialize inputs for the prompt
        research_text = json.dumps(profile.model_dump(), indent=2, default=str)
        analysis_text = json.dumps(analysis.model_dump(), indent=2, default=str)
        
        research_text = truncate_text(research_text, 4000)
        analysis_text = truncate_text(analysis_text, 5000)

        prompt = RECOMMENDATION_PROMPT.format(
            company_name=display_company_name(company_name),
            research_data=research_text,
            analysis_data=analysis_text,
        )

        try:
            result = self.gemini.generate_json_response(prompt)
            logger.info("✅ Recommendation Agent completed for: %s", company_name)
            return self._parse_recommendations(company_name, result)

        except Exception as e:
            logger.error("❌ Recommendation Agent failed for %s: %s", company_name, str(e))
            return RecommendationResult(
                company=display_company_name(company_name),
                executive_summary="Recommendation generation encountered an error. Please retry.",
            )

    def _parse_recommendations(self, company_name: str, data: dict) -> RecommendationResult:
        """Parse Gemini JSON into a RecommendationResult."""
        
        def parse_recs(recs_data: list) -> list[StrategicRecommendation]:
            """Parse a list of recommendation dicts into StrategicRecommendation objects."""
            recommendations = []
            for rec in recs_data:
                try:
                    recommendations.append(StrategicRecommendation(
                        category=rec.get("category", "strategic"),
                        title=rec.get("title", "Untitled"),
                        description=rec.get("description", ""),
                        priority=rec.get("priority", "medium"),
                        timeline=rec.get("timeline"),
                        expected_impact=rec.get("expected_impact"),
                    ))
                except Exception as e:
                    logger.warning("Failed to parse recommendation: %s", str(e))
                    continue
            return recommendations

        return RecommendationResult(
            company=display_company_name(company_name),
            strategic_recommendations=parse_recs(data.get("strategic_recommendations", [])),
            sales_recommendations=parse_recs(data.get("sales_recommendations", [])),
            gtm_actions=parse_recs(data.get("gtm_actions", [])),
            executive_summary=data.get("executive_summary", ""),
        )


# ---------------------------------------------------------------------------
# Module-level singleton
# ---------------------------------------------------------------------------
recommendation_agent = RecommendationAgent()
