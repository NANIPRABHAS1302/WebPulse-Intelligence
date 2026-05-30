/**
 * Competitor Search Page
 * =======================
 * Full-featured competitor search and analysis page.
 * Runs the complete intelligence pipeline with step progress:
 * Search → Research → Analyze → Recommend
 */

import { useState, useEffect } from 'react'
import { useSearchParams } from 'react-router-dom'
import { motion, AnimatePresence } from 'framer-motion'
import {
  Search,
  ArrowRight,
  Building2,
  Activity,
  Lightbulb,
  Target,
  BarChart3,
  ShoppingBag,
  Megaphone,
} from 'lucide-react'

import Header from '../components/Header'
import LoadingState from '../components/LoadingState'
import CompetitorOverview from '../components/CompetitorOverview'
import SWOTCard from '../components/SWOTCard'
import SignalFeed from '../components/SignalFeed'
import RecommendationList from '../components/RecommendationList'
import { searchCompetitor, analyzeCompetitor } from '../services/api'

// Pipeline step definitions
const PIPELINE_STEPS = [
  { label: 'Searching web intelligence...', key: 'search' },
  { label: 'Running Research Agent...', key: 'research' },
  { label: 'Running Analysis Agent...', key: 'analysis' },
  { label: 'Generating recommendations...', key: 'recommend' },
]

