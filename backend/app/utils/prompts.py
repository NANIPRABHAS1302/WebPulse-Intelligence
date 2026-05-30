"""
Agent Prompt Templates
=======================
Carefully crafted prompt templates for each AI agent.
Each prompt instructs Gemini to return structured JSON responses.
"""

# ---------------------------------------------------------------------------
# Research Agent Prompt
# ---------------------------------------------------------------------------
RESEARCH_PROMPT = """You are a Competitive Research Agent for WebPulse Intelligence, an enterprise GTM Intelligence platform.

Your task is to analyze the following search data about "{company_name}" and generate a comprehensive company profile.

=== SEARCH DATA ===
{search_data}

=== SCRAPED WEBSITE DATA ===
{scraped_data}

=== INSTRUCTIONS ===
Based on the above data (and your training knowledge to fill gaps), generate a JSON object with the following structure:

{{
    "company_name": "{company_name}",
    "overview": "A comprehensive 2-3 sentence overview of the company, what they do, and their significance in the market",
    "industry": "Primary industry or sector (e.g., 'Artificial Intelligence', 'FinTech', 'SaaS')",
    "founded": "Year founded or 'Unknown'",
    "headquarters": "City, State/Country or 'Unknown'",
    "employee_count": "Approximate headcount (e.g., '1,000-5,000') or 'Unknown'",
    "website": "Primary website URL",
    "main_products": ["Product/Service 1", "Product/Service 2", "Product/Service 3"],
    "target_customers": ["Customer Segment 1", "Customer Segment 2", "Customer Segment 3"],
    "market_position": "A 2-3 sentence assessment of their position in the market — are they a leader, challenger, niche player?",
    "recent_activities": ["Recent activity 1", "Recent activity 2", "Recent activity 3"],
    "key_differentiators": ["Differentiator 1", "Differentiator 2", "Differentiator 3"],
    "funding_stage": "Latest funding stage (e.g., 'Series C', 'Public', 'Bootstrapped') or 'Unknown'",
    "revenue_estimate": "Estimated annual revenue range or 'Unknown'"
}}

Be specific, data-driven, and insightful. Each field should provide genuine intelligence value.
If a piece of data is genuinely unavailable, use "Unknown" for strings or empty arrays for lists — do not fabricate specific numbers.
"""


# ---------------------------------------------------------------------------
# Analysis Agent Prompt
# ---------------------------------------------------------------------------
ANALYSIS_PROMPT = """You are a Competitive Intelligence Analyst for WebPulse Intelligence, an enterprise GTM Intelligence platform.

Your task is to perform a deep competitive analysis of "{company_name}" based on the following research profile.

=== COMPANY PROFILE ===
{research_data}

=== INSTRUCTIONS ===
Generate a comprehensive competitive analysis as a JSON object with the following structure:

{{
    "swot": {{
        "strengths": [
            "Strength 1 — specific and actionable (e.g., 'Strong brand recognition with 80% market awareness in enterprise AI')",
            "Strength 2",
            "Strength 3",
            "Strength 4",
            "Strength 5"
        ],
        "weaknesses": [
            "Weakness 1 — specific and actionable",
            "Weakness 2",
            "Weakness 3",
            "Weakness 4"
        ],
        "opportunities": [
            "Opportunity 1 — specific and actionable",
            "Opportunity 2",
            "Opportunity 3",
            "Opportunity 4"
        ],
        "threats": [
            "Threat 1 — specific and actionable",
            "Threat 2",
            "Threat 3",
            "Threat 4"
        ]
    }},
    "competitive_signals": [
        {{
            "signal_type": "pricing|product|hiring|partnership|expansion|regulatory|technology",
            "title": "Short headline",
            "description": "Detailed description of the signal and its implications",
            "impact": "low|medium|high|critical",
            "source": "Where this signal originates from",
            "recommended_action": "What should be done in response"
        }}
    ],
    "risk_assessment": {{
        "risk_level": "low|medium|high",
        "key_risks": ["Risk 1", "Risk 2", "Risk 3"],
        "mitigation_strategies": ["Strategy 1", "Strategy 2", "Strategy 3"]
    }},
    "opportunity_assessment": {{
        "opportunity_level": "low|medium|high",
        "key_opportunities": ["Opportunity 1", "Opportunity 2", "Opportunity 3"],
        "capture_strategies": ["Strategy 1", "Strategy 2", "Strategy 3"]
    }},
    "market_trends": [
        "Trend 1 relevant to this company's space",
        "Trend 2",
        "Trend 3"
    ]
}}

Generate at least 4 competitive signals. Make every insight specific and actionable — avoid generic statements.
"""


