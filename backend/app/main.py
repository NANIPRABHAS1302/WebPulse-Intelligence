"""
WebPulse Intelligence — FastAPI Application Entry Point
========================================================
Main application server with CORS middleware, route registration,
health check, and error handling.
"""

import os
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from dotenv import load_dotenv

# ---------------------------------------------------------------------------
# Environment & Logging
# ---------------------------------------------------------------------------
load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
)
logger = logging.getLogger("webpulse")

# ---------------------------------------------------------------------------
# In-memory cache shared across routes (session-scoped persistence)
# Keys are lowercased company names.
# ---------------------------------------------------------------------------
cache: dict = {
    "research": {},   # company -> CompetitorProfile dict
    "analysis": {},   # company -> AnalysisResult dict
    "recommendations": {},  # company -> recommendations dict
    "reports": {},    # company -> ReportResponse dict
    "history": [],    # list of recent company searches (for dashboard)
}

# ---------------------------------------------------------------------------
# Lifespan (startup / shutdown)
# ---------------------------------------------------------------------------
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown events for the application."""
    logger.info("🚀 WebPulse Intelligence starting up...")
    logger.info("   Gemini API key: %s", "✅ configured" if os.getenv("GEMINI_API_KEY") else "❌ missing")
    logger.info("   Bright Data key: %s", "✅ configured" if os.getenv("BRIGHTDATA_API_KEY") else "❌ missing")
    # Initialize persistent storage
    try:
        from app.database.postgres import db
        db.initialize()
        logger.info("   Database: ✅ initialized")
    except Exception as e:
        logger.warning("   Database: ⚠️ failed to initialize (%s) — using in-memory cache only", str(e))
    yield
    logger.info("🛑 WebPulse Intelligence shutting down.")

# ---------------------------------------------------------------------------
# FastAPI App
# ---------------------------------------------------------------------------
app = FastAPI(
    title="WebPulse Intelligence",
    description="Transforming Live Web Signals into Revenue Intelligence — "
                "An autonomous GTM Intelligence platform powered by Gemini AI and Bright Data.",
    version="1.0.0",
    lifespan=lifespan,
)

# ---------------------------------------------------------------------------
# CORS — allow the Vite dev server and production frontend
# ---------------------------------------------------------------------------
FRONTEND_URL = os.getenv("FRONTEND_URL", "http://localhost:5173")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[FRONTEND_URL, "http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------------------------------------------------------------------------
# Global exception handler
# ---------------------------------------------------------------------------
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Catch-all for unhandled exceptions so the API never returns raw 500s."""
    logger.exception("Unhandled error on %s %s", request.method, request.url.path)
    return JSONResponse(
        status_code=500,
        content={
            "error": "internal_server_error",
            "message": "An unexpected error occurred. Please try again later.",
            "detail": str(exc),
        },
    )

# ---------------------------------------------------------------------------
# Register route modules
# ---------------------------------------------------------------------------
from app.routes.search import router as search_router      # noqa: E402
from app.routes.analyze import router as analyze_router    # noqa: E402
from app.routes.reports import router as reports_router    # noqa: E402
from app.routes.alerts import router as alerts_router      # noqa: E402

app.include_router(search_router, tags=["Search"])
app.include_router(analyze_router, tags=["Analysis"])
app.include_router(reports_router, tags=["Reports"])
app.include_router(alerts_router)

# ---------------------------------------------------------------------------
# Health check & root
# ---------------------------------------------------------------------------
@app.get("/", summary="Health check")
async def health_check():
    """Simple health check endpoint."""
    return {
        "status": "healthy",
        "service": "WebPulse Intelligence",
        "version": "1.0.0",
        "message": "Transforming Live Web Signals into Revenue Intelligence",
    }


@app.get("/cache-status", summary="View cache stats")
async def cache_status():
    """Returns how many items are stored in each cache bucket."""
    return {
        "research": len(cache["research"]),
        "analysis": len(cache["analysis"]),
        "recommendations": len(cache["recommendations"]),
        "reports": len(cache["reports"]),
        "history_count": len(cache["history"]),
    }