export default function CompetitorSearch() {
  const [searchParams] = useSearchParams()
  const [company, setCompany] = useState(searchParams.get('q') || '')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  const [activeStep, setActiveStep] = useState(-1)

  // Result data
  const [profile, setProfile] = useState(null)
  const [analysis, setAnalysis] = useState(null)
  const [recommendations, setRecommendations] = useState(null)
  const [activeTab, setActiveTab] = useState('overview')

  // Auto-search if query param is present
  useEffect(() => {
    const q = searchParams.get('q')
    if (q && !profile && !loading) {
      setCompany(q)
      handleSearch(q)
    }
  }, [searchParams]) // eslint-disable-line react-hooks/exhaustive-deps

  /**
   * Run the full intelligence pipeline:
   * 1. Search & Research (POST /search)
   * 2. Analyze & Recommend (POST /analyze)
   */
  const handleSearch = async (searchCompany) => {
    const target = searchCompany || company
    if (!target.trim()) return

    setLoading(true)
    setError(null)
    setProfile(null)
    setAnalysis(null)
    setRecommendations(null)
    setActiveStep(0)

    try {
      // Step 1 & 2: Search + Research Agent
      setActiveStep(0)
      const searchResult = await searchCompetitor(target.trim())
      setProfile(searchResult.profile)
      setActiveStep(2)

      // Step 3 & 4: Analysis Agent + Recommendation Agent
      const analysisResult = await analyzeCompetitor(target.trim())
      setAnalysis(analysisResult.analysis)
      setRecommendations(analysisResult.recommendations)
      setActiveStep(4) // All done

    } catch (err) {
      console.error('Pipeline error:', err)
      setError(err.message || 'An error occurred during the intelligence pipeline.')
    } finally {
      setLoading(false)
    }
  }

  // Build step status for LoadingState component
  const getStepStatuses = () => {
    return PIPELINE_STEPS.map((step, idx) => ({
      label: step.label,
      status:
        idx < activeStep ? 'done' :
        idx === activeStep ? 'active' :
        'pending',
    }))
  }

  // Tab definitions for results view
  const tabs = [
    { key: 'overview', label: 'Overview', icon: Building2 },
    { key: 'swot', label: 'SWOT Analysis', icon: Activity },
    { key: 'signals', label: 'Signals', icon: Target },
    { key: 'recommendations', label: 'Recommendations', icon: Lightbulb },
  ]

  const hasResults = profile || analysis || recommendations

  return (
    <div className="min-h-screen">
      <Header
        title="Competitor Search"
        subtitle="Search and analyze any competitor with AI-powered intelligence"
      />

      <main className="p-6 lg:p-8 space-y-6">
        {/* ---- Search Input ---- */}
        <motion.div
          initial={{ opacity: 0, y: -10 }}
          animate={{ opacity: 1, y: 0 }}
          className="glass-card p-6"
        >
          <form
            onSubmit={(e) => {
              e.preventDefault()
              handleSearch()
            }}
            className="flex gap-3"
          >
            <div className="relative flex-1">
              <Search className="absolute left-4 top-1/2 -translate-y-1/2 w-5 h-5 text-dark-400" />
              <input
                type="text"
                value={company}
                onChange={(e) => setCompany(e.target.value)}
                placeholder="Enter company name — e.g., OpenAI, Stripe, Notion..."
                className="input-field pl-12 text-lg py-4"
                id="competitor-search-input"
                disabled={loading}
              />
            </div>
            <button
              type="submit"
              className="btn-accent flex items-center gap-2 px-8 text-lg"
              disabled={loading || !company.trim()}
            >
              {loading ? (
                <>
                  <div className="w-5 h-5 border-2 border-white/30 border-t-white rounded-full animate-spin" />
                  <span>Analyzing...</span>
                </>
              ) : (
                <>
                  <span>Analyze</span>
                  <ArrowRight className="w-5 h-5" />
                </>
              )}
            </button>
          </form>
        </motion.div>

        {/* ---- Loading State ---- */}
        <AnimatePresence mode="wait">
          {loading && (
            <motion.div
              key="loading"
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
            >
              <LoadingState
                steps={getStepStatuses()}
                message={`Analyzing ${company}...`}
              />
            </motion.div>
          )}
        </AnimatePresence>

        {/* ---- Error State ---- */}
        {error && !loading && (
          <motion.div
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            className="glass-card p-6 border-rose-500/30"
          >
            <div className="flex items-start gap-3">
              <div className="p-2 rounded-lg bg-rose-500/15">
                <Activity className="w-5 h-5 text-rose-400" />
              </div>
              <div>
                <h3 className="text-sm font-semibold text-rose-400 mb-1">Analysis Error</h3>
                <p className="text-sm text-dark-200">{error}</p>
                <button
                  onClick={() => handleSearch()}
                  className="mt-3 text-sm text-accent-400 hover:text-accent-300 flex items-center gap-1 transition-colors"
                >
                  Try again <ArrowRight className="w-3 h-3" />
                </button>
              </div>
            </div>
          </motion.div>
        )}

        {/* ---- Results ---- */}
        {hasResults && !loading && (
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.4 }}
            className="space-y-6"
          >
            {/* Tab Navigation */}
            <div className="flex items-center gap-1 p-1 rounded-xl bg-dark-900/60 border border-white/[0.04] w-fit">
              {tabs.map((tab) => (
                <button
                  key={tab.key}
                  onClick={() => setActiveTab(tab.key)}
                  className={`flex items-center gap-2 px-4 py-2.5 rounded-lg text-sm font-medium transition-all duration-200 ${
                    activeTab === tab.key
                      ? 'bg-accent-600/20 text-accent-400 shadow-sm'
                      : 'text-dark-300 hover:text-white hover:bg-white/[0.04]'
                  }`}
                >
                  <tab.icon className="w-4 h-4" />
                  <span>{tab.label}</span>
                </button>
              ))}
            </div>

            {/* Tab Content */}
            <AnimatePresence mode="wait">
              {activeTab === 'overview' && profile && (
                <motion.div
                  key="overview"
                  initial={{ opacity: 0, x: -10 }}
                  animate={{ opacity: 1, x: 0 }}
                  exit={{ opacity: 0, x: 10 }}
                  transition={{ duration: 0.2 }}
                >
                  <CompetitorOverview profile={profile} />
                </motion.div>
              )}

              {activeTab === 'swot' && analysis?.swot && (
                <motion.div
                  key="swot"
                  initial={{ opacity: 0, x: -10 }}
                  animate={{ opacity: 1, x: 0 }}
                  exit={{ opacity: 0, x: 10 }}
                  transition={{ duration: 0.2 }}
                  className="space-y-6"
                >
                  <SWOTCard swot={analysis.swot} />

                  {/* Risk & Opportunity Grid */}
                  {(analysis.risk_assessment || analysis.opportunity_assessment) && (
                    <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
                      {analysis.risk_assessment && (
                        <div className="glass-card p-5">
                          <h3 className="text-sm font-semibold text-rose-400 mb-3 flex items-center gap-2">
                            <Activity className="w-4 h-4" /> Risk Assessment
                            <span className="badge-rose ml-auto">{analysis.risk_assessment.risk_level}</span>
                          </h3>
                          <ul className="space-y-2">
                            {analysis.risk_assessment.key_risks?.map((risk, i) => (
                              <li key={i} className="flex items-start gap-2 text-sm text-dark-100">
                                <span className="w-1.5 h-1.5 rounded-full bg-rose-400 mt-1.5 flex-shrink-0" />
                                <span>{risk}</span>
                              </li>
                            ))}
                          </ul>
                          {analysis.risk_assessment.mitigation_strategies?.length > 0 && (
                            <div className="mt-4 pt-3 border-t border-white/[0.04]">
                              <p className="text-xs text-dark-400 mb-2 uppercase tracking-wider">Mitigations</p>
                              <ul className="space-y-1.5">
                                {analysis.risk_assessment.mitigation_strategies.map((s, i) => (
                                  <li key={i} className="text-xs text-dark-200 flex items-start gap-2">
                                    <ArrowRight className="w-3 h-3 mt-0.5 text-accent-400 flex-shrink-0" />
                                    <span>{s}</span>
                                  </li>
                                ))}
                              </ul>
                            </div>
                          )}
                        </div>
                      )}

                      {analysis.opportunity_assessment && (
                        <div className="glass-card p-5">
                          <h3 className="text-sm font-semibold text-emerald-400 mb-3 flex items-center gap-2">
                            <Lightbulb className="w-4 h-4" /> Opportunity Assessment
                            <span className="badge-green ml-auto">{analysis.opportunity_assessment.opportunity_level}</span>
                          </h3>
                          <ul className="space-y-2">
                            {analysis.opportunity_assessment.key_opportunities?.map((opp, i) => (
                              <li key={i} className="flex items-start gap-2 text-sm text-dark-100">
                                <span className="w-1.5 h-1.5 rounded-full bg-emerald-400 mt-1.5 flex-shrink-0" />
                                <span>{opp}</span>
                              </li>
                            ))}
                          </ul>
                          {analysis.opportunity_assessment.capture_strategies?.length > 0 && (
                            <div className="mt-4 pt-3 border-t border-white/[0.04]">
                              <p className="text-xs text-dark-400 mb-2 uppercase tracking-wider">Capture Strategies</p>
                              <ul className="space-y-1.5">
                                {analysis.opportunity_assessment.capture_strategies.map((s, i) => (
                                  <li key={i} className="text-xs text-dark-200 flex items-start gap-2">
                                    <ArrowRight className="w-3 h-3 mt-0.5 text-emerald-400 flex-shrink-0" />
                                    <span>{s}</span>
                                  </li>
                                ))}
                              </ul>
                            </div>
                          )}
                        </div>
                      )}
                    </div>
                  )}
                </motion.div>
              )}

              {activeTab === 'signals' && analysis?.competitive_signals && (
                <motion.div
                  key="signals"
                  initial={{ opacity: 0, x: -10 }}
                  animate={{ opacity: 1, x: 0 }}
                  exit={{ opacity: 0, x: 10 }}
                  transition={{ duration: 0.2 }}
                >
                  <SignalFeed signals={analysis.competitive_signals} />
                </motion.div>
              )}

              {activeTab === 'recommendations' && recommendations && (
                <motion.div
                  key="recommendations"
                  initial={{ opacity: 0, x: -10 }}
                  animate={{ opacity: 1, x: 0 }}
                  exit={{ opacity: 0, x: 10 }}
                  transition={{ duration: 0.2 }}
                  className="space-y-8"
                >
                  {/* Executive Summary */}
                  {recommendations.executive_summary && (
                    <div className="glass-card p-5">
                      <h3 className="text-sm font-semibold text-accent-400 mb-2 flex items-center gap-2">
                        <BarChart3 className="w-4 h-4" /> Executive Summary
                      </h3>
                      <p className="text-sm text-dark-100 leading-relaxed">
                        {recommendations.executive_summary}
                      </p>
                    </div>
                  )}

                  <RecommendationList
                    recommendations={recommendations.strategic_recommendations}
                    title="Strategic Recommendations"
                    icon={Target}
                  />

                  <RecommendationList
                    recommendations={recommendations.sales_recommendations}
                    title="Sales Recommendations"
                    icon={ShoppingBag}
                  />

                  <RecommendationList
                    recommendations={recommendations.gtm_actions}
                    title="GTM Actions"
                    icon={Megaphone}
                  />
                </motion.div>
              )}
            </AnimatePresence>
          </motion.div>
        )}
      </main>
    </div>
  )
}
