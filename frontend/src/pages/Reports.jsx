/**
 * Reports Page
 * ==============
 * Report generation and viewing page with tabbed display
 * for Battlecard, Intelligence Report, and Executive Summary.
 */

import { useState, useEffect } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import {
  FileBarChart,
  Swords,
  BookOpen,
  FileText,
  ArrowRight,
  Download,
  Clock,
  Building2,
  Check,
  AlertCircle,
} from 'lucide-react'

import Header from '../components/Header'
import LoadingState from '../components/LoadingState'
import BattlecardView from '../components/BattlecardView'
import EmptyState from '../components/EmptyState'
import { generateReport, getHistory, getCachedReport } from '../services/api'

export default function Reports() {
  const [history, setHistory] = useState([])
  const [selectedCompany, setSelectedCompany] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  const [report, setReport] = useState(null)
  const [activeTab, setActiveTab] = useState('battlecard')
  const [loadingHistory, setLoadingHistory] = useState(true)

  // Load history on mount
  useEffect(() => {
    const loadHistory = async () => {
      try {
        const res = await getHistory()
        setHistory(res.history || [])
      } catch {
        // Backend offline
      } finally {
        setLoadingHistory(false)
      }
    }
    loadHistory()
  }, [])

  // Generate report for selected company
  const handleGenerateReport = async () => {
    if (!selectedCompany.trim()) return

    setLoading(true)
    setError(null)
    setReport(null)

    try {
      const result = await generateReport(selectedCompany.trim())
      setReport(result)
    } catch (err) {
      setError(err.message || 'Failed to generate report. Make sure you have searched and analyzed this company first.')
    } finally {
      setLoading(false)
    }
  }

  // Load cached report for a company
  const handleLoadCached = async (companyName) => {
    setSelectedCompany(companyName)
    setLoading(true)
    setError(null)

    try {
      const cached = await getCachedReport(companyName)
      if (cached.report) {
        setReport(cached.report)
      } else {
        // No cached report — need to generate
        setReport(null)
        setError(null)
      }
    } catch {
      setReport(null)
    } finally {
      setLoading(false)
    }
  }

  // Report tabs
  const tabs = [
    { key: 'battlecard', label: 'Battlecard', icon: Swords },
    { key: 'report', label: 'Intelligence Report', icon: BookOpen },
    { key: 'summary', label: 'Executive Summary', icon: FileText },
  ]

  return (
    <div className="min-h-screen">
      <Header
        title="Reports"
        subtitle="Generate professional battlecards, intelligence reports, and executive summaries"
      />

      <main className="p-6 lg:p-8 space-y-6">
        {/* ---- Report Generator ---- */}
        <motion.div
          initial={{ opacity: 0, y: -10 }}
          animate={{ opacity: 1, y: 0 }}
          className="glass-card p-6"
        >
          <div className="flex items-center gap-3 mb-4">
            <div className="p-2 rounded-lg bg-accent-500/15">
              <FileBarChart className="w-5 h-5 text-accent-400" />
            </div>
            <div>
              <h2 className="text-lg font-bold text-white">Generate Report</h2>
              <p className="text-sm text-dark-300">
                Select a previously analyzed company to generate detailed reports
              </p>
            </div>
          </div>

          <div className="flex gap-3">
            <div className="relative flex-1">
              <Building2 className="absolute left-4 top-1/2 -translate-y-1/2 w-4 h-4 text-dark-400" />
              <input
                type="text"
                value={selectedCompany}
                onChange={(e) => setSelectedCompany(e.target.value)}
                placeholder="Enter company name..."
                className="input-field pl-11"
                id="report-company-input"
                list="company-suggestions"
                disabled={loading}
              />
              <datalist id="company-suggestions">
                {history.map((item, idx) => (
                  <option key={idx} value={item.company_name} />
                ))}
              </datalist>
            </div>
            <button
              onClick={handleGenerateReport}
              className="btn-accent flex items-center gap-2"
              disabled={loading || !selectedCompany.trim()}
            >
              {loading ? (
                <div className="w-5 h-5 border-2 border-white/30 border-t-white rounded-full animate-spin" />
              ) : (
                <FileBarChart className="w-4 h-4" />
              )}
              <span>{loading ? 'Generating...' : 'Generate Report'}</span>
            </button>
          </div>
        </motion.div>

        {/* ---- Previously Analyzed Companies ---- */}
        {history.length > 0 && (
          <motion.div
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.1 }}
            className="glass-card p-6"
          >
            <div className="flex items-center gap-2 mb-4">
              <Clock className="w-4 h-4 text-dark-300" />
              <h3 className="text-sm font-semibold text-white">Analyzed Companies</h3>
              <span className="badge-blue ml-1">{history.length}</span>
            </div>

            <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-4 xl:grid-cols-6 gap-2">
              {history.map((item, idx) => (
                <button
                  key={idx}
                  onClick={() => handleLoadCached(item.company_name)}
                  className={`flex items-center gap-2 p-3 rounded-lg border transition-all text-left group ${
                    selectedCompany === item.company_name
                      ? 'bg-accent-600/15 border-accent-500/30 text-accent-400'
                      : 'bg-white/[0.02] border-white/[0.04] hover:bg-white/[0.05] hover:border-accent-500/20 text-dark-200'
                  }`}
                >
                  <div className="w-7 h-7 rounded-md bg-gradient-to-br from-accent-500/30 to-neon-purple/30 flex items-center justify-center text-xs font-bold text-white flex-shrink-0">
                    {item.company_name?.charAt(0) || '?'}
                  </div>
                  <span className="text-sm font-medium truncate">{item.company_name}</span>
                </button>
              ))}
            </div>
          </motion.div>
        )}

        {/* ---- Loading State ---- */}
        {loading && (
          <LoadingState
            steps={[
              { label: 'Collecting research data...', status: 'done' },
              { label: 'Synthesizing analysis...', status: 'done' },
              { label: 'Building battlecard...', status: 'active' },
              { label: 'Writing intelligence report...', status: 'pending' },
            ]}
            message={`Generating reports for ${selectedCompany}...`}
          />
        )}

        {/* ---- Error State ---- */}
        {error && !loading && (
          <motion.div
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            className="glass-card p-6 border-rose-500/30"
          >
            <div className="flex items-start gap-3">
              <div className="p-2 rounded-lg bg-rose-500/15">
                <AlertCircle className="w-5 h-5 text-rose-400" />
              </div>
              <div>
                <h3 className="text-sm font-semibold text-rose-400 mb-1">Report Generation Error</h3>
                <p className="text-sm text-dark-200">{error}</p>
                <p className="text-xs text-dark-400 mt-2">
                  Tip: Make sure you've first searched and analyzed this company on the Competitor Search page.
                </p>
              </div>
            </div>
          </motion.div>
        )}

        {/* ---- Report Results ---- */}
        {report && !loading && (
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            className="space-y-6"
          >
            {/* Tab Navigation */}
            <div className="flex items-center justify-between flex-wrap gap-4">
              <div className="flex items-center gap-1 p-1 rounded-xl bg-dark-900/60 border border-white/[0.04]">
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
                    <span className="hidden sm:inline">{tab.label}</span>
                  </button>
                ))}
              </div>
            </div>

            {/* Tab Content */}
            <AnimatePresence mode="wait">
              {/* Battlecard Tab */}
              {activeTab === 'battlecard' && report.battlecard && (
                <motion.div
                  key="battlecard"
                  initial={{ opacity: 0, x: -10 }}
                  animate={{ opacity: 1, x: 0 }}
                  exit={{ opacity: 0, x: 10 }}
                >
                  <BattlecardView battlecard={report.battlecard} />
                </motion.div>
              )}

              {/* Intelligence Report Tab */}
              {activeTab === 'report' && report.intelligence_report && (
                <motion.div
                  key="report"
                  initial={{ opacity: 0, x: -10 }}
                  animate={{ opacity: 1, x: 0 }}
                  exit={{ opacity: 0, x: 10 }}
                  className="space-y-4"
                >
                  <div className="glass-card p-6">
                    <h2 className="text-xl font-bold text-white mb-4 flex items-center gap-3">
                      <BookOpen className="w-5 h-5 text-accent-400" />
                      {report.intelligence_report.report_title}
                    </h2>

                    {/* Report sections */}
                    {[
                      { title: 'Executive Overview', content: report.intelligence_report.executive_overview },
                      { title: 'Market Landscape', content: report.intelligence_report.market_landscape },
                      { title: 'Competitive Positioning', content: report.intelligence_report.competitive_positioning },
                      { title: 'Product Analysis', content: report.intelligence_report.product_analysis },
                      { title: 'Go-to-Market Strategy', content: report.intelligence_report.go_to_market_strategy },
                      { title: 'Financial Outlook', content: report.intelligence_report.financial_outlook },
                      { title: 'Strategic Implications', content: report.intelligence_report.strategic_implications },
                    ]
                      .filter((s) => s.content)
                      .map((section, idx) => (
                        <div key={idx} className="mb-6 last:mb-0">
                          <h3 className="text-sm font-semibold text-accent-400 uppercase tracking-wider mb-2">
                            {section.title}
                          </h3>
                          <p className="text-sm text-dark-100 leading-relaxed whitespace-pre-line">
                            {section.content}
                          </p>
                        </div>
                      ))}

                    {/* Key Takeaways */}
                    {report.intelligence_report.key_takeaways?.length > 0 && (
                      <div className="mt-6 pt-4 border-t border-white/[0.06]">
                        <h3 className="text-sm font-semibold text-accent-400 uppercase tracking-wider mb-3">
                          Key Takeaways
                        </h3>
                        <div className="grid grid-cols-1 sm:grid-cols-2 gap-2">
                          {report.intelligence_report.key_takeaways.map((takeaway, i) => (
                            <div key={i} className="flex items-start gap-2 p-3 rounded-lg bg-white/[0.02] border border-white/[0.04]">
                              <Check className="w-4 h-4 text-emerald-400 mt-0.5 flex-shrink-0" />
                              <span className="text-sm text-dark-100">{takeaway}</span>
                            </div>
                          ))}
                        </div>
                      </div>
                    )}
                  </div>
                </motion.div>
              )}

              {/* Executive Summary Tab */}
              {activeTab === 'summary' && report.executive_summary && (
                <motion.div
                  key="summary"
                  initial={{ opacity: 0, x: -10 }}
                  animate={{ opacity: 1, x: 0 }}
                  exit={{ opacity: 0, x: 10 }}
                  className="space-y-4"
                >
                  {/* One-liner */}
                  {report.executive_summary.one_liner && (
                    <div className="glass-card p-6 border-accent-500/20">
                      <p className="text-lg font-semibold text-white leading-relaxed">
                        "{report.executive_summary.one_liner}"
                      </p>
                      <div className="mt-3 flex items-center gap-2">
                        <span className={`badge-${
                          report.executive_summary.confidence_level === 'high' ? 'green' :
                          report.executive_summary.confidence_level === 'low' ? 'rose' : 'blue'
                        }`}>
                          {report.executive_summary.confidence_level} confidence
                        </span>
                      </div>
                    </div>
                  )}

                  {/* Key Findings */}
                  {report.executive_summary.key_findings?.length > 0 && (
                    <div className="glass-card p-6">
                      <h3 className="text-sm font-semibold text-white mb-4 flex items-center gap-2">
                        <FileText className="w-4 h-4 text-accent-400" /> Key Findings
                      </h3>
                      <div className="space-y-3">
                        {report.executive_summary.key_findings.map((finding, i) => (
                          <div key={i} className="flex items-start gap-3 p-3 rounded-lg bg-white/[0.02]">
                            <div className="w-6 h-6 rounded-full bg-accent-500/20 flex items-center justify-center text-xs font-bold text-accent-400 flex-shrink-0">
                              {i + 1}
                            </div>
                            <p className="text-sm text-dark-100">{finding}</p>
                          </div>
                        ))}
                      </div>
                    </div>
                  )}

                  {/* Risk & Opportunity Summaries */}
                  <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
                    {report.executive_summary.risk_summary && (
                      <div className="glass-card p-5">
                        <h3 className="text-sm font-semibold text-rose-400 mb-2 flex items-center gap-2">
                          <AlertCircle className="w-4 h-4" /> Risk Summary
                        </h3>
                        <p className="text-sm text-dark-100 leading-relaxed">
                          {report.executive_summary.risk_summary}
                        </p>
                      </div>
                    )}
                    {report.executive_summary.opportunity_summary && (
                      <div className="glass-card p-5">
                        <h3 className="text-sm font-semibold text-emerald-400 mb-2 flex items-center gap-2">
                          <Check className="w-4 h-4" /> Opportunity Summary
                        </h3>
                        <p className="text-sm text-dark-100 leading-relaxed">
                          {report.executive_summary.opportunity_summary}
                        </p>
                      </div>
                    )}
                  </div>

                  {/* Recommended Actions */}
                  {report.executive_summary.recommended_actions?.length > 0 && (
                    <div className="glass-card p-6">
                      <h3 className="text-sm font-semibold text-white mb-4 flex items-center gap-2">
                        <ArrowRight className="w-4 h-4 text-accent-400" /> Recommended Next Steps
                      </h3>
                      <div className="space-y-2">
                        {report.executive_summary.recommended_actions.map((action, i) => (
                          <div key={i} className="flex items-start gap-3 p-3 rounded-lg bg-accent-500/5 border border-accent-500/10">
                            <ArrowRight className="w-4 h-4 text-accent-400 mt-0.5 flex-shrink-0" />
                            <p className="text-sm text-dark-100">{action}</p>
                          </div>
                        ))}
                      </div>
                    </div>
                  )}
                </motion.div>
              )}
            </AnimatePresence>
          </motion.div>
        )}

        {/* ---- Empty State ---- */}
        {!report && !loading && !error && history.length === 0 && !loadingHistory && (
          <EmptyState
            title="No reports yet"
            description="Search and analyze a competitor first, then come back here to generate professional battlecards and intelligence reports."
            actionLabel="Search a Competitor"
            actionTo="/search"
          />
        )}
      </main>
    </div>
  )
}
