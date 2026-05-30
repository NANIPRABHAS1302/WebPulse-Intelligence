"""
RAG (Retrieval-Augmented Generation) Service
==============================================
Combines ChromaDB vector search with Gemini AI to answer questions
grounded in previously collected competitive intelligence data.

This service enables:
  - Cross-company competitive comparisons
  - Natural language Q&A over stored intelligence
  - Contextual recommendations based on historical data
  - Trend analysis across monitored companies
"""

import json
import logging
from typing import Optional

from app.services.gemini_service import gemini_service
from app.database.chroma import vector_store

logger = logging.getLogger("webpulse.services.rag")

# ---------------------------------------------------------------------------
# RAG Prompt Templates
# ---------------------------------------------------------------------------
RAG_QA_PROMPT = """You are WebPulse Intelligence — an AI competitive intelligence analyst.

Answer the user's question based on the following context retrieved from our intelligence database.
If the context doesn't contain enough information, say so clearly and provide your best analysis
based on available data.

=== RETRIEVED CONTEXT ===
{context}

=== USER QUESTION ===
{question}

=== INSTRUCTIONS ===
1. Ground your answer in the provided context
2. Cite specific data points from the context
3. If comparing companies, structure your response as a comparison table in markdown
4. Be specific, data-driven, and actionable
5. If the context is insufficient, clearly indicate which parts are from stored intelligence
   vs. your general knowledge

Respond in well-structured markdown format.
"""

RAG_COMPARISON_PROMPT = """You are WebPulse Intelligence — an AI competitive intelligence analyst.

Compare the following companies based on our stored intelligence data.

=== COMPANY DATA ===
{company_data}

=== COMPARISON DIMENSIONS ===
{dimensions}

=== INSTRUCTIONS ===
Generate a detailed competitive comparison as a JSON object:

{{
    "comparison_title": "Competitive Comparison: Company A vs Company B vs ...",
    "summary": "2-3 sentence executive summary of the comparison",
    "dimension_analysis": [
        {{
            "dimension": "Market Position",
            "companies": [
                {{
                    "company_name": "Company A",
                    "assessment": "Detailed assessment",
                    "score": "strong|moderate|weak",
                    "key_evidence": "Data point supporting the assessment"
                }}
            ],
            "winner": "Company with the advantage in this dimension",
            "rationale": "Why this company leads"
        }}
    ],
    "overall_assessment": "Which company poses the greatest competitive threat and why",
    "strategic_implications": [
        "Implication 1",
        "Implication 2",
        "Implication 3"
    ]
}}
"""

RAG_TREND_PROMPT = """You are WebPulse Intelligence — an AI competitive intelligence analyst.

Analyze the following competitive signals and market data to identify trends.

=== COMPETITIVE SIGNALS ===
{signals}

=== INSTRUCTIONS ===
Generate a trend analysis as a JSON object:

{{
    "trends": [
        {{
            "trend_name": "Name of the trend",
            "description": "Detailed description",
            "affected_companies": ["Company A", "Company B"],
            "impact_level": "low|medium|high",
            "direction": "accelerating|stable|decelerating",
            "time_horizon": "immediate|short-term|long-term",
            "recommended_response": "What to do about this trend"
        }}
    ],
    "market_outlook": "Overall market outlook summary",
    "key_watchpoints": ["Thing to watch 1", "Thing to watch 2"]
}}

Identify at least 3 distinct trends. Be specific about which companies are affected.
"""


