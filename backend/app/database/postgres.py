"""
PostgreSQL Database Manager
=============================
Provides persistent storage for competitive intelligence data using
PostgreSQL (production) or SQLite (development fallback).

Handles connection pooling, schema migration, and CRUD operations
for companies, analyses, reports, and alert configurations.
"""

import os
import json
import sqlite3
import logging
from datetime import datetime, timezone
from typing import Optional
from contextlib import contextmanager

from dotenv import load_dotenv

load_dotenv()
logger = logging.getLogger("webpulse.database.postgres")

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
DATABASE_URL = os.getenv("DATABASE_URL", "")
SQLITE_PATH = os.getenv("SQLITE_PATH", "webpulse_intelligence.db")

# ---------------------------------------------------------------------------
# Schema Definition
# ---------------------------------------------------------------------------
SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS companies (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    company_key TEXT UNIQUE NOT NULL,
    company_name TEXT NOT NULL,
    industry TEXT DEFAULT '',
    website TEXT DEFAULT '',
    profile_data TEXT DEFAULT '{}',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS analyses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    company_key TEXT NOT NULL,
    analysis_data TEXT DEFAULT '{}',
    recommendation_data TEXT DEFAULT '{}',
    created_at TEXT NOT NULL,
    FOREIGN KEY (company_key) REFERENCES companies(company_key)
);

CREATE TABLE IF NOT EXISTS reports (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    company_key TEXT NOT NULL,
    report_type TEXT DEFAULT 'full',
    battlecard_data TEXT DEFAULT '{}',
    intelligence_report_data TEXT DEFAULT '{}',
    executive_summary_data TEXT DEFAULT '{}',
    created_at TEXT NOT NULL,
    FOREIGN KEY (company_key) REFERENCES companies(company_key)
);

CREATE TABLE IF NOT EXISTS alerts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    company_key TEXT NOT NULL,
    alert_type TEXT NOT NULL DEFAULT 'change_detected',
    title TEXT NOT NULL,
    description TEXT DEFAULT '',
    severity TEXT DEFAULT 'medium',
    is_read INTEGER DEFAULT 0,
    metadata TEXT DEFAULT '{}',
    created_at TEXT NOT NULL,
    FOREIGN KEY (company_key) REFERENCES companies(company_key)
);

CREATE TABLE IF NOT EXISTS monitoring_configs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    company_key TEXT UNIQUE NOT NULL,
    is_active INTEGER DEFAULT 1,
    check_interval_hours INTEGER DEFAULT 24,
    monitor_news INTEGER DEFAULT 1,
    monitor_pricing INTEGER DEFAULT 1,
    monitor_products INTEGER DEFAULT 1,
    monitor_hiring INTEGER DEFAULT 1,
    last_checked_at TEXT,
    created_at TEXT NOT NULL,
    FOREIGN KEY (company_key) REFERENCES companies(company_key)
);

