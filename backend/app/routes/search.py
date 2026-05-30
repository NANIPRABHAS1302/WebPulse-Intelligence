"""
Search Route — POST /search
=============================
Orchestrates the competitor search pipeline:
Bright Data SERP → Web Scraper → Research Agent → CompetitorSearchResponse
"""

import logging
from fastapi import APIRouter, HTTPException

from app.models.competitor import CompanySearchRequest, CompetitorSearchResponse
from app.services.brightdata import bright_data_service
from app.services.scraper import scraper_service
from app.agents.research_agent import research_agent
from app.utils.helpers import sanitize_company_name, create_timestamp

logger = logging.getLogger("webpulse.route.search")
router = APIRouter()


@router.post("/search", response_model=CompetitorSearchResponse, summary="Search & research a competitor")
async def search_competitor(request: CompanySearchRequest):
    """
    Search for a competitor and generate a comprehensive company profile.
    
    Pipeline:
    1. Search company info via Bright Data SERP API
    2. Search recent news via Bright Data SERP API
    3. Optionally scrape the company website
    4. Run Research Agent to synthesize all data into a CompetitorProfile
    5. Cache results for downstream use by /analyze and /report
    
    Args:
        request: CompanySearchRequest with company name.
        
    Returns:
        CompetitorSearchResponse with full profile and raw snippets.
    """
    company = request.company.strip()
    cache_key = sanitize_company_name(company)
    logger.info("🔍 Search request for: %s", company)

    try:
        # Step 1: Search company overview via Bright Data
        logger.info("Step 1/4: Searching company overview...")
        company_results = bright_data_service.search_company(company)

        # Step 2: Search recent news
        logger.info("Step 2/4: Searching recent news...")
        news_results = bright_data_service.search_news(company)

        # Step 3: Attempt to scrape company website (if URL found)
        logger.info("Step 3/4: Attempting website scrape...")
        scraped_data = {}
        website_url = _extract_website_url(company_results, company)
        if website_url:
            try:
                scraped_data = scraper_service.scrape_company_website(company, website_url)
            except Exception as e:
                logger.warning("Website scraping failed (non-critical): %s", str(e))

        # Step 4: Run Research Agent
        logger.info("Step 4/4: Running Research Agent...")
        profile = research_agent.research(
            company_name=company,
            search_data=company_results,
            news_data=news_results,
            scraped_data=scraped_data,
        )

        # Collect raw snippets for transparency
        raw_snippets = (
            company_results.get("snippets", [])[:5]
            + news_results.get("snippets", [])[:3]
        )

        # Cache the result for downstream endpoints
        from app.main import cache
        cache["research"][cache_key] = profile.model_dump()
        
        # Track in history
        cache["history"] = [
            entry for entry in cache["history"]
            if entry.get("company_key") != cache_key
        ]  # dedupe
        cache["history"].insert(0, {
            "company_key": cache_key,
            "company_name": profile.company_name,
            "industry": profile.industry,
            "timestamp": create_timestamp(),
        })
        # Keep only last 20
        cache["history"] = cache["history"][:20]

        logger.info("✅ Search completed for: %s", company)
        return CompetitorSearchResponse(
            company=profile.company_name,
            profile=profile,
            raw_search_snippets=raw_snippets,
            status="success",
        )

    except Exception as e:
        logger.exception("Search pipeline failed for: %s", company)
        raise HTTPException(
            status_code=500,
            detail=f"Search pipeline failed: {str(e)}",
        )


def _extract_website_url(search_results: dict, company_name: str) -> str | None:
    """
    Try to extract the company's official website URL from search results.
    
    Looks for common patterns in SERP snippets that indicate the official site.
    """
    snippets = search_results.get("snippets", [])
    company_lower = company_name.lower().replace(" ", "")
    
    for snippet in snippets:
        # Look for URLs in the snippet text
        if "(" in snippet and ")" in snippet:
            # Extract URL from format: [Title] Description (https://...)
            url_start = snippet.rfind("(")
            url_end = snippet.rfind(")")
            if url_start < url_end:
                url = snippet[url_start + 1:url_end]
                if url.startswith("http") and company_lower in url.lower().replace(".", "").replace("-", ""):
                    return url
    
    # Fallback: try common domain patterns
    common_tlds = [".com", ".io", ".ai", ".co", ".org"]
    for tld in common_tlds:
        guess = f"https://www.{company_lower}{tld}"
        return guess  # Just try the first guess
    
    return None
