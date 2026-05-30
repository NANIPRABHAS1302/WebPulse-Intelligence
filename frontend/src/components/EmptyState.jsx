/**
 * EmptyState Component
 * =====================
 * Displayed when no data is loaded — provides a CTA to start searching.
 */

import { motion } from 'framer-motion'
import { Search, Zap, ArrowRight } from 'lucide-react'
import { useNavigate } from 'react-router-dom'

export default function EmptyState({ title, description, actionLabel, actionTo }) {
  const navigate = useNavigate()

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.5 }}
      className="flex flex-col items-center justify-center py-20 text-center"
    >
      {/* Animated icon */}
      <div className="relative mb-6">
        <div className="w-20 h-20 rounded-2xl bg-accent-500/10 border border-accent-500/20 flex items-center justify-center animate-float">
          <Search className="w-10 h-10 text-accent-400" />
        </div>
        <div className="absolute -bottom-1 -right-1 w-8 h-8 rounded-lg bg-neon-purple/20 border border-neon-purple/30 flex items-center justify-center">
          <Zap className="w-4 h-4 text-neon-purple" />
        </div>
      </div>

      {/* Text */}
      <h3 className="text-xl font-bold text-white mb-2">
        {title || 'No intelligence data yet'}
      </h3>
      <p className="text-sm text-dark-300 max-w-md mb-6 leading-relaxed">
        {description ||
          'Start by searching for a competitor to generate AI-powered intelligence, SWOT analysis, and actionable recommendations.'}
      </p>

      {/* CTA Button */}
      {actionTo && (
        <button
          onClick={() => navigate(actionTo)}
          className="btn-accent flex items-center gap-2"
        >
          <span>{actionLabel || 'Search Competitor'}</span>
          <ArrowRight className="w-4 h-4" />
        </button>
      )}
    </motion.div>
  )
}
