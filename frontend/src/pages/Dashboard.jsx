/**
 * Dashboard Page
 * ===============
 * Main landing page with stat cards, recent analyses,
 * quick search, and summary views of latest intelligence.
 */

import { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { motion } from 'framer-motion'
import {
  Building2,
  Radio,
  FileBarChart,
  Lightbulb,
  Search,
  ArrowRight,
  Clock,
  Zap,
  TrendingUp,
  Activity,
} from 'lucide-react'

import Header from '../components/Header'
import StatCard from '../components/StatCard'
import EmptyState from '../components/EmptyState'
import SWOTCard from '../components/SWOTCard'
import CompetitorOverview from '../components/CompetitorOverview'
import SignalFeed from '../components/SignalFeed'
import RecommendationList from '../components/RecommendationList'
import { getHistory, getCachedReport } from '../services/api'

export default function Dashboard() {
  const navigate = useNavigate()
  const [history, setHistory] = useState([])
  const [latestData, setLatestData] = useState(null)
  const [loading, setLoading] = useState(true)
  const [quickSearch, setQuickSearch] = useState('')

  // Load history and latest data on mount
  useEffect(() => {
    const loadData = async () => {
      try {
        const historyRes = await getHistory()
        const historyItems = historyRes.history || []
        setHistory(historyItems)

        // Load the latest company data if available
        if (historyItems.length > 0) {
          try {
            const latest = await getCachedReport(historyItems[0].company_name)
            setLatestData(latest)
          } catch {
            // No cached data for latest company — that's fine
          }
        }
      } catch {
        // Backend might be offline — show empty state
      } finally {
        setLoading(false)
      }
    }
    loadData()
  }, [])

  // Quick search submit
  const handleQuickSearch = (e) => {
    e.preventDefault()
    if (quickSearch.trim()) {
      navigate(`/search?q=${encodeURIComponent(quickSearch.trim())}`)
    }
  }

  // Compute stat values from loaded data
  const stats = {
    companies: history.length,
    signals: latestData?.analysis?.competitive_signals?.length || 0,
    reports: Object.keys(latestData?.report || {}).length > 0 ? 1 : 0,
    recommendations:
      (latestData?.recommendations?.strategic_recommendations?.length || 0) +
      (latestData?.recommendations?.sales_recommendations?.length || 0) +
      (latestData?.recommendations?.gtm_actions?.length || 0),
  }

  return (
    <div className="min-h-screen">
      <Header
        title="Dashboard"
        subtitle="AI-powered competitive intelligence at a glance"
      />

      <main className="p-6 lg:p-8 space-y-8">
        {/* ---- Quick Search Bar ---- */}
        <motion.div
          initial={{ opacity: 0, y: -10 }}
          animate={{ opacity: 1, y: 0 }}
          className="glass-card p-6"
        >
          <div className="flex items-center gap-4 mb-4">
            <div className="p-2 rounded-lg bg-accent-500/15">
              <Zap className="w-5 h-5 text-accent-400" />
            </div>
            <div>
              <h2 className="text-lg font-bold text-white">Quick Intelligence Search</h2>
              <p className="text-sm text-dark-300">
                Enter a company name to generate instant competitive intelligence
              </p>
            </div>
          </div>
          <form onSubmit={handleQuickSearch} className="flex gap-3">
            <div className="relative flex-1">
              <Search className="absolute left-4 top-1/2 -translate-y-1/2 w-4 h-4 text-dark-400" />
              <input
                type="text"
                value={quickSearch}
                onChange={(e) => setQuickSearch(e.target.value)}
                placeholder="e.g., OpenAI, Stripe, Notion, Figma..."
                className="input-field pl-11"
                id="dashboard-quick-search"
              />
            </div>
            <button type="submit" className="btn-accent flex items-center gap-2" disabled={!quickSearch.trim()}>
              <span>Analyze</span>
              <ArrowRight className="w-4 h-4" />
            </button>
          </form>
        </motion.div>

        {/* ---- Stat Cards ---- */}
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          <StatCard
            icon={Building2}
            label="Companies Tracked"
            value={stats.companies}
            color="blue"
            delay={0}
          />
          <StatCard
            icon={Radio}
            label="Signals Detected"
            value={stats.signals}
            color="purple"
            delay={0.1}
          />
          <StatCard
            icon={FileBarChart}
            label="Reports Generated"
            value={stats.reports}
            color="green"
            delay={0.2}
          />
          <StatCard
            icon={Lightbulb}
            label="Recommendations"
            value={stats.recommendations}
            color="amber"
            delay={0.3}
          />
        </div>

        {/* ---- Main Content ---- */}
        {!loading && !latestData && history.length === 0 ? (
          <EmptyState
            title="Welcome to WebPulse Intelligence"
            description="Your AI-powered competitive intelligence platform is ready. Search for any company to generate SWOT analysis, competitive signals, strategic recommendations, and sales battlecards."
            actionLabel="Search a Competitor"
            actionTo="/search"
          />
        ) : (
          <>
            {/* Recent History */}
            {history.length > 0 && (
              <motion.div
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: 0.2 }}
                className="glass-card p-6"
              >
                <div className="flex items-center justify-between mb-4">
                  <div className="flex items-center gap-2">
                    <Clock className="w-4 h-4 text-dark-300" />
                    <h3 className="text-sm font-semibold text-white">Recent Analyses</h3>
                  </div>
                  <button
                    onClick={() => navigate('/search')}
                    className="text-xs text-accent-400 hover:text-accent-300 transition-colors flex items-center gap-1"
                  >
                    View all <ArrowRight className="w-3 h-3" />
                  </button>
                </div>

                <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-3">
                  {history.slice(0, 8).map((item, idx) => (
                    <motion.button
                      key={idx}
                      initial={{ opacity: 0, scale: 0.95 }}
                      animate={{ opacity: 1, scale: 1 }}
                      transition={{ delay: 0.3 + idx * 0.05 }}
                      onClick={() => navigate(`/search?q=${encodeURIComponent(item.company_name)}`)}
                      className="flex items-center gap-3 p-3 rounded-lg bg-white/[0.02] border border-white/[0.04] hover:bg-white/[0.05] hover:border-accent-500/20 transition-all text-left group"
                    >
                      <div className="w-9 h-9 rounded-lg bg-gradient-to-br from-accent-500/30 to-neon-purple/30 flex items-center justify-center text-sm font-bold text-white flex-shrink-0">
                        {item.company_name?.charAt(0) || '?'}
                      </div>
                      <div className="min-w-0">
                        <p className="text-sm font-medium text-white truncate group-hover:text-accent-400 transition-colors">
                          {item.company_name}
                        </p>
                        <p className="text-[10px] text-dark-400 truncate">{item.industry || 'Analyzing...'}</p>
                      </div>
                    </motion.button>
                  ))}
                </div>
              </motion.div>
            )}

            {/* Latest Intelligence Data */}
            {latestData && (
              <div className="grid grid-cols-1 xl:grid-cols-2 gap-6">
                {/* Competitor Overview */}
                {latestData.research && (
                  <div>
                    <h3 className="text-sm font-semibold text-dark-300 uppercase tracking-widest mb-3 flex items-center gap-2">
                      <Building2 className="w-3.5 h-3.5" /> Latest Company Profile
                    </h3>
                    <CompetitorOverview profile={latestData.research} />
                  </div>
                )}

                {/* SWOT Analysis */}
                {latestData.analysis?.swot && (
                  <div>
                    <h3 className="text-sm font-semibold text-dark-300 uppercase tracking-widest mb-3 flex items-center gap-2">
                      <Activity className="w-3.5 h-3.5" /> SWOT Analysis
                    </h3>
                    <SWOTCard swot={latestData.analysis.swot} />
                  </div>
                )}

                {/* Competitive Signals */}
                {latestData.analysis?.competitive_signals?.length > 0 && (
                  <div>
                    <SignalFeed signals={latestData.analysis.competitive_signals.slice(0, 4)} />
                  </div>
                )}

                {/* Recommendations */}
                {latestData.recommendations?.strategic_recommendations?.length > 0 && (
                  <div>
                    <RecommendationList
                      recommendations={latestData.recommendations.strategic_recommendations.slice(0, 3)}
                      title="Top Strategic Recommendations"
                      icon={TrendingUp}
                    />
                  </div>
                )}
              </div>
            )}
          </>
        )}
      </main>
    </div>
  )
}
