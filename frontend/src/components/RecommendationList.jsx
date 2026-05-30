/**
 * RecommendationList Component
 * ==============================
 * Displays strategic, sales, and GTM recommendations
 * with priority badges and timeline indicators.
 */

import { motion } from 'framer-motion'
import { Lightbulb, Clock, Zap, ArrowRight } from 'lucide-react'

// Priority color mapping
const priorityColors = {
  critical: 'badge-rose',
  high: 'badge-amber',
  medium: 'badge-blue',
  low: 'badge-purple',
}

function RecommendationItem({ rec, index }) {
  return (
    <motion.div
      initial={{ opacity: 0, x: -10 }}
      animate={{ opacity: 1, x: 0 }}
      transition={{ delay: index * 0.05 }}
      className="glass-card p-4 group"
    >
      <div className="flex items-start justify-between gap-3">
        <div className="flex-1 min-w-0">
          <div className="flex items-center gap-2 mb-2 flex-wrap">
            <h4 className="text-sm font-semibold text-white">{rec.title}</h4>
            <span className={priorityColors[rec.priority] || 'badge-blue'}>
              {rec.priority}
            </span>
          </div>
          <p className="text-sm text-dark-200 leading-relaxed">{rec.description}</p>
          
          <div className="flex items-center gap-4 mt-3 flex-wrap">
            {rec.timeline && (
              <div className="flex items-center gap-1.5 text-xs text-dark-300">
                <Clock className="w-3.5 h-3.5" />
                <span>{rec.timeline}</span>
              </div>
            )}
            {rec.expected_impact && (
              <div className="flex items-center gap-1.5 text-xs text-dark-300">
                <Zap className="w-3.5 h-3.5" />
                <span>{rec.expected_impact}</span>
              </div>
            )}
          </div>
        </div>
        <ArrowRight className="w-4 h-4 text-dark-400 group-hover:text-accent-400 transition-colors flex-shrink-0 mt-1" />
      </div>
    </motion.div>
  )
}

export default function RecommendationList({ recommendations, title, icon: Icon = Lightbulb }) {
  if (!recommendations || recommendations.length === 0) return null

  return (
    <div className="space-y-3">
      <div className="flex items-center gap-2">
        <Icon className="w-4 h-4 text-accent-400" />
        <h3 className="text-sm font-semibold text-white">{title}</h3>
        <span className="badge-blue ml-1">{recommendations.length}</span>
      </div>

      <div className="space-y-2">
        {recommendations.map((rec, i) => (
          <RecommendationItem key={i} rec={rec} index={i} />
        ))}
      </div>
    </div>
  )
}
