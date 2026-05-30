"""
Test Suite for WebPulse Intelligence Backend
===============================================
Tests the Gemini service, agents, and full pipeline to verify
end-to-end functionality before deployment.

Run with: python -m pytest test_gemini.py -v
Or directly: python test_gemini.py
"""

import os
import sys
import json
import time
import logging
from datetime import datetime, timezone

# Add the backend directory to the path so we can import app modules
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
)
logger = logging.getLogger("webpulse.test")


# ═══════════════════════════════════════════════════════════════════════════
# Test Helpers
# ═══════════════════════════════════════════════════════════════════════════
def print_header(title: str):
    """Print a formatted test section header."""
    print(f"\n{'═' * 70}")
    print(f"  {title}")
    print(f"{'═' * 70}\n")


def print_result(label: str, value, indent: int = 0):
    """Print a formatted test result line."""
    prefix = "  " * indent
    if isinstance(value, (dict, list)):
        print(f"{prefix}📎 {label}:")
        print(f"{prefix}   {json.dumps(value, indent=2, default=str)[:500]}")
    else:
        print(f"{prefix}✅ {label}: {str(value)[:200]}")


def print_error(label: str, error: str):
    """Print a formatted error line."""
    print(f"  ❌ {label}: {error}")


# ═══════════════════════════════════════════════════════════════════════════
# Test 1: Environment & Configuration
# ═══════════════════════════════════════════════════════════════════════════
def test_environment():
    """Verify all required environment variables are set."""
    print_header("Test 1: Environment & Configuration")

    required_vars = {
        "GEMINI_API_KEY": os.getenv("GEMINI_API_KEY", ""),
        "BRIGHTDATA_API_KEY": os.getenv("BRIGHTDATA_API_KEY", ""),
        "BRIGHTDATA_ZONE": os.getenv("BRIGHTDATA_ZONE", ""),
    }

    all_set = True
    for var, value in required_vars.items():
        if value:
            masked = value[:8] + "..." + value[-4:] if len(value) > 12 else "***"
            print_result(var, f"configured ({masked})")
        else:
            print_error(var, "NOT SET")
            all_set = False

    return all_set


# ═══════════════════════════════════════════════════════════════════════════
# Test 2: Gemini Service — Text Generation
# ═══════════════════════════════════════════════════════════════════════════
def test_gemini_text():
    """Test basic text generation with Gemini."""
    print_header("Test 2: Gemini Service — Text Generation")

    try:
        from app.services.gemini_service import gemini_service

        prompt = "In one sentence, what is competitive intelligence?"
        start = time.time()
        response = gemini_service.generate_response(prompt)
        elapsed = time.time() - start

        print_result("Response", response[:200])
        print_result("Time", f"{elapsed:.2f}s")
        print_result("Length", f"{len(response)} chars")
        return True
    except Exception as e:
        print_error("Gemini text generation", str(e))
        return False


# ═══════════════════════════════════════════════════════════════════════════
# Test 3: Gemini Service — JSON Generation
# ═══════════════════════════════════════════════════════════════════════════
def test_gemini_json():
    """Test structured JSON generation with Gemini."""
    print_header("Test 3: Gemini Service — JSON Generation")

    try:
        from app.services.gemini_service import gemini_service

        prompt = """Generate a brief competitive profile for "Stripe" with this structure:
        {
            "company_name": "...",
            "industry": "...",
            "main_products": ["...", "..."],
            "market_position": "..."
        }"""

        start = time.time()
        result = gemini_service.generate_json_response(prompt)
        elapsed = time.time() - start

        print_result("Parsed JSON", result)
        print_result("Time", f"{elapsed:.2f}s")
        print_result("Has company_name", "company_name" in result)
        return isinstance(result, dict) and len(result) > 0
    except Exception as e:
        print_error("Gemini JSON generation", str(e))
        return False


# ═══════════════════════════════════════════════════════════════════════════
# Test 4: Bright Data SERP Service
# ═══════════════════════════════════════════════════════════════════════════
def test_brightdata():
    """Test the Bright Data SERP API service."""
    print_header("Test 4: Bright Data SERP API")

    try:
        from app.services.brightdata import bright_data_service

        start = time.time()
        result = bright_data_service.search_company("OpenAI")
        elapsed = time.time() - start

        print_result("Company search", {
            "snippets_count": len(result.get("snippets", [])),
            "search_type": result.get("search_type"),
            "fallback": result.get("fallback", False),
        })
        print_result("First snippet", result.get("snippets", [""])[0][:150])
        print_result("Time", f"{elapsed:.2f}s")

        return len(result.get("snippets", [])) > 0
    except Exception as e:
        print_error("Bright Data SERP", str(e))
        return False


