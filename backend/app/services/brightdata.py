"""
Bright Data Service — SERP API Integration
============================================
Handles search queries through Bright Data's SERP API to gather
competitive intelligence data from Google search results.
"""

import os
import json
import logging
from typing import Optional

import requests
from dotenv import load_dotenv

load_dotenv()
logger = logging.getLogger("webpulse.brightdata")

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
BRIGHTDATA_API_KEY = os.getenv("BRIGHTDATA_API_KEY", "")
BRIGHTDATA_ZONE = os.getenv("BRIGHTDATA_ZONE", "serp_api1")
BRIGHTDATA_ENDPOINT = "https://api.brightdata.com/request"


class BrightDataService:
    """
    Client for Bright Data's SERP API.
    
    Uses the REST API endpoint to perform Google searches and return
    structured results for competitive intelligence gathering.
    """

    def __init__(self):
        self.api_key = BRIGHTDATA_API_KEY
        self.zone = BRIGHTDATA_ZONE
        self.endpoint = BRIGHTDATA_ENDPOINT
        self.headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}",
        }

    def _make_request(self, search_url: str) -> Optional[dict]:
        """
        Send a SERP API request to Bright Data.
        
        Args:
            search_url: The full Google search URL to query.
            
        Returns:
            Parsed JSON response or None on failure.
        """
        payload = {
            "zone": self.zone,
            "url": search_url,
            "format": "raw",
        }

        try:
            logger.info("SERP API request: %s", search_url[:100])
            response = requests.post(
                self.endpoint,
                headers=self.headers,
                data=json.dumps(payload),
                timeout=30,
            )

            if response.status_code == 200:
                data = response.json()
                logger.info("SERP API success — got response data")
                return data
            else:
                logger.warning(
                    "SERP API returned %s: %s",
                    response.status_code,
                    response.text[:200],
                )
                return None

        except requests.exceptions.Timeout:
            logger.error("SERP API request timed out")
            return None
        except requests.exceptions.RequestException as e:
            logger.error("SERP API request failed: %s", str(e))
            return None
        except json.JSONDecodeError:
            logger.error("SERP API returned non-JSON response")
            # Return raw text wrapped in a dict for downstream processing
            return {"raw_html": response.text[:5000]} if response else None

    def search_company(self, company_name: str) -> dict:
        """
        Search for comprehensive company information.
        
        Runs a SERP query for the company's overview, products, and market position.
        
        Args:
            company_name: Name of the company to research.
            
        Returns:
            Dict with 'organic_results', 'snippets', etc.
        """
        query = f"{company_name} company overview products services pricing market position"
        search_url = f"https://www.google.com/search?q={requests.utils.quote(query)}&num=10"
        
        result = self._make_request(search_url)
        if result:
            return self._normalize_results(result, company_name, "company_overview")
        
        # Fallback: return minimal structure so the pipeline doesn't break
        return self._fallback_result(company_name, "company_overview")

    def search_news(self, company_name: str) -> dict:
        """
        Search for recent news, funding, and partnership activity.
        
        Args:
            company_name: Name of the company.
            
        Returns:
            Dict with news-focused search results.
        """
        query = f"{company_name} latest news funding partnerships acquisitions 2025 2026"
        search_url = f"https://www.google.com/search?q={requests.utils.quote(query)}&num=10&tbm=nws"
        
        result = self._make_request(search_url)
        if result:
            return self._normalize_results(result, company_name, "news")
        
        return self._fallback_result(company_name, "news")

    def search_competitors(self, company_name: str) -> dict:
        """
        Search for competitor landscape and comparisons.
        
        Args:
            company_name: Name of the company.
            
        Returns:
            Dict with competitor-focused search results.
        """
        query = f"{company_name} competitors alternatives comparison market share"
        search_url = f"https://www.google.com/search?q={requests.utils.quote(query)}&num=10"
        
        result = self._make_request(search_url)
        if result:
            return self._normalize_results(result, company_name, "competitors")
        
        return self._fallback_result(company_name, "competitors")

    def _normalize_results(self, raw: dict, company_name: str, search_type: str) -> dict:
        """
        Normalize SERP API response into a consistent format.
        
        Bright Data may return different structures depending on the query type.
        This method extracts organic results and snippets into a uniform shape.
        """
        snippets = []
        
        # Handle structured JSON format (organic results array)
        if isinstance(raw, dict):
            organic = raw.get("organic", raw.get("organic_results", []))
            if isinstance(organic, list):
                for item in organic[:10]:
                    title = item.get("title", "")
                    snippet = item.get("description", item.get("snippet", ""))
                    link = item.get("link", item.get("url", ""))
                    if title or snippet:
                        snippets.append(f"[{title}] {snippet} ({link})")

            # Also grab featured snippet / knowledge panel if present
            knowledge = raw.get("knowledge_graph", raw.get("knowledge_panel", {}))
            if isinstance(knowledge, dict) and knowledge:
                kg_desc = knowledge.get("description", "")
                if kg_desc:
                    snippets.insert(0, f"[Knowledge Panel] {kg_desc}")

            # Handle raw HTML fallback
            if not snippets and "raw_html" in raw:
                snippets.append(raw["raw_html"][:3000])

        # If raw is a list (some SERP formats return a list directly)
        elif isinstance(raw, list):
            for item in raw[:10]:
                if isinstance(item, dict):
                    title = item.get("title", "")
                    snippet = item.get("description", item.get("snippet", ""))
                    snippets.append(f"[{title}] {snippet}")
                elif isinstance(item, str):
                    snippets.append(item)

        return {
            "company": company_name,
            "search_type": search_type,
            "snippets": snippets if snippets else [f"Search results for {company_name} ({search_type})"],
            "result_count": len(snippets),
        }

    def _fallback_result(self, company_name: str, search_type: str) -> dict:
        """Return a minimal result structure when the API call fails."""
        logger.warning("Using fallback result for %s (%s)", company_name, search_type)
        return {
            "company": company_name,
            "search_type": search_type,
            "snippets": [
                f"Unable to fetch live SERP data for {company_name}. "
                "The AI agent will use its training knowledge instead."
            ],
            "result_count": 0,
            "fallback": True,
        }


# ---------------------------------------------------------------------------
# Module-level singleton
# ---------------------------------------------------------------------------
bright_data_service = BrightDataService()
