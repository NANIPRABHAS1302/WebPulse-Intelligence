"""
Alerts Route — /alerts endpoints
===================================
Provides alert management for the monitoring subsystem:
  - GET /alerts — list alerts with filtering
  - POST /alerts/check — trigger a monitoring check for a company
  - POST /alerts/check-all — check all monitored companies
  - PUT /alerts/{id}/read — mark an alert as read
  - PUT /alerts/read-all — mark all alerts as read
  - GET /alerts/stats — alert statistics
  - POST /alerts/monitor — configure monitoring for a company
  - GET /alerts/monitors — list all monitoring configurations
"""

import logging
from typing import Optional
from fastapi import APIRouter, HTTPException, Query

from app.models.competitor import CompanySearchRequest
from app.agents.monitoring_agent import monitoring_agent
from app.database.postgres import db
from app.utils.helpers import sanitize_company_name, display_company_name

logger = logging.getLogger("webpulse.route.alerts")
router = APIRouter(prefix="/alerts", tags=["Alerts & Monitoring"])


# ---------------------------------------------------------------------------
# List Alerts
# ---------------------------------------------------------------------------
@router.get("", summary="List alerts")
async def list_alerts(
    company: Optional[str] = Query(None, description="Filter by company name"),
    unread_only: bool = Query(False, description="Only show unread alerts"),
    limit: int = Query(50, ge=1, le=200, description="Max results"),
):
    """
    Retrieve alerts from the database, optionally filtered by company
    and read status.

    Returns:
        List of alert objects with metadata.
    """
    company_key = sanitize_company_name(company) if company else None

    try:
        alerts = db.get_alerts(
            company_key=company_key,
            unread_only=unread_only,
            limit=limit,
        )

        return {
            "alerts": alerts,
            "total": len(alerts),
            "unread_count": db.get_unread_alert_count(company_key),
            "status": "success",
        }
    except Exception as e:
        logger.exception("Failed to fetch alerts")
        raise HTTPException(status_code=500, detail=f"Failed to fetch alerts: {str(e)}")


# ---------------------------------------------------------------------------
# Trigger Monitoring Check (single company)
# ---------------------------------------------------------------------------
@router.post("/check", summary="Check a company for changes")
async def check_company(request: CompanySearchRequest):
    """
    Trigger a monitoring check for a single company.

    Compares the latest search data against the stored profile to
    detect changes and generate alerts.

    Requires that the company has been searched at least once via POST /search.

    Args:
        request: CompanySearchRequest with company name.

    Returns:
        Monitoring result with detected changes and alerts.
    """
    company = request.company.strip()
    cache_key = sanitize_company_name(company)
    logger.info("🔔 Monitoring check requested for: %s", company)

    try:
        # Get the stored profile from the in-memory cache
        from app.main import cache
        profile_data = cache["research"].get(cache_key)

        if not profile_data:
            # Try the database
            company_record = db.get_company(cache_key)
            if company_record:
                profile_data = company_record.get("profile_data", {})

        if not profile_data:
            raise HTTPException(
                status_code=404,
                detail=f"No previous data found for '{company}'. "
                       f"Please run POST /search first before monitoring.",
            )

        # Run the monitoring check
        result = monitoring_agent.check_for_changes(company, profile_data)

        # Save any generated alerts to the database
        for alert in result.get("alerts", []):
            db.create_alert(
                company_key=cache_key,
                alert_type=alert.get("alert_type", "other"),
                title=alert.get("title", "Untitled"),
                description=alert.get("description", ""),
                severity=alert.get("severity", "medium"),
                metadata={
                    "recommended_action": alert.get("recommended_action", ""),
                    "evidence": alert.get("evidence", ""),
                },
            )

        # Update the last-checked timestamp
        db.update_last_checked(cache_key)

        logger.info(
            "✅ Monitoring check complete for %s — %d alerts generated",
            company, len(result.get("alerts", [])),
        )

        return result

    except HTTPException:
        raise
    except Exception as e:
        logger.exception("Monitoring check failed for: %s", company)
        raise HTTPException(
            status_code=500,
            detail=f"Monitoring check failed: {str(e)}",
        )


# ---------------------------------------------------------------------------
# Trigger Monitoring Check (all monitored companies)
# ---------------------------------------------------------------------------
@router.post("/check-all", summary="Check all monitored companies")
async def check_all_companies():
    """
    Trigger monitoring checks for all companies with active monitoring configs.

    Returns:
        Summary of all checks with alerts.
    """
    logger.info("🔔 Batch monitoring check requested")

    try:
        # Get all active monitors from the database
        monitors = db.get_active_monitors()

        if not monitors:
            # Fallback: use the in-memory cache
            from app.main import cache
            companies_to_check = []
            for key, profile in cache["research"].items():
                companies_to_check.append({
                    "company_name": profile.get("company_name", key),
                    "profile_data": profile,
                })
        else:
            companies_to_check = []
            for monitor in monitors:
                company_record = db.get_company(monitor["company_key"])
                if company_record:
                    companies_to_check.append({
                        "company_name": monitor.get("company_name", monitor["company_key"]),
                        "profile_data": company_record.get("profile_data", {}),
                    })

        if not companies_to_check:
            return {
                "message": "No companies to monitor. Search some companies first.",
                "results": [],
                "total_alerts": 0,
                "status": "no_data",
            }

        # Run batch check
        results = monitoring_agent.batch_check(companies_to_check)

        # Save alerts to database
        total_alerts = 0
        for result in results:
            for alert in result.get("alerts", []):
                db.create_alert(
                    company_key=result.get("company_key", ""),
                    alert_type=alert.get("alert_type", "other"),
                    title=alert.get("title", "Untitled"),
                    description=alert.get("description", ""),
                    severity=alert.get("severity", "medium"),
                    metadata={
                        "recommended_action": alert.get("recommended_action", ""),
                        "evidence": alert.get("evidence", ""),
                    },
                )
                total_alerts += 1

            # Update last-checked timestamp
            db.update_last_checked(result.get("company_key", ""))

        return {
            "results": results,
            "companies_checked": len(results),
            "companies_with_changes": sum(
                1 for r in results if r.get("changes_detected", False)
            ),
            "total_alerts": total_alerts,
            "status": "success",
        }

    except Exception as e:
        logger.exception("Batch monitoring check failed")
        raise HTTPException(
            status_code=500,
            detail=f"Batch monitoring check failed: {str(e)}",
        )


