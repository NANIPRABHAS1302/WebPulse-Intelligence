"""
Reports Route — POST /report
==============================
Orchestrates the report generation pipeline:
All Upstream Data → Reporting Agent → Battlecard + Report + Executive Summary
"""

import logging
from fastapi import APIRouter, HTTPException

from app.models.competitor import CompanySearchRequest, CompetitorProfile
from app.models.signal import AnalysisResult
from app.models.report import RecommendationResult, ReportResponse
from app.agents.reporting_agent import reporting_agent
from app.utils.helpers import sanitize_company_name

logger = logging.getLogger("webpulse.route.reports")
router = APIRouter()


@router.post("/report", response_model=ReportResponse, summary="Generate reports")
async def generate_report(request: CompanySearchRequest):
    """
    Generate a complete report package for a competitor.
    
    Pipeline:
    1. Retrieve cached research, analysis, and recommendation data
    2. Run Reporting Agent → battlecard + intelligence report + executive summary
    3. Cache and return the full report
    
    Requires that /search and /analyze have been called first for this company.
    
    Args:
        request: CompanySearchRequest with company name.
        
    Returns:
        ReportResponse with battlecard, intelligence report, and executive summary.
    """
    company = request.company.strip()
    cache_key = sanitize_company_name(company)
    logger.info("📋 Report request for: %s", company)

    try:
        from app.main import cache

        # Step 1: Retrieve all cached upstream data
        research_data = cache["research"].get(cache_key)
        analysis_data = cache["analysis"].get(cache_key)
        recommendation_data = cache["recommendations"].get(cache_key)

        if not research_data:
            raise HTTPException(
                status_code=404,
                detail=f"No research data found for '{company}'. "
                       f"Please run POST /search first.",
            )

        if not analysis_data:
            raise HTTPException(
                status_code=404,
                detail=f"No analysis data found for '{company}'. "
                       f"Please run POST /analyze first.",
            )

        # Reconstruct model objects from cached dicts
        profile = CompetitorProfile(**research_data)
        analysis = AnalysisResult(**analysis_data)
        
        # Recommendations are optional — use defaults if missing
        if recommendation_data:
            recommendations = RecommendationResult(**recommendation_data)
        else:
            recommendations = RecommendationResult(company=company)

        # Step 2: Run Reporting Agent
        logger.info("Running Reporting Agent...")
        report = reporting_agent.generate_report(
            company_name=company,
            profile=profile,
            analysis=analysis,
            recommendations=recommendations,
        )

        # Cache the report
        cache["reports"][cache_key] = report.model_dump()

        logger.info("✅ Report generated for: %s", company)
        return report

    except HTTPException:
        raise
    except Exception as e:
        logger.exception("Report generation failed for: %s", company)
        raise HTTPException(
            status_code=500,
            detail=f"Report generation failed: {str(e)}",
        )


@router.get("/reports/history", summary="Get analysis history")
async def get_history():
    """
    Return the list of recently analyzed companies.
    
    Returns:
        List of company entries with name, industry, and timestamp.
    """
    from app.main import cache
    return {
        "history": cache.get("history", []),
        "total": len(cache.get("history", [])),
    }


@router.get("/reports/{company_name}", summary="Get cached report")
async def get_cached_report(company_name: str):
    """
    Retrieve a previously generated report from the cache.
    
    Args:
        company_name: Name of the company.
        
    Returns:
        Cached report data or 404.
    """
    from app.main import cache
    cache_key = sanitize_company_name(company_name)

    report = cache["reports"].get(cache_key)
    research = cache["research"].get(cache_key)
    analysis = cache["analysis"].get(cache_key)
    recommendations = cache["recommendations"].get(cache_key)

    if not research:
        raise HTTPException(
            status_code=404,
            detail=f"No data found for '{company_name}'.",
        )

    return {
        "company": company_name,
        "research": research,
        "analysis": analysis,
        "recommendations": recommendations,
        "report": report,
        "status": "success",
    }
