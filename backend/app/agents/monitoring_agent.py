"""
Monitoring Agent
=================
Continuously monitors tracked companies for changes by periodically
re-searching and comparing new data against stored baselines.
Generates alerts when significant competitive signals are detected.
"""

import json
import logging
from typing import Optional

from app.services.gemini_service import gemini_service
from app.services.brightdata import bright_data_service
from app.utils.helpers import (
    format_search_results,
    truncate_text,
    display_company_name,
    sanitize_company_name,
)

logger = logging.getLogger("webpulse.agent.monitoring")

# ---------------------------------------------------------------------------
# Change Detection Prompt
# ---------------------------------------------------------------------------
MONITORING_PROMPT = """You are a Competitive Intelligence Monitoring Agent for WebPulse Intelligence.

Your task is to compare the PREVIOUS intelligence profile of "{company_name}" with the LATEST search data
to detect any significant changes, new developments, or competitive signals.

=== PREVIOUS PROFILE ===
{previous_profile}

=== LATEST SEARCH DATA ===
{latest_data}

=== INSTRUCTIONS ===
Analyze the differences and generate a JSON object with detected changes:

{{
    "changes_detected": true|false,
    "change_summary": "1-2 sentence summary of what changed (or 'No significant changes detected')",
    "alerts": [
        {{
            "alert_type": "pricing_change|product_launch|hiring_surge|partnership|funding|expansion|leadership_change|market_shift|regulatory|other",
            "title": "Short headline for the alert",
            "description": "Detailed description of what changed and why it matters",
            "severity": "low|medium|high|critical",
            "recommended_action": "What should be done in response",
            "evidence": "Specific data points supporting this alert"
        }}
    ],
    "updated_fields": {{
        "overview": "Updated overview if changed, or null if unchanged",
        "market_position": "Updated market position if changed, or null if unchanged",
        "recent_activities": ["New activity 1", "New activity 2"] ,
        "employee_count": "Updated count if changed, or null",
        "funding_stage": "Updated funding stage if changed, or null",
        "revenue_estimate": "Updated estimate if changed, or null"
    }},
    "confidence": "low|medium|high — how confident are you that real changes have occurred"
}}

IMPORTANT:
- Only flag GENUINE changes — not just rephrased versions of the same information
- Severity guide:
    - critical: Major acquisition, funding round, or leadership change
    - high: New product launch, pricing change, market expansion
    - medium: Hiring activity, minor partnerships, content updates
    - low: Minor updates, blog posts, routine activities
- Set changes_detected to false if nothing meaningful has changed
- Return at least 1 alert if changes_detected is true
"""


class MonitoringAgent:
    """
    Competitive Intelligence Monitoring Agent.

    Periodically checks tracked companies for changes by:
    1. Re-running SERP searches via Bright Data
    2. Comparing new data against stored baselines
    3. Using Gemini to detect meaningful changes
    4. Generating alerts for significant developments
    """

    def __init__(self):
        self.gemini = gemini_service
        self.bright_data = bright_data_service

    def check_for_changes(
        self,
        company_name: str,
        previous_profile: dict,
    ) -> dict:
        """
        Check a company for changes against its stored profile.

        Args:
            company_name: Name of the company to monitor.
            previous_profile: The last known CompetitorProfile dict.

        Returns:
            Dict with change detection results including any alerts.
        """
        logger.info("🔍 Monitoring Agent checking: %s", company_name)

        try:
            # Step 1: Fetch latest data from Bright Data
            logger.info("Fetching latest SERP data for: %s", company_name)
            latest_company = self.bright_data.search_company(company_name)
            latest_news = self.bright_data.search_news(company_name)

            # Step 2: Format the data
            latest_text = format_search_results(latest_company)
            if latest_news:
                latest_text += "\n\n" + format_search_results(latest_news)

            latest_text = truncate_text(latest_text, 5000)
            previous_text = truncate_text(
                json.dumps(previous_profile, indent=2, default=str),
                4000,
            )

            # Step 3: Ask Gemini to detect changes
            prompt = MONITORING_PROMPT.format(
                company_name=display_company_name(company_name),
                previous_profile=previous_text,
                latest_data=latest_text,
            )

            result = self.gemini.generate_json_response(prompt)
            logger.info(
                "✅ Monitoring check complete for %s — changes: %s",
                company_name,
                result.get("changes_detected", False),
            )

            return self._parse_monitoring_result(company_name, result)

        except Exception as e:
            logger.error("❌ Monitoring check failed for %s: %s", company_name, str(e))
            return {
                "company": display_company_name(company_name),
                "company_key": sanitize_company_name(company_name),
                "changes_detected": False,
                "change_summary": f"Monitoring check failed: {str(e)}",
                "alerts": [],
                "updated_fields": {},
                "confidence": "low",
                "error": str(e),
            }

    def _parse_monitoring_result(self, company_name: str, data: dict) -> dict:
        """Parse the Gemini response into a structured monitoring result."""
        display_name = display_company_name(company_name)
        company_key = sanitize_company_name(company_name)

        alerts = []
        for alert_data in data.get("alerts", []):
            try:
                alerts.append({
                    "alert_type": alert_data.get("alert_type", "other"),
                    "title": alert_data.get("title", "Untitled Alert"),
                    "description": alert_data.get("description", ""),
                    "severity": alert_data.get("severity", "medium"),
                    "recommended_action": alert_data.get("recommended_action", ""),
                    "evidence": alert_data.get("evidence", ""),
                    "company_key": company_key,
                    "company_name": display_name,
                })
            except Exception as e:
                logger.warning("Failed to parse alert: %s", str(e))
                continue

        updated_fields = data.get("updated_fields", {})
        # Remove null values from updated fields
        updated_fields = {
            k: v for k, v in updated_fields.items()
            if v is not None
        }

        return {
            "company": display_name,
            "company_key": company_key,
            "changes_detected": data.get("changes_detected", False),
            "change_summary": data.get("change_summary", "No changes detected"),
            "alerts": alerts,
            "updated_fields": updated_fields,
            "confidence": data.get("confidence", "medium"),
        }

    def batch_check(
        self,
        companies: list[dict],
    ) -> list[dict]:
        """
        Check multiple companies for changes in a batch.

        Args:
            companies: List of dicts with 'company_name' and 'profile_data' keys.

        Returns:
            List of monitoring results, one per company.
        """
        logger.info("🔍 Batch monitoring check for %d companies", len(companies))

        results = []
        for company_info in companies:
            company_name = company_info.get("company_name", "")
            profile_data = company_info.get("profile_data", {})

            if not company_name:
                continue

            result = self.check_for_changes(company_name, profile_data)
            results.append(result)

        # Summary
        total_alerts = sum(len(r.get("alerts", [])) for r in results)
        companies_with_changes = sum(
            1 for r in results if r.get("changes_detected", False)
        )
        logger.info(
            "✅ Batch check complete — %d/%d companies changed, %d total alerts",
            companies_with_changes,
            len(results),
            total_alerts,
        )

        return results


# ---------------------------------------------------------------------------
# Module-level singleton
# ---------------------------------------------------------------------------
monitoring_agent = MonitoringAgent()