class RAGService:
    """
    Retrieval-Augmented Generation service for competitive intelligence.

    Combines vector search (ChromaDB) with LLM generation (Gemini)
    to provide grounded, contextual intelligence responses.
    """

    def __init__(self):
        self.gemini = gemini_service
        self.vector_store = vector_store

    @property
    def is_available(self) -> bool:
        """Check if RAG capabilities are available."""
        return self.vector_store.is_available

    def ask(self, question: str, company_key: Optional[str] = None) -> dict:
        """
        Answer a natural-language question using stored intelligence.

        Retrieves relevant context from the vector store, then uses
        Gemini to generate a grounded response.

        Args:
            question: The user's question in natural language.
            company_key: Optional company filter for scoped queries.

        Returns:
            Dict with 'answer', 'sources', and 'confidence'.
        """
        logger.info("RAG query: %s (scope: %s)", question[:100], company_key or "all")

        # Retrieve relevant context from multiple collections
        context_parts = []
        sources = []

        # Search company profiles
        profile_results = self.vector_store.search_similar_companies(question, n_results=3)
        for match in profile_results:
            context_parts.append(match["document"])
            sources.append({
                "type": "company_profile",
                "company": match["metadata"].get("company_name", "Unknown"),
            })

        # Search competitive signals
        signal_results = self.vector_store.search_signals(question, n_results=5)
        for match in signal_results:
            context_parts.append(match["document"])
            sources.append({
                "type": "competitive_signal",
                "company": match["metadata"].get("company_key", "Unknown"),
                "signal_type": match["metadata"].get("signal_type", "general"),
            })

        # Search reports
        report_results = self.vector_store.search_reports(
            question, n_results=3, company_key=company_key
        )
        for match in report_results:
            context_parts.append(match["document"])
            sources.append({
                "type": "report",
                "section": match["metadata"].get("section", "Unknown"),
                "company": match["metadata"].get("company_key", "Unknown"),
            })

        if not context_parts:
            return {
                "answer": (
                    "I don't have enough stored intelligence data to answer this question. "
                    "Please search and analyze some companies first using the /search and /analyze "
                    "endpoints, then I can provide grounded answers."
                ),
                "sources": [],
                "confidence": "low",
                "context_used": False,
            }

        # Build the context string
        context = "\n\n---\n\n".join(context_parts)

        # Generate response with Gemini
        prompt = RAG_QA_PROMPT.format(context=context, question=question)

        try:
            answer = self.gemini.generate_response(prompt)
            return {
                "answer": answer,
                "sources": sources,
                "confidence": "high" if len(sources) >= 3 else "medium",
                "context_used": True,
                "context_count": len(context_parts),
            }
        except Exception as e:
            logger.error("RAG generation failed: %s", str(e))
            return {
                "answer": f"Failed to generate response: {str(e)}",
                "sources": sources,
                "confidence": "low",
                "context_used": True,
            }

    def compare_companies(
        self,
        company_keys: list[str],
        dimensions: Optional[list[str]] = None,
    ) -> dict:
        """
        Compare multiple companies across specified dimensions.

        Args:
            company_keys: List of company cache keys to compare.
            dimensions: Optional list of comparison dimensions.
                       Defaults to standard competitive dimensions.

        Returns:
            Dict with structured comparison data.
        """
        if not dimensions:
            dimensions = [
                "Market Position",
                "Product Strength",
                "Innovation Pace",
                "Go-to-Market Strategy",
                "Financial Health",
                "Customer Base",
                "Competitive Threat Level",
            ]

        logger.info("RAG comparison: %s across %d dimensions", company_keys, len(dimensions))

        # Retrieve profile data for each company
        company_data_parts = []
        for key in company_keys:
            results = self.vector_store.search_similar_companies(key, n_results=1)
            if results:
                company_data_parts.append(results[0]["document"])
            else:
                company_data_parts.append(f"No stored data for: {key}")

        company_data = "\n\n---\n\n".join(company_data_parts)
        dimensions_text = "\n".join(f"- {d}" for d in dimensions)

        prompt = RAG_COMPARISON_PROMPT.format(
            company_data=company_data,
            dimensions=dimensions_text,
        )

        try:
            result = self.gemini.generate_json_response(prompt)
            return {
                "comparison": result,
                "companies": company_keys,
                "dimensions": dimensions,
                "status": "success",
            }
        except Exception as e:
            logger.error("RAG comparison failed: %s", str(e))
            return {
                "comparison": {},
                "companies": company_keys,
                "error": str(e),
                "status": "error",
            }

    def analyze_trends(self, limit: int = 20) -> dict:
        """
        Analyze competitive trends across all monitored companies.

        Retrieves recent competitive signals from the vector store
        and uses Gemini to identify and analyze trends.

        Args:
            limit: Maximum number of signals to analyze.

        Returns:
            Dict with trend analysis results.
        """
        logger.info("RAG trend analysis — fetching up to %d signals", limit)

        # Get all competitive signals from the vector store
        signal_results = self.vector_store.search_signals(
            "competitive intelligence market trends pricing product changes",
            n_results=limit,
        )

        if not signal_results:
            return {
                "trends": [],
                "market_outlook": "Insufficient data for trend analysis.",
                "key_watchpoints": [],
                "status": "insufficient_data",
            }

        signals_text = "\n".join(
            f"- {r['document']}" for r in signal_results
        )

        prompt = RAG_TREND_PROMPT.format(signals=signals_text)

        try:
            result = self.gemini.generate_json_response(prompt)
            return {
                **result,
                "signal_count": len(signal_results),
                "status": "success",
            }
        except Exception as e:
            logger.error("RAG trend analysis failed: %s", str(e))
            return {
                "trends": [],
                "error": str(e),
                "status": "error",
            }

    # -------------------------------------------------------------------
    # Index management helpers
    # -------------------------------------------------------------------
    def index_company_data(
        self,
        company_key: str,
        profile_data: Optional[dict] = None,
        analysis_data: Optional[dict] = None,
        report_data: Optional[dict] = None,
    ):
        """
        Index all available data for a company into the vector store.

        Convenience method to store profile, analysis, and report data
        in a single call.

        Args:
            company_key: Normalized company key.
            profile_data: CompetitorProfile dict (optional).
            analysis_data: AnalysisResult dict (optional).
            report_data: ReportResponse dict (optional).
        """
        if not self.is_available:
            logger.debug("Vector store not available — skipping indexing")
            return

        if profile_data:
            self.vector_store.store_company_profile(company_key, profile_data)

        if analysis_data:
            self.vector_store.store_analysis(company_key, analysis_data)

        if report_data:
            self.vector_store.store_report_chunks(company_key, report_data)

        logger.info("Indexed all available data for: %s", company_key)

    def get_stats(self) -> dict:
        """Get RAG service statistics."""
        return {
            "rag_available": self.is_available,
            "vector_store": self.vector_store.get_stats(),
        }


# ---------------------------------------------------------------------------
# Module-level singleton
# ---------------------------------------------------------------------------
rag_service = RAGService()
