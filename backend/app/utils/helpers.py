"""
Helper Utilities
=================
Shared utility functions used across the WebPulse Intelligence backend.
"""

import re
import json
import logging
from datetime import datetime, timezone
from typing import Optional

logger = logging.getLogger("webpulse.helpers")


def sanitize_company_name(name: str) -> str:
    """
    Normalize a company name for consistent cache keying and display.
    
    - Strips whitespace
    - Collapses multiple spaces
    - Returns lowercased version for cache keys
    
    Args:
        name: Raw company name input.
        
    Returns:
        Cleaned company name (lowercased).
    """
    cleaned = name.strip()
    cleaned = re.sub(r"\s+", " ", cleaned)
    return cleaned.lower()


def display_company_name(name: str) -> str:
    """
    Format company name for display (title case, cleaned).
    
    Args:
        name: Raw company name input.
        
    Returns:
        Title-cased company name.
    """
    cleaned = name.strip()
    cleaned = re.sub(r"\s+", " ", cleaned)
    return cleaned.title()


def create_timestamp() -> str:
    """Return an ISO 8601 timestamp in UTC."""
    return datetime.now(timezone.utc).isoformat()


def truncate_text(text: str, max_length: int = 4000) -> str:
    """
    Truncate text to a maximum length, breaking at a word boundary.
    
    Used to keep prompts within token limits.
    
    Args:
        text: Text to truncate.
        max_length: Maximum character count.
        
    Returns:
        Truncated text with '...' suffix if shortened.
    """
    if len(text) <= max_length:
        return text
    
    truncated = text[:max_length]
    last_space = truncated.rfind(" ")
    if last_space > max_length * 0.8:
        truncated = truncated[:last_space]
    
    return truncated + "..."


def format_search_results(results: dict) -> str:
    """
    Format SERP search results into a readable string for prompts.
    
    Takes the normalized output from BrightDataService and condenses
    it into a prompt-friendly text block.
    
    Args:
        results: Dict from BrightDataService with 'snippets' list.
        
    Returns:
        Formatted text string.
    """
    snippets = results.get("snippets", [])
    search_type = results.get("search_type", "general")
    
    if not snippets:
        return f"No {search_type} data available."
    
    formatted_parts = [f"--- {search_type.upper()} RESULTS ---"]
    for i, snippet in enumerate(snippets, 1):
        formatted_parts.append(f"{i}. {snippet}")
    
    return "\n".join(formatted_parts)


def format_scraped_data(scraped: dict) -> str:
    """
    Format scraped website data into a readable string for prompts.
    
    Args:
        scraped: Dict from WebScraperService with page type keys.
        
    Returns:
        Formatted text string.
    """
    if not scraped:
        return "No website data was scraped."
    
    parts = ["--- SCRAPED WEBSITE DATA ---"]
    for page_type, content in scraped.items():
        parts.append(f"\n[{page_type.upper()}]\n{content}")
    
    return "\n".join(parts)


def parse_json_from_text(text: str) -> dict:
    """
    Extract JSON from text that may contain markdown formatting or extra text.
    
    Tries multiple extraction strategies:
    1. Direct JSON parse
    2. Extract from ```json blocks
    3. Find first { ... } or [ ... ] substring
    
    Args:
        text: Raw text potentially containing JSON.
        
    Returns:
        Parsed dict or empty dict on failure.
    """
    text = text.strip()
    
    # Strategy 1: Direct parse
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass
    
    # Strategy 2: Markdown code block
    pattern = r"```(?:json)?\s*\n?(.*?)\n?```"
    matches = re.findall(pattern, text, re.DOTALL)
    for match in matches:
        try:
            return json.loads(match.strip())
        except json.JSONDecodeError:
            continue
    
    # Strategy 3: Find JSON object
    brace_start = text.find("{")
    if brace_start != -1:
        depth = 0
        for i in range(brace_start, len(text)):
            if text[i] == "{":
                depth += 1
            elif text[i] == "}":
                depth -= 1
            if depth == 0:
                try:
                    return json.loads(text[brace_start:i + 1])
                except json.JSONDecodeError:
                    break
    
    logger.warning("Failed to extract JSON from text (length=%d)", len(text))
    return {}


def merge_search_data(*results: dict) -> str:
    """
    Merge multiple search result dicts into a single formatted string.
    
    Args:
        *results: Variable number of search result dicts.
        
    Returns:
        Combined formatted string for prompt injection.
    """
    parts = []
    for result in results:
        if result:
            parts.append(format_search_results(result))
    
    return "\n\n".join(parts) if parts else "No search data available."