# ═══════════════════════════════════════════════════════════════════════════
# Test 5: Research Agent
# ═══════════════════════════════════════════════════════════════════════════
def test_research_agent():
    """Test the Research Agent with mock data."""
    print_header("Test 5: Research Agent")

    try:
        from app.agents.research_agent import research_agent

        # Use minimal mock search data to test the agent logic
        mock_search_data = {
            "company": "TestCorp",
            "search_type": "company_overview",
            "snippets": [
                "[TestCorp] A fictional AI startup founded in 2023 in San Francisco. "
                "They build enterprise AI tools for sales teams. (https://testcorp.ai)",
                "[TechCrunch] TestCorp raises $50M Series B to expand AI-powered "
                "sales intelligence platform.",
            ],
            "result_count": 2,
        }

        start = time.time()
        profile = research_agent.research(
            company_name="TestCorp",
            search_data=mock_search_data,
        )
        elapsed = time.time() - start

        print_result("Profile", {
            "company_name": profile.company_name,
            "industry": profile.industry,
            "overview_length": len(profile.overview),
            "products_count": len(profile.main_products),
        })
        print_result("Time", f"{elapsed:.2f}s")

        return len(profile.company_name) > 0
    except Exception as e:
        print_error("Research Agent", str(e))
        return False


# ═══════════════════════════════════════════════════════════════════════════
# Test 6: Analysis Agent
# ═══════════════════════════════════════════════════════════════════════════
def test_analysis_agent():
    """Test the Analysis Agent with a mock profile."""
    print_header("Test 6: Analysis Agent")

    try:
        from app.agents.analysis_agent import analysis_agent
        from app.models.competitor import CompetitorProfile

        mock_profile = CompetitorProfile(
            company_name="TestCorp",
            overview="TestCorp is an AI startup building sales intelligence tools.",
            industry="Artificial Intelligence",
            founded="2023",
            headquarters="San Francisco, CA",
            main_products=["AI Sales Assistant", "Lead Scoring Engine"],
            target_customers=["Enterprise sales teams", "SaaS companies"],
            market_position="Emerging challenger in the AI sales tech space.",
        )

        start = time.time()
        analysis = analysis_agent.analyze("TestCorp", mock_profile)
        elapsed = time.time() - start

        print_result("Analysis", {
            "strengths": len(analysis.swot.strengths),
            "weaknesses": len(analysis.swot.weaknesses),
            "opportunities": len(analysis.swot.opportunities),
            "threats": len(analysis.swot.threats),
            "signals": len(analysis.competitive_signals),
            "risk_level": analysis.risk_assessment.risk_level,
        })
        print_result("Time", f"{elapsed:.2f}s")

        return len(analysis.swot.strengths) > 0
    except Exception as e:
        print_error("Analysis Agent", str(e))
        return False


# ═══════════════════════════════════════════════════════════════════════════
# Test 7: Database Manager
# ═══════════════════════════════════════════════════════════════════════════
def test_database():
    """Test the SQLite database manager."""
    print_header("Test 7: Database Manager")

    try:
        from app.database.postgres import DatabaseManager

        # Use a temporary test database
        test_db = DatabaseManager(db_path="test_webpulse.db")
        test_db.initialize()

        # Test company upsert
        company_id = test_db.upsert_company(
            company_key="testcorp",
            company_name="TestCorp",
            industry="AI",
            profile_data={"overview": "Test company"},
        )
        print_result("Company upsert", f"ID: {company_id}")

        # Test company retrieval
        company = test_db.get_company("testcorp")
        print_result("Company get", company is not None)

        # Test alert creation
        alert_id = test_db.create_alert(
            company_key="testcorp",
            alert_type="product_launch",
            title="New Product Launched",
            description="TestCorp launched a new AI tool",
            severity="high",
        )
        print_result("Alert created", f"ID: {alert_id}")

        # Test alert retrieval
        alerts = test_db.get_alerts(company_key="testcorp")
        print_result("Alerts found", len(alerts))

        # Test unread count
        unread = test_db.get_unread_alert_count()
        print_result("Unread alerts", unread)

        # Test monitoring config
        config_id = test_db.upsert_monitoring_config(
            company_key="testcorp",
            check_interval_hours=12,
        )
        print_result("Monitoring config", f"ID: {config_id}")

        # Test stats
        stats = test_db.get_stats()
        print_result("DB stats", stats)

        # Cleanup
        import os
        os.remove("test_webpulse.db")
        print_result("Cleanup", "test_webpulse.db removed")

        return True
    except Exception as e:
        print_error("Database", str(e))
        # Cleanup on failure too
        try:
            import os
            os.remove("test_webpulse.db")
        except FileNotFoundError:
            pass
        return False


