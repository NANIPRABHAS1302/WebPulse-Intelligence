/**
 * SignalFeed Component
 * =====================
 * Competitive signals feed with type badges, impact indicators,
 * and recommended actions.
 */

import { motion } from 'framer-motion'
import { Radio, AlertCircle, ArrowRight } from 'lucide-react'

// Impact level styling
const impactStyles = {
  critical: { bg: 'bg-rose-500/15', text: 'text-rose-400', label: 'Critical' },
  high:     { bg: 'bg-amber-500/15', text: 'text-amber-400', label: 'High' },
  medium:   { bg: 'bg-accent-500/15', text: 'text-accent-400', label: 'Medium' },
  low:      { bg: 'bg-dark-500/30', text: 'text-dark-200', label: 'Low' },
}

// Signal type styling
const typeStyles = {
  pricing:     'badge-green',
  product:     'badge-blue',
  hiring:      'badge-purple',
  partnership: 'badge-amber',
  expansion:   'badge-blue',
  regulatory:  'badge-rose',
  technology:  'badge-purple',
}

export default function SignalFeed({ signals }) {
  if (!signals || signals.length === 0) return null

  return (
    <div className="space-y-3">
      <div className="flex items-center gap-2 mb-1">
        <Radio className="w-4 h-4 text-accent-400" />
        <h3 className="text-sm font-semibold text-white">Competitive Signals</h3>
        <span className="badge-blue ml-1">{signals.length}</span>
      </div>

      <div className="space-y-2">
        {signals.map((signal, idx) => {
          const impact = impactStyles[signal.impact] || impactStyles.medium
          const typeBadge = typeStyles[signal.signal_type] || 'badge-blue'

          return (
            <motion.div
              key={idx}
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: idx * 0.05 }}
              className="glass-card p-4"
            >
              <div className="flex items-start gap-3">
                {/* Impact indicator */}
                <div className={`p-1.5 rounded-lg ${impact.bg} flex-shrink-0 mt-0.5`}>
                  <AlertCircle className={`w-4 h-4 ${impact.text}`} />
                </div>

                <div className="flex-1 min-w-0">
                  {/* Title & badges */}
                  <div className="flex items-center gap-2 flex-wrap mb-1.5">
                    <h4 className="text-sm font-semibold text-white">{signal.title}</h4>
                    <span className={typeBadge}>{signal.signal_type}</span>
                    <span className={`text-xs font-medium px-2 py-0.5 rounded-full ${impact.bg} ${impact.text}`}>
                      {impact.label}
                    </span>
                  </div>

                  {/* Description */}
                  <p className="text-sm text-dark-200 leading-relaxed">{signal.description}</p>

                  {/* Source & recommended action */}
                  <div className="mt-2.5 space-y-1.5">
                    {signal.source && (
                      <p className="text-xs text-dark-400">
                        Source: {signal.source}
                      </p>
                    )}
                    {signal.recommended_action && (
                      <div className="flex items-start gap-1.5 text-xs text-accent-400">
                        <ArrowRight className="w-3 h-3 mt-0.5 flex-shrink-0" />
                        <span>{signal.recommended_action}</span>
                      </div>
                    )}
                  </div>
                </div>
              </div>
            </motion.div>
          )
        })}
      </div>
    </div>
  )
}