# ---------------------------------------------------------------------------
# Mark Alert as Read
# ---------------------------------------------------------------------------
@router.put("/{alert_id}/read", summary="Mark alert as read")
async def mark_alert_read(alert_id: int):
    """Mark a single alert as read."""
    try:
        success = db.mark_alert_read(alert_id)
        if not success:
            raise HTTPException(status_code=404, detail=f"Alert {alert_id} not found")

        return {"message": f"Alert {alert_id} marked as read", "status": "success"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to update alert: {str(e)}")


# ---------------------------------------------------------------------------
# Mark All Alerts as Read
# ---------------------------------------------------------------------------
@router.put("/read-all", summary="Mark all alerts as read")
async def mark_all_read(
    company: Optional[str] = Query(None, description="Optional company filter"),
):
    """Mark all alerts as read, optionally filtered by company."""
    try:
        company_key = sanitize_company_name(company) if company else None
        count = db.mark_all_alerts_read(company_key)
        return {
            "message": f"Marked {count} alerts as read",
            "updated_count": count,
            "status": "success",
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to update alerts: {str(e)}")


# ---------------------------------------------------------------------------
# Alert Statistics
# ---------------------------------------------------------------------------
@router.get("/stats", summary="Alert statistics")
async def alert_stats():
    """Get alert and monitoring statistics."""
    try:
        db_stats = db.get_stats()
        unread = db.get_unread_alert_count()

        return {
            "total_alerts": db_stats.get("alerts", 0),
            "unread_alerts": unread,
            "monitored_companies": db_stats.get("monitoring_configs", 0),
            "total_companies": db_stats.get("companies", 0),
            "total_analyses": db_stats.get("analyses", 0),
            "total_reports": db_stats.get("reports", 0),
            "status": "success",
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get stats: {str(e)}")


# ---------------------------------------------------------------------------
# Configure Monitoring
# ---------------------------------------------------------------------------
@router.post("/monitor", summary="Configure monitoring for a company")
async def configure_monitoring(
    request: CompanySearchRequest,
    check_interval_hours: int = Query(24, ge=1, le=168, description="Check interval in hours"),
    monitor_news: bool = Query(True, description="Monitor news"),
    monitor_pricing: bool = Query(True, description="Monitor pricing changes"),
    monitor_products: bool = Query(True, description="Monitor product changes"),
    monitor_hiring: bool = Query(True, description="Monitor hiring activity"),
):
    """
    Enable or configure monitoring for a company.

    The company must have been searched at least once via POST /search.
    """
    company = request.company.strip()
    cache_key = sanitize_company_name(company)
    logger.info("⚙️ Configuring monitoring for: %s", company)

    try:
        # Verify the company exists in our data
        from app.main import cache
        profile_data = cache["research"].get(cache_key)

        if not profile_data:
            raise HTTPException(
                status_code=404,
                detail=f"No data found for '{company}'. "
                       f"Please run POST /search first.",
            )

        # Save to database
        db.upsert_company(
            company_key=cache_key,
            company_name=display_company_name(company),
            industry=profile_data.get("industry", ""),
            website=profile_data.get("website", ""),
            profile_data=profile_data,
        )

        # Configure monitoring
        db.upsert_monitoring_config(
            company_key=cache_key,
            is_active=True,
            check_interval_hours=check_interval_hours,
            monitor_news=monitor_news,
            monitor_pricing=monitor_pricing,
            monitor_products=monitor_products,
            monitor_hiring=monitor_hiring,
        )

        logger.info("✅ Monitoring configured for: %s (interval: %dh)", company, check_interval_hours)

        return {
            "message": f"Monitoring enabled for {display_company_name(company)}",
            "company": display_company_name(company),
            "check_interval_hours": check_interval_hours,
            "monitors": {
                "news": monitor_news,
                "pricing": monitor_pricing,
                "products": monitor_products,
                "hiring": monitor_hiring,
            },
            "status": "success",
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.exception("Failed to configure monitoring")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to configure monitoring: {str(e)}",
        )


# ---------------------------------------------------------------------------
# List Monitoring Configurations
# ---------------------------------------------------------------------------
@router.get("/monitors", summary="List monitoring configurations")
async def list_monitors():
    """Get all active monitoring configurations."""
    try:
        monitors = db.get_active_monitors()
        return {
            "monitors": monitors,
            "total": len(monitors),
            "status": "success",
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to list monitors: {str(e)}")