# ═══════════════════════════════════════════════════════════════════════════
# Test 8: Helpers & Utilities
# ═══════════════════════════════════════════════════════════════════════════
def test_helpers():
    """Test utility functions."""
    print_header("Test 8: Helpers & Utilities")

    try:
        from app.utils.helpers import (
            sanitize_company_name,
            display_company_name,
            truncate_text,
            format_search_results,
            parse_json_from_text,
            create_timestamp,
        )

        # Test sanitize
        assert sanitize_company_name("  OpenAI  ") == "openai"
        print_result("sanitize_company_name", "✓ 'OpenAI' → 'openai'")

        # Test display name
        assert display_company_name("openai") == "Openai"
        print_result("display_company_name", "✓ 'openai' → 'Openai'")

        # Test truncation
        long_text = "a" * 100
        truncated = truncate_text(long_text, 50)
        assert len(truncated) <= 54  # 50 + "..."
        print_result("truncate_text", f"✓ 100 chars → {len(truncated)} chars")

        # Test JSON extraction
        test_cases = [
            ('{"key": "value"}', True),
            ('```json\n{"key": "value"}\n```', True),
            ('Some text {"key": "value"} more text', True),
        ]
        for text, should_pass in test_cases:
            result = parse_json_from_text(text)
            assert (len(result) > 0) == should_pass
        print_result("parse_json_from_text", "✓ All 3 strategies work")

        # Test format_search_results
        mock_results = {
            "search_type": "company_overview",
            "snippets": ["Snippet 1", "Snippet 2"],
        }
        formatted = format_search_results(mock_results)
        assert "COMPANY_OVERVIEW" in formatted
        print_result("format_search_results", "✓ Formatted correctly")

        # Test timestamp
        ts = create_timestamp()
        assert "T" in ts
        print_result("create_timestamp", f"✓ {ts}")

        return True
    except AssertionError as e:
        print_error("Assertion failed", str(e))
        return False
    except Exception as e:
        print_error("Helpers", str(e))
        return False


# ═══════════════════════════════════════════════════════════════════════════
# Test 9: FastAPI App Startup
# ═══════════════════════════════════════════════════════════════════════════
def test_app_import():
    """Test that the FastAPI app imports without errors."""
    print_header("Test 9: FastAPI App Import")

    try:
        from app.main import app
        print_result("App title", app.title)
        print_result("App version", app.version)
        print_result("Routes count", len(app.routes))

        # List all registered routes
        route_paths = []
        for route in app.routes:
            path = getattr(route, "path", None)
            methods = getattr(route, "methods", None)
            if path and methods:
                route_paths.append(f"{', '.join(methods)} {path}")

        print_result("Registered endpoints", route_paths)
        return True
    except Exception as e:
        print_error("App import", str(e))
        return False


# ═══════════════════════════════════════════════════════════════════════════
# Main Runner
# ═══════════════════════════════════════════════════════════════════════════
def main():
    """Run all tests and report results."""
    print("\n" + "🧪" * 35)
    print("  WebPulse Intelligence — Backend Test Suite")
    print("🧪" * 35)

    tests = [
        ("Environment Check", test_environment),
        ("Helpers & Utilities", test_helpers),
        ("Database Manager", test_database),
        ("FastAPI App Import", test_app_import),
        ("Gemini Text Generation", test_gemini_text),
        ("Gemini JSON Generation", test_gemini_json),
        ("Bright Data SERP API", test_brightdata),
        ("Research Agent", test_research_agent),
        ("Analysis Agent", test_analysis_agent),
    ]

    results = {}
    for name, test_fn in tests:
        try:
            results[name] = test_fn()
        except Exception as e:
            print_error(name, str(e))
            results[name] = False

    # Summary
    print_header("📊 Test Results Summary")
    passed = sum(1 for v in results.values() if v)
    total = len(results)

    for name, result in results.items():
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"  {status}  {name}")

    print(f"\n  {'─' * 40}")
    print(f"  Total: {passed}/{total} passed")

    if passed == total:
        print("\n  🎉 All tests passed!")
    elif passed >= total - 2:
        print("\n  ⚠️  Most tests passed. API-dependent tests may fail without valid keys.")
    else:
        print("\n  ❌ Several tests failed. Check configuration and dependencies.")

    return passed == total


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)