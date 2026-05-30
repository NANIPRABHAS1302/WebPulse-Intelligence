"""
Analyze Route — POST /analyze
===============================
Orchestrates the competitive analysis pipeline:
Research Data → Analysis Agent → Recommendation Agent → Combined Result
"""

import json
import logging
from fastapi import APIRouter, HTTPException

from app.models.competitor import CompanySearchRequest, CompetitorProfile
from app.models.signal import AnalysisResult
from app.models.report import RecommendationResult
from app.agents.analysis_agent import analysis_agent
from app.agents.recommendation_agent import recommendation_agent
from app.utils.helpers import sanitize_company_name

logger = logging.getLogger("webpulse.route.analyze")
router = APIRouter()


@router.post("/analyze", summary="Analyze a competitor")
async def analyze_competitor(request: CompanySearchRequest):
    """
    Perform competitive analysis and generate recommendations.
    
    Pipeline:
    1. Retrieve cached research data (or return error if not searched yet)
    2. Run Analysis Agent → SWOT, signals, risk/opportunity
    3. Run Recommendation Agent → strategic, sales, GTM recommendations
    4. Cache results and return combined output
    
    Args:
        request: CompanySearchRequest with company name.
        
    Returns:
        Combined analysis and recommendation results.
    """
    company = request.company.strip()
    cache_key = sanitize_company_name(company)
    logger.info("📊 Analyze request for: %s", company)

    try:
        # Step 1: Get cached research data
        from app.main import cache
        research_data = cache["research"].get(cache_key)

        if not research_data:
            raise HTTPException(
                status_code=404,
                detail=f"No research data found for '{company}'. "
                       f"Please run POST /search first.",
            )

        profile = CompetitorProfile(**research_data)

        # Step 2: Run Analysis Agent
        logger.info("Step 1/2: Running Analysis Agent...")
        analysis_result = analysis_agent.analyze(company, profile)

        # Step 3: Run Recommendation Agent
        logger.info("Step 2/2: Running Recommendation Agent...")
        recommendation_result = recommendation_agent.recommend(
            company, profile, analysis_result
        )

        # Cache results
        cache["analysis"][cache_key] = analysis_result.model_dump()
        cache["recommendations"][cache_key] = recommendation_result.model_dump()

        logger.info("✅ Analysis completed for: %s", company)

        return {
            "company": profile.company_name,
            "analysis": analysis_result.model_dump(),
            "recommendations": recommendation_result.model_dump(),
            "status": "success",
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.exception("Analysis pipeline failed for: %s", company)
        raise HTTPException(
            status_code=500,
            detail=f"Analysis pipeline failed: {str(e)}",
        )