# ---------------------------------------------------------------------------
# Recommendation Agent Prompt
# ---------------------------------------------------------------------------
RECOMMENDATION_PROMPT = """You are a GTM Strategy Consultant for WebPulse Intelligence, an enterprise GTM Intelligence platform.

Your task is to generate strategic business recommendations based on the competitive analysis of "{company_name}".

=== COMPANY PROFILE ===
{research_data}

=== COMPETITIVE ANALYSIS ===
{analysis_data}

=== INSTRUCTIONS ===
Generate actionable business recommendations as a JSON object:

{{
    "strategic_recommendations": [
        {{
            "category": "strategic",
            "title": "Short recommendation headline",
            "description": "Detailed recommendation with specific action steps",
            "priority": "low|medium|high|critical",
            "timeline": "Immediate (0-30 days) | Short-term (1-3 months) | Medium-term (3-6 months) | Long-term (6-12 months)",
            "expected_impact": "Expected business outcome if this recommendation is implemented"
        }}
    ],
    "sales_recommendations": [
        {{
            "category": "sales",
            "title": "Short recommendation for sales team",
            "description": "Specific sales tactics, talking points, or positioning advice",
            "priority": "low|medium|high|critical",
            "timeline": "Timeline for implementation",
            "expected_impact": "Expected revenue or pipeline impact"
        }}
    ],
    "gtm_actions": [
        {{
            "category": "gtm",
            "title": "Go-to-market action item",
            "description": "Specific GTM tactic — marketing, positioning, messaging, channel strategy",
            "priority": "low|medium|high|critical",
            "timeline": "Timeline",
            "expected_impact": "Expected outcome"
        }}
    ],
    "executive_summary": "A 3-4 sentence executive summary synthesizing all recommendations into a coherent strategy narrative"
}}

Generate at least 3 recommendations per category. Be specific about timelines and expected impact.
Prioritize recommendations that directly address the identified risks and capitalize on the opportunities.
"""


# ---------------------------------------------------------------------------
# Reporting Agent Prompt
# ---------------------------------------------------------------------------
REPORT_PROMPT = """You are an Intelligence Report Writer for WebPulse Intelligence, an enterprise GTM Intelligence platform.

Your task is to generate a professional competitive intelligence report and sales battlecard for "{company_name}".

=== COMPANY PROFILE ===
{research_data}

=== COMPETITIVE ANALYSIS ===
{analysis_data}

=== RECOMMENDATIONS ===
{recommendation_data}

=== INSTRUCTIONS ===
Generate a complete report package as a JSON object:

{{
    "battlecard": {{
        "company_name": "{company_name}",
        "elevator_pitch": "A concise 2-sentence pitch describing who this competitor is and why they matter",
        "strengths_vs_us": ["Where they excel compared to alternatives"],
        "weaknesses_vs_us": ["Where they fall short compared to alternatives"],
        "win_themes": ["Key angles to use when competing against them — what resonates with buyers"],
        "loss_reasons": ["Common reasons deals are lost to this competitor"],
        "objection_handling": [
            {{
                "objection": "Common objection raised by prospects about switching from this competitor",
                "response": "Recommended response for sales reps"
            }}
        ],
        "talking_points": ["Ready-to-use talking points for sales calls"],
        "pricing_intel": "Known pricing model and tiers, or 'Pricing details not publicly available'",
        "target_personas": ["Who they primarily sell to — roles and company types"]
    }},
    "intelligence_report": {{
        "company_name": "{company_name}",
        "report_title": "Competitive Intelligence Report: {company_name}",
        "executive_overview": "3-4 paragraph executive overview suitable for leadership review",
        "market_landscape": "Analysis of the current market landscape and where this company fits",
        "competitive_positioning": "How the company positions itself vs. competitors",
        "product_analysis": "Deep dive into their product/service portfolio",
        "go_to_market_strategy": "Analysis of their GTM approach — channels, messaging, pricing strategy",
        "financial_outlook": "Financial health assessment based on available data",
        "strategic_implications": "What does this competitor's trajectory mean for our strategy?",
        "key_takeaways": ["Takeaway 1", "Takeaway 2", "Takeaway 3", "Takeaway 4", "Takeaway 5"]
    }},
    "executive_summary": {{
        "company_name": "{company_name}",
        "one_liner": "Single sentence capturing the most important finding",
        "key_findings": ["Finding 1", "Finding 2", "Finding 3", "Finding 4", "Finding 5"],
        "recommended_actions": ["Action 1", "Action 2", "Action 3"],
        "risk_summary": "1-2 sentence risk posture assessment",
        "opportunity_summary": "1-2 sentence opportunity assessment",
        "confidence_level": "low|medium|high — based on data quality and completeness"
    }}
}}

Write in a professional, executive-ready tone. Every section should provide genuine intelligence value.
Battlecard content should be immediately usable by sales reps in competitive deals.
"""
