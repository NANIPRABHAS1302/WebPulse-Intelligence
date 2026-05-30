"""
ChromaDB Vector Store Service
===============================
Provides semantic search and RAG (Retrieval-Augmented Generation) storage
for competitive intelligence data using ChromaDB as an in-process
vector database with sentence-transformer embeddings.

Stores research profiles, analysis results, and reports as vector-embedded
documents for fast semantic retrieval and cross-company comparison.
"""

import json
import hashlib
import logging
from typing import Optional

logger = logging.getLogger("webpulse.database.chroma")

# ---------------------------------------------------------------------------
# Check for ChromaDB availability — gracefully degrade if not installed
# ---------------------------------------------------------------------------
try:
    import chromadb
    from chromadb.config import Settings

    CHROMA_AVAILABLE = True
except ImportError:
    CHROMA_AVAILABLE = False
    logger.warning(
        "ChromaDB not installed. Vector search features are disabled. "
        "Install with: pip install chromadb"
    )


class ChromaVectorStore:
    """
    Vector store backed by ChromaDB for semantic intelligence retrieval.

    Collections:
        - company_profiles: Full company research profiles
        - analysis_results: SWOT, signals, risk/opportunity data
        - market_signals: Individual competitive signals for trend analysis
        - report_chunks: Report sections for cross-reference search

    Uses ChromaDB's default embedding function (all-MiniLM-L6-v2)
    which runs locally with no API calls required.
    """

    def __init__(self, persist_directory: str = "./chroma_data"):
        self.persist_directory = persist_directory
        self.client = None
        self.collections: dict = {}
        self._initialized = False

    def initialize(self):
        """Initialize ChromaDB client and create collections."""
        if self._initialized:
            return

        if not CHROMA_AVAILABLE:
            logger.warning("ChromaDB not available — skipping initialization")
            return

        try:
            self.client = chromadb.PersistentClient(path=self.persist_directory)

            # Create or get collections
            collection_names = [
                "company_profiles",
                "analysis_results",
                "market_signals",
                "report_chunks",
            ]

            for name in collection_names:
                self.collections[name] = self.client.get_or_create_collection(
                    name=name,
                    metadata={"hnsw:space": "cosine"},
                )

            self._initialized = True
            logger.info(
                "✅ ChromaDB initialized with %d collections at: %s",
                len(self.collections),
                self.persist_directory,
            )
        except Exception as e:
            logger.error("❌ ChromaDB initialization failed: %s", str(e))
            self._initialized = False

    @property
    def is_available(self) -> bool:
        """Check if the vector store is available and initialized."""
        return CHROMA_AVAILABLE and self._initialized

    @staticmethod
    def _generate_id(prefix: str, key: str) -> str:
        """Generate a deterministic document ID."""
        hash_val = hashlib.md5(key.encode()).hexdigest()[:12]
        return f"{prefix}_{hash_val}"

    # -------------------------------------------------------------------
    # Company Profile Operations
    # -------------------------------------------------------------------
    def store_company_profile(self, company_key: str, profile_data: dict):
        """
        Store a company profile as a searchable vector document.

        Args:
            company_key: Normalized company name key.
            profile_data: Full CompetitorProfile dict.
        """
        if not self.is_available:
            return

        try:
            collection = self.collections["company_profiles"]

            # Build a rich text document from the profile
            text_parts = [
                f"Company: {profile_data.get('company_name', company_key)}",
                f"Industry: {profile_data.get('industry', 'Unknown')}",
                f"Overview: {profile_data.get('overview', '')}",
                f"Market Position: {profile_data.get('market_position', '')}",
            ]

            products = profile_data.get("main_products", [])
            if products:
                text_parts.append(f"Products: {', '.join(products)}")

            customers = profile_data.get("target_customers", [])
            if customers:
                text_parts.append(f"Target Customers: {', '.join(customers)}")

            differentiators = profile_data.get("key_differentiators", [])
            if differentiators:
                text_parts.append(f"Differentiators: {', '.join(differentiators)}")

            document = "\n".join(text_parts)
            doc_id = self._generate_id("profile", company_key)

            collection.upsert(
                ids=[doc_id],
                documents=[document],
                metadatas=[{
                    "company_key": company_key,
                    "company_name": profile_data.get("company_name", company_key),
                    "industry": profile_data.get("industry", ""),
                    "type": "company_profile",
                }],
            )

            logger.info("Stored company profile vector for: %s", company_key)

        except Exception as e:
            logger.error("Failed to store company profile vector: %s", str(e))

    def store_analysis(self, company_key: str, analysis_data: dict):
        """
        Store analysis results (SWOT, signals) as vector documents.

        Args:
            company_key: Normalized company name key.
            analysis_data: Full AnalysisResult dict.
        """
        if not self.is_available:
            return

        try:
            collection = self.collections["analysis_results"]

            # Build document from SWOT and trends
            swot = analysis_data.get("swot", {})
            text_parts = [
                f"Company: {analysis_data.get('company', company_key)}",
                f"Strengths: {'; '.join(swot.get('strengths', []))}",
                f"Weaknesses: {'; '.join(swot.get('weaknesses', []))}",
                f"Opportunities: {'; '.join(swot.get('opportunities', []))}",
                f"Threats: {'; '.join(swot.get('threats', []))}",
            ]

            trends = analysis_data.get("market_trends", [])
            if trends:
                text_parts.append(f"Market Trends: {'; '.join(trends)}")

            document = "\n".join(text_parts)
            doc_id = self._generate_id("analysis", company_key)

            collection.upsert(
                ids=[doc_id],
                documents=[document],
                metadatas=[{
                    "company_key": company_key,
                    "type": "analysis",
                    "risk_level": analysis_data.get("risk_assessment", {}).get("risk_level", "medium"),
                }],
            )

            # Also store individual signals in the signals collection
            signals = analysis_data.get("competitive_signals", [])
            signal_collection = self.collections["market_signals"]

            for i, signal in enumerate(signals):
                signal_doc = (
                    f"[{signal.get('signal_type', 'general')}] "
                    f"{signal.get('title', '')}: "
                    f"{signal.get('description', '')}"
                )
                signal_id = self._generate_id("signal", f"{company_key}_{i}")

                signal_collection.upsert(
                    ids=[signal_id],
                    documents=[signal_doc],
                    metadatas=[{
                        "company_key": company_key,
                        "signal_type": signal.get("signal_type", "general"),
                        "impact": signal.get("impact", "medium"),
                        "type": "competitive_signal",
                    }],
                )

            logger.info("Stored analysis vectors for: %s (%d signals)", company_key, len(signals))

        except Exception as e:
            logger.error("Failed to store analysis vectors: %s", str(e))

    def store_report_chunks(self, company_key: str, report_data: dict):
        """
        Store report sections as individual vector documents for search.

        Args:
            company_key: Normalized company name key.
            report_data: Full ReportResponse dict.
        """
        if not self.is_available:
            return

        try:
            collection = self.collections["report_chunks"]
            chunks = []

            # Extract battlecard as a chunk
            battlecard = report_data.get("battlecard", {})
            if battlecard.get("elevator_pitch"):
                chunks.append({
                    "text": f"Battlecard for {battlecard.get('company_name', company_key)}: "
                            f"{battlecard.get('elevator_pitch', '')}",
                    "section": "battlecard",
                })

            # Extract intelligence report sections
            ir = report_data.get("intelligence_report", {})
            for section in ["executive_overview", "market_landscape",
                          "competitive_positioning", "product_analysis",
                          "go_to_market_strategy"]:
                content = ir.get(section, "")
                if content:
                    chunks.append({
                        "text": f"[{section.replace('_', ' ').title()}] {content}",
                        "section": section,
                    })

            # Store each chunk
            for i, chunk in enumerate(chunks):
                chunk_id = self._generate_id("report", f"{company_key}_{i}")
                collection.upsert(
                    ids=[chunk_id],
                    documents=[chunk["text"]],
                    metadatas=[{
                        "company_key": company_key,
                        "section": chunk["section"],
                        "type": "report_chunk",
                    }],
                )

            logger.info("Stored %d report chunks for: %s", len(chunks), company_key)

        except Exception as e:
            logger.error("Failed to store report chunks: %s", str(e))

    # -------------------------------------------------------------------
    # Semantic Search
    # -------------------------------------------------------------------
    def search_similar_companies(
        self,
        query: str,
        n_results: int = 5,
        industry_filter: Optional[str] = None,
    ) -> list[dict]:
        """
        Find companies similar to a description or query.

        Args:
            query: Free-text description to search for.
            n_results: Maximum number of results.
            industry_filter: Optional industry to filter by.

        Returns:
            List of matching company profiles with similarity scores.
        """
        if not self.is_available:
            return []

        try:
            collection = self.collections["company_profiles"]

            where_filter = None
            if industry_filter:
                where_filter = {"industry": {"$eq": industry_filter}}

            results = collection.query(
                query_texts=[query],
                n_results=n_results,
                where=where_filter,
            )

            matches = []
            if results and results["ids"]:
                for i, doc_id in enumerate(results["ids"][0]):
                    matches.append({
                        "id": doc_id,
                        "document": results["documents"][0][i] if results["documents"] else "",
                        "metadata": results["metadatas"][0][i] if results["metadatas"] else {},
                        "distance": results["distances"][0][i] if results.get("distances") else None,
                    })

            return matches

        except Exception as e:
            logger.error("Similarity search failed: %s", str(e))
            return []

    def search_signals(
        self,
        query: str,
        n_results: int = 10,
        signal_type: Optional[str] = None,
    ) -> list[dict]:
        """
        Search competitive signals by semantic similarity.

        Args:
            query: Search query.
            n_results: Maximum results.
            signal_type: Optional signal type filter.

        Returns:
            List of matching signals.
        """
        if not self.is_available:
            return []

        try:
            collection = self.collections["market_signals"]

            where_filter = None
            if signal_type:
                where_filter = {"signal_type": {"$eq": signal_type}}

            results = collection.query(
                query_texts=[query],
                n_results=n_results,
                where=where_filter,
            )

            matches = []
            if results and results["ids"]:
                for i, doc_id in enumerate(results["ids"][0]):
                    matches.append({
                        "id": doc_id,
                        "document": results["documents"][0][i] if results["documents"] else "",
                        "metadata": results["metadatas"][0][i] if results["metadatas"] else {},
                        "distance": results["distances"][0][i] if results.get("distances") else None,
                    })

            return matches

        except Exception as e:
            logger.error("Signal search failed: %s", str(e))
            return []

    def search_reports(
        self,
        query: str,
        n_results: int = 5,
        company_key: Optional[str] = None,
    ) -> list[dict]:
        """
        Search report content by semantic similarity.

        Args:
            query: Search query.
            n_results: Maximum results.
            company_key: Optional company filter.

        Returns:
            List of matching report chunks.
        """
        if not self.is_available:
            return []

        try:
            collection = self.collections["report_chunks"]

            where_filter = None
            if company_key:
                where_filter = {"company_key": {"$eq": company_key}}

            results = collection.query(
                query_texts=[query],
                n_results=n_results,
                where=where_filter,
            )

            matches = []
            if results and results["ids"]:
                for i, doc_id in enumerate(results["ids"][0]):
                    matches.append({
                        "id": doc_id,
                        "document": results["documents"][0][i] if results["documents"] else "",
                        "metadata": results["metadatas"][0][i] if results["metadatas"] else {},
                        "distance": results["distances"][0][i] if results.get("distances") else None,
                    })

            return matches

        except Exception as e:
            logger.error("Report search failed: %s", str(e))
            return []

    # -------------------------------------------------------------------
    # Collection Stats
    # -------------------------------------------------------------------
    def get_stats(self) -> dict:
        """Get vector store statistics."""
        if not self.is_available:
            return {"available": False, "message": "ChromaDB not initialized"}

        stats = {"available": True}
        for name, collection in self.collections.items():
            try:
                stats[name] = collection.count()
            except Exception:
                stats[name] = 0

        return stats


# ---------------------------------------------------------------------------
# Module-level singleton
# ---------------------------------------------------------------------------
vector_store = ChromaVectorStore()
