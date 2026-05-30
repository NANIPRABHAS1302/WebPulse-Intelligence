"""
Research Agent
===============
Gathers and synthesizes company intelligence from search and scraped data
using Gemini AI to produce a structured CompetitorProfile.
"""

import json
import logging

from app.services.gemini_service import gemini_service
from app.utils.prompts import RESEARCH_PROMPT
from app.utils.helpers import (
    format_search_results,
    format_scraped_data,
    truncate_text,
    display_company_name,
)
from app.models.competitor import CompetitorProfile

logger = logging.getLogger("webpulse.agent.research")


class ResearchAgent:
    """
    Competitive Research Agent.
    
    Takes raw search results and scraped website data, constructs a
    detailed prompt, and uses Gemini to synthesize a comprehensive
    CompetitorProfile.
    """

    def __init__(self):
        self.gemini = gemini_service

    def research(
        self,
        company_name: str,
        search_data: dict,
        news_data: dict | None = None,
        competitor_data: dict | None = None,
        scraped_data: dict | None = None,
    ) -> CompetitorProfile:
        """
        Run the research pipeline to produce a CompetitorProfile.
        
        Args:
            company_name: Name of the company to research.
            search_data: Company overview search results from Bright Data.
            news_data: News search results (optional).
            competitor_data: Competitor comparison search results (optional).
            scraped_data: Scraped website content (optional).
            
        Returns:
            CompetitorProfile with all fields populated.
        """
        logger.info("🔬 Research Agent starting for: %s", company_name)

        # Format all data sources into prompt-ready text
        search_text = format_search_results(search_data)
        
        if news_data:
            search_text += "\n\n" + format_search_results(news_data)
        
        if competitor_data:
            search_text += "\n\n" + format_search_results(competitor_data)

        scraped_text = format_scraped_data(scraped_data) if scraped_data else "No website data scraped."

        # Truncate to keep within token limits
        search_text = truncate_text(search_text, 6000)
        scraped_text = truncate_text(scraped_text, 4000)

        # Build the prompt
        prompt = RESEARCH_PROMPT.format(
            company_name=display_company_name(company_name),
            search_data=search_text,
            scraped_data=scraped_text,
        )

        # Call Gemini for structured JSON response
        try:
            result = self.gemini.generate_json_response(prompt)
            logger.info("✅ Research Agent completed for: %s", company_name)
            
            # Build the CompetitorProfile from the JSON response
            return self._parse_profile(company_name, result)

        except Exception as e:
            logger.error("❌ Research Agent failed for %s: %s", company_name, str(e))
            # Return a minimal profile rather than crashing the pipeline
            return CompetitorProfile(
                company_name=display_company_name(company_name),
                overview=f"Research data collection for {company_name} encountered an error. "
                         f"Please try again later.",
            )

    def _parse_profile(self, company_name: str, data: dict) -> CompetitorProfile:
        """
        Parse the Gemini JSON response into a CompetitorProfile.
        
        Handles missing fields gracefully with defaults.
        """
        return CompetitorProfile(
            company_name=data.get("company_name", display_company_name(company_name)),
            overview=data.get("overview", ""),
            industry=data.get("industry", ""),
            founded=data.get("founded"),
            headquarters=data.get("headquarters"),
            employee_count=data.get("employee_count"),
            website=data.get("website"),
            main_products=data.get("main_products", []),
            target_customers=data.get("target_customers", []),
            market_position=data.get("market_position", ""),
            recent_activities=data.get("recent_activities", []),
            key_differentiators=data.get("key_differentiators", []),
            funding_stage=data.get("funding_stage"),
            revenue_estimate=data.get("revenue_estimate"),
        )


# ---------------------------------------------------------------------------
# Module-level singleton
# ---------------------------------------------------------------------------
research_agent = ResearchAgent()