CREATE INDEX IF NOT EXISTS idx_analyses_company ON analyses(company_key);
CREATE INDEX IF NOT EXISTS idx_reports_company ON reports(company_key);
CREATE INDEX IF NOT EXISTS idx_alerts_company ON alerts(company_key);
CREATE INDEX IF NOT EXISTS idx_alerts_unread ON alerts(is_read) WHERE is_read = 0;
CREATE INDEX IF NOT EXISTS idx_monitoring_active ON monitoring_configs(is_active) WHERE is_active = 1;
"""


class DatabaseManager:
    """
    SQLite-backed persistent storage manager.

    Uses SQLite for local / single-instance deployments.
    All data is stored as JSON strings for flexible schema evolution.
    """

    def __init__(self, db_path: str = SQLITE_PATH):
        self.db_path = db_path
        self._initialized = False

    def _get_connection(self) -> sqlite3.Connection:
        """Create a new SQLite connection with WAL mode for concurrency."""
        conn = sqlite3.connect(self.db_path, timeout=10)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA journal_mode=WAL")
        conn.execute("PRAGMA foreign_keys=ON")
        return conn

    @contextmanager
    def get_db(self):
        """Context manager for database connections with auto-commit."""
        conn = self._get_connection()
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def initialize(self):
        """Run schema migration to create tables if they don't exist."""
        if self._initialized:
            return

        try:
            with self.get_db() as conn:
                conn.executescript(SCHEMA_SQL)
            self._initialized = True
            logger.info("✅ Database initialized at: %s", self.db_path)
        except Exception as e:
            logger.error("❌ Database initialization failed: %s", str(e))
            raise

    @staticmethod
    def _now() -> str:
        """Return current UTC timestamp as ISO string."""
        return datetime.now(timezone.utc).isoformat()

    # -------------------------------------------------------------------
    # Company CRUD
    # -------------------------------------------------------------------
    def upsert_company(
        self,
        company_key: str,
        company_name: str,
        industry: str = "",
        website: str = "",
        profile_data: dict | None = None,
    ) -> int:
        """Insert or update a company record. Returns the row ID."""
        self.initialize()
        now = self._now()
        profile_json = json.dumps(profile_data or {}, default=str)

        with self.get_db() as conn:
            conn.execute(
                """
                INSERT INTO companies (company_key, company_name, industry, website, profile_data, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(company_key) DO UPDATE SET
                    company_name = excluded.company_name,
                    industry = excluded.industry,
                    website = excluded.website,
                    profile_data = excluded.profile_data,
                    updated_at = excluded.updated_at
                """,
                (company_key, company_name, industry, website, profile_json, now, now),
            )
            cursor = conn.execute(
                "SELECT id FROM companies WHERE company_key = ?", (company_key,)
            )
            row = cursor.fetchone()
            return row["id"] if row else 0

    def get_company(self, company_key: str) -> Optional[dict]:
        """Retrieve a company by its cache key."""
        self.initialize()
        with self.get_db() as conn:
            cursor = conn.execute(
                "SELECT * FROM companies WHERE company_key = ?", (company_key,)
            )
            row = cursor.fetchone()
            if row:
                result = dict(row)
                result["profile_data"] = json.loads(result.get("profile_data", "{}"))
                return result
        return None

    def list_companies(self, limit: int = 50) -> list[dict]:
        """List all tracked companies, most recently updated first."""
        self.initialize()
        with self.get_db() as conn:
            cursor = conn.execute(
                "SELECT * FROM companies ORDER BY updated_at DESC LIMIT ?", (limit,)
            )
            rows = cursor.fetchall()
            results = []
            for row in rows:
                item = dict(row)
                item["profile_data"] = json.loads(item.get("profile_data", "{}"))
                results.append(item)
            return results

    # -------------------------------------------------------------------
    # Analysis CRUD
    # -------------------------------------------------------------------
    def save_analysis(
        self,
        company_key: str,
        analysis_data: dict,
        recommendation_data: dict | None = None,
    ) -> int:
        """Save an analysis result. Returns the row ID."""
        self.initialize()
        now = self._now()
        with self.get_db() as conn:
            cursor = conn.execute(
                """
                INSERT INTO analyses (company_key, analysis_data, recommendation_data, created_at)
                VALUES (?, ?, ?, ?)
                """,
                (
                    company_key,
                    json.dumps(analysis_data, default=str),
                    json.dumps(recommendation_data or {}, default=str),
                    now,
                ),
            )
            return cursor.lastrowid or 0

    def get_latest_analysis(self, company_key: str) -> Optional[dict]:
        """Get the most recent analysis for a company."""
        self.initialize()
        with self.get_db() as conn:
            cursor = conn.execute(
                """
                SELECT * FROM analyses WHERE company_key = ?
                ORDER BY created_at DESC LIMIT 1
                """,
                (company_key,),
            )
            row = cursor.fetchone()
            if row:
                result = dict(row)
                result["analysis_data"] = json.loads(result.get("analysis_data", "{}"))
                result["recommendation_data"] = json.loads(
                    result.get("recommendation_data", "{}")
                )
                return result
        return None

    # -------------------------------------------------------------------
    # Report CRUD
    # -------------------------------------------------------------------
    def save_report(
        self,
        company_key: str,
        battlecard_data: dict,
        intelligence_report_data: dict,
        executive_summary_data: dict,
        report_type: str = "full",
    ) -> int:
        """Save a generated report. Returns the row ID."""
        self.initialize()
        now = self._now()
        with self.get_db() as conn:
            cursor = conn.execute(
                """
                INSERT INTO reports (company_key, report_type, battlecard_data,
                    intelligence_report_data, executive_summary_data, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    company_key,
                    report_type,
                    json.dumps(battlecard_data, default=str),
                    json.dumps(intelligence_report_data, default=str),
                    json.dumps(executive_summary_data, default=str),
                    now,
                ),
            )
            return cursor.lastrowid or 0

    def get_latest_report(self, company_key: str) -> Optional[dict]:
        """Get the most recent report for a company."""
        self.initialize()
        with self.get_db() as conn:
            cursor = conn.execute(
                """
                SELECT * FROM reports WHERE company_key = ?
                ORDER BY created_at DESC LIMIT 1
                """,
                (company_key,),
            )
            row = cursor.fetchone()
            if row:
                result = dict(row)
                result["battlecard_data"] = json.loads(
                    result.get("battlecard_data", "{}")
                )
                result["intelligence_report_data"] = json.loads(
                    result.get("intelligence_report_data", "{}")
                )
                result["executive_summary_data"] = json.loads(
                    result.get("executive_summary_data", "{}")
                )
                return result
        return None

    # -------------------------------------------------------------------
    # Alert CRUD
    # -------------------------------------------------------------------
    def create_alert(
        self,
        company_key: str,
        alert_type: str,
        title: str,
        description: str = "",
        severity: str = "medium",
        metadata: dict | None = None,
    ) -> int:
        """Create a new alert. Returns the row ID."""
        self.initialize()
        now = self._now()
        with self.get_db() as conn:
            cursor = conn.execute(
                """
                INSERT INTO alerts (company_key, alert_type, title, description,
                    severity, metadata, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    company_key,
                    alert_type,
                    title,
                    description,
                    severity,
                    json.dumps(metadata or {}, default=str),
                    now,
                ),
            )
            return cursor.lastrowid or 0

    def get_alerts(
        self,
        company_key: Optional[str] = None,
        unread_only: bool = False,
        limit: int = 50,
    ) -> list[dict]:
        """Retrieve alerts, optionally filtered by company and read status."""
        self.initialize()
        query = "SELECT * FROM alerts WHERE 1=1"
        params: list = []

        if company_key:
            query += " AND company_key = ?"
            params.append(company_key)
        if unread_only:
            query += " AND is_read = 0"

        query += " ORDER BY created_at DESC LIMIT ?"
        params.append(limit)

        with self.get_db() as conn:
            cursor = conn.execute(query, params)
            rows = cursor.fetchall()
            results = []
            for row in rows:
                item = dict(row)
                item["metadata"] = json.loads(item.get("metadata", "{}"))
                item["is_read"] = bool(item.get("is_read", 0))
                results.append(item)
            return results

    def mark_alert_read(self, alert_id: int) -> bool:
        """Mark an alert as read."""
        self.initialize()
        with self.get_db() as conn:
            cursor = conn.execute(
                "UPDATE alerts SET is_read = 1 WHERE id = ?", (alert_id,)
            )
            return cursor.rowcount > 0

    def mark_all_alerts_read(self, company_key: Optional[str] = None) -> int:
        """Mark all alerts as read. Returns count of updated rows."""
        self.initialize()
        with self.get_db() as conn:
            if company_key:
                cursor = conn.execute(
                    "UPDATE alerts SET is_read = 1 WHERE company_key = ? AND is_read = 0",
                    (company_key,),
                )
            else:
                cursor = conn.execute(
                    "UPDATE alerts SET is_read = 1 WHERE is_read = 0"
                )
            return cursor.rowcount

    def get_unread_alert_count(self, company_key: Optional[str] = None) -> int:
        """Count unread alerts."""
        self.initialize()
        with self.get_db() as conn:
            if company_key:
                cursor = conn.execute(
                    "SELECT COUNT(*) as cnt FROM alerts WHERE company_key = ? AND is_read = 0",
                    (company_key,),
                )
            else:
                cursor = conn.execute(
                    "SELECT COUNT(*) as cnt FROM alerts WHERE is_read = 0"
                )
            row = cursor.fetchone()
            return row["cnt"] if row else 0

    # -------------------------------------------------------------------
    # Monitoring Configuration CRUD
    # -------------------------------------------------------------------
    def upsert_monitoring_config(
        self,
        company_key: str,
        is_active: bool = True,
        check_interval_hours: int = 24,
        monitor_news: bool = True,
        monitor_pricing: bool = True,
        monitor_products: bool = True,
        monitor_hiring: bool = True,
    ) -> int:
        """Create or update monitoring configuration for a company."""
        self.initialize()
        now = self._now()
        with self.get_db() as conn:
            conn.execute(
                """
                INSERT INTO monitoring_configs
                    (company_key, is_active, check_interval_hours,
                     monitor_news, monitor_pricing, monitor_products,
                     monitor_hiring, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(company_key) DO UPDATE SET
                    is_active = excluded.is_active,
                    check_interval_hours = excluded.check_interval_hours,
                    monitor_news = excluded.monitor_news,
                    monitor_pricing = excluded.monitor_pricing,
                    monitor_products = excluded.monitor_products,
                    monitor_hiring = excluded.monitor_hiring
                """,
                (
                    company_key,
                    int(is_active),
                    check_interval_hours,
                    int(monitor_news),
                    int(monitor_pricing),
                    int(monitor_products),
                    int(monitor_hiring),
                    now,
                ),
            )
            cursor = conn.execute(
                "SELECT id FROM monitoring_configs WHERE company_key = ?",
                (company_key,),
            )
            row = cursor.fetchone()
            return row["id"] if row else 0

    def get_monitoring_config(self, company_key: str) -> Optional[dict]:
        """Get monitoring config for a company."""
        self.initialize()
        with self.get_db() as conn:
            cursor = conn.execute(
                "SELECT * FROM monitoring_configs WHERE company_key = ?",
                (company_key,),
            )
            row = cursor.fetchone()
            if row:
                result = dict(row)
                result["is_active"] = bool(result.get("is_active", 0))
                result["monitor_news"] = bool(result.get("monitor_news", 0))
                result["monitor_pricing"] = bool(result.get("monitor_pricing", 0))
                result["monitor_products"] = bool(result.get("monitor_products", 0))
                result["monitor_hiring"] = bool(result.get("monitor_hiring", 0))
                return result
        return None

    def get_active_monitors(self) -> list[dict]:
        """Get all active monitoring configurations."""
        self.initialize()
        with self.get_db() as conn:
            cursor = conn.execute(
                """
                SELECT mc.*, c.company_name
                FROM monitoring_configs mc
                JOIN companies c ON c.company_key = mc.company_key
                WHERE mc.is_active = 1
                ORDER BY mc.last_checked_at ASC NULLS FIRST
                """
            )
            rows = cursor.fetchall()
            results = []
            for row in rows:
                item = dict(row)
                item["is_active"] = bool(item.get("is_active", 0))
                results.append(item)
            return results

    def update_last_checked(self, company_key: str):
        """Update the last_checked_at timestamp for a monitoring config."""
        self.initialize()
        now = self._now()
        with self.get_db() as conn:
            conn.execute(
                "UPDATE monitoring_configs SET last_checked_at = ? WHERE company_key = ?",
                (now, company_key),
            )

    # -------------------------------------------------------------------
    # Stats
    # -------------------------------------------------------------------
    def get_stats(self) -> dict:
        """Get database statistics."""
        self.initialize()
        with self.get_db() as conn:
            stats = {}
            for table in ["companies", "analyses", "reports", "alerts", "monitoring_configs"]:
                cursor = conn.execute(f"SELECT COUNT(*) as cnt FROM {table}")
                row = cursor.fetchone()
                stats[table] = row["cnt"] if row else 0
            return stats


# ---------------------------------------------------------------------------
# Module-level singleton
# ---------------------------------------------------------------------------
db = DatabaseManager()
