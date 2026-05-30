"""
Web Scraper Service
====================
Scrapes company websites to gather additional intelligence.
Uses requests with optional Bright Data proxy for anti-bot bypass.
Falls back gracefully if scraping is not possible.
"""

import os
import re
import logging
from typing import Optional

import requests
from bs4 import BeautifulSoup
from dotenv import load_dotenv

load_dotenv()
logger = logging.getLogger("webpulse.scraper")


class WebScraperService:
    """
    Scrapes target URLs and extracts clean text content.
    
    Designed to be used as a supplementary data source alongside
    the Bright Data SERP API. If a company website URL is found
    during search, this service can fetch and parse key pages.
    """

    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/131.0.0.0 Safari/537.36"
            ),
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "en-US,en;q=0.9",
        })
        self.timeout = 15  # seconds

    def scrape_url(self, url: str) -> Optional[str]:
        """
        Fetch a URL and return the cleaned text content.
        
        Args:
            url: The URL to scrape.
            
        Returns:
            Cleaned text content from the page, or None on failure.
        """
        try:
            logger.info("Scraping: %s", url[:100])
            response = self.session.get(url, timeout=self.timeout, allow_redirects=True)
            response.raise_for_status()

            html = response.text
            return self.extract_text_from_html(html)

        except requests.exceptions.Timeout:
            logger.warning("Scrape timeout for %s", url)
            return None
        except requests.exceptions.HTTPError as e:
            logger.warning("HTTP error scraping %s: %s", url, str(e))
            return None
        except requests.exceptions.RequestException as e:
            logger.warning("Scrape failed for %s: %s", url, str(e))
            return None

    def scrape_company_website(self, company_name: str, base_url: str) -> dict:
        """
        Attempt to scrape key pages from a company website.
        
        Tries to access the homepage, about page, and products page
        to gather supplementary intelligence data.
        
        Args:
            company_name: Name of the company (for logging).
            base_url: Root URL of the company website.
            
        Returns:
            Dict with scraped text keyed by page type.
        """
        # Normalize the base URL
        if not base_url.startswith("http"):
            base_url = f"https://{base_url}"
        base_url = base_url.rstrip("/")

        # Pages to try scraping
        pages_to_try = {
            "homepage": base_url,
            "about": [
                f"{base_url}/about",
                f"{base_url}/about-us",
                f"{base_url}/company",
            ],
            "products": [
                f"{base_url}/products",
                f"{base_url}/product",
                f"{base_url}/solutions",
                f"{base_url}/features",
            ],
            "pricing": [
                f"{base_url}/pricing",
                f"{base_url}/plans",
            ],
        }

        results = {}

        # Scrape homepage
        homepage_text = self.scrape_url(pages_to_try["homepage"])
        if homepage_text:
            results["homepage"] = self._truncate(homepage_text, 3000)

        # Try about pages
        for url in pages_to_try["about"]:
            text = self.scrape_url(url)
            if text and len(text) > 100:
                results["about"] = self._truncate(text, 3000)
                break

        # Try product pages
        for url in pages_to_try["products"]:
            text = self.scrape_url(url)
            if text and len(text) > 100:
                results["products"] = self._truncate(text, 3000)
                break

        # Try pricing pages
        for url in pages_to_try["pricing"]:
            text = self.scrape_url(url)
            if text and len(text) > 100:
                results["pricing"] = self._truncate(text, 2000)
                break

        logger.info(
            "Scraped %d pages for %s: %s",
            len(results),
            company_name,
            list(results.keys()),
        )
        return results

    @staticmethod
    def extract_text_from_html(html: str) -> str:
        """
        Extract readable text from HTML, removing scripts, styles, and nav elements.
        
        Args:
            html: Raw HTML string.
            
        Returns:
            Cleaned text content.
        """
        soup = BeautifulSoup(html, "html.parser")

        # Remove non-content elements
        for element in soup.find_all([
            "script", "style", "nav", "footer", "header",
            "iframe", "noscript", "svg", "form",
        ]):
            element.decompose()

        # Get text and clean up whitespace
        text = soup.get_text(separator="\n", strip=True)

        # Remove excessive blank lines
        text = re.sub(r"\n{3,}", "\n\n", text)

        # Remove very short lines (likely nav items, buttons)
        lines = text.split("\n")
        meaningful_lines = [
            line.strip() for line in lines
            if len(line.strip()) > 15  # skip very short fragments
        ]

        return "\n".join(meaningful_lines)

    @staticmethod
    def _truncate(text: str, max_length: int) -> str:
        """Truncate text to max_length, breaking at a word boundary."""
        if len(text) <= max_length:
            return text
        truncated = text[:max_length]
        last_space = truncated.rfind(" ")
        if last_space > max_length * 0.8:
            truncated = truncated[:last_space]
        return truncated + "..."


# ---------------------------------------------------------------------------
# Module-level singleton
# ---------------------------------------------------------------------------
scraper_service = WebScraperService()
