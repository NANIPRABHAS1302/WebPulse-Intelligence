/**
 * LoadingState Component
 * =======================
 * Animated loading state with pipeline step progress indicator,
 * pulse animations, and skeleton elements.
 */

import { motion } from 'framer-motion'
import { Loader2, Check } from 'lucide-react'

/**
 * Pipeline step progress indicator.
 *
 * @param {object} props
 * @param {Array<{label: string, status: 'pending'|'active'|'done'}>} props.steps
 * @param {string} props.message - Optional custom message
 */
export default function LoadingState({ steps, message }) {
  // Default steps if none provided
  const defaultSteps = [
    { label: 'Searching web data', status: 'pending' },
    { label: 'Analyzing competitor', status: 'pending' },
    { label: 'Generating insights', status: 'pending' },
    { label: 'Building report', status: 'pending' },
  ]

  const displaySteps = steps || defaultSteps

  return (
    <motion.div
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      className="flex flex-col items-center justify-center py-16 space-y-8"
    >
      {/* Main spinner */}
      <div className="relative">
        <div className="w-16 h-16 rounded-full border-2 border-dark-700 border-t-accent-500 animate-spin" />
        <div className="absolute inset-0 flex items-center justify-center">
          <div className="w-8 h-8 rounded-full bg-accent-500/20 animate-pulse-slow" />
        </div>
      </div>

      {/* Message */}
      <div className="text-center space-y-2">
        <h3 className="text-lg font-semibold text-white">
          {message || 'Processing intelligence pipeline...'}
        </h3>
        <p className="text-sm text-dark-300 max-w-md">
          Our AI agents are analyzing web data and generating actionable insights.
          This may take up to 60 seconds.
        </p>
      </div>

      {/* Step progress */}
      <div className="w-full max-w-sm space-y-3">
        {displaySteps.map((step, idx) => (
          <motion.div
            key={idx}
            initial={{ opacity: 0, x: -10 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ delay: idx * 0.15 }}
            className="flex items-center gap-3"
          >
            {/* Step icon */}
            <div className="flex-shrink-0">
              {step.status === 'done' ? (
                <div className="w-6 h-6 rounded-full bg-emerald-500/20 flex items-center justify-center">
                  <Check className="w-3.5 h-3.5 text-emerald-400" />
                </div>
              ) : step.status === 'active' ? (
                <div className="w-6 h-6 rounded-full bg-accent-500/20 flex items-center justify-center">
                  <Loader2 className="w-3.5 h-3.5 text-accent-400 animate-spin" />
                </div>
              ) : (
                <div className="w-6 h-6 rounded-full bg-dark-700/50 border border-dark-600" />
              )}
            </div>

            {/* Step label */}
            <span
              className={`text-sm font-medium ${
                step.status === 'done'
                  ? 'text-emerald-400'
                  : step.status === 'active'
                  ? 'text-white'
                  : 'text-dark-400'
              }`}
            >
              {step.label}
            </span>

            {/* Connector line */}
            {step.status === 'active' && (
              <div className="flex-1">
                <div className="h-0.5 bg-dark-700 rounded-full overflow-hidden">
                  <motion.div
                    className="h-full bg-accent-500 rounded-full"
                    initial={{ width: '0%' }}
                    animate={{ width: '80%' }}
                    transition={{ duration: 10, ease: 'linear' }}
                  />
                </div>
              </div>
            )}
          </motion.div>
        ))}
      </div>
    </motion.div>
  )
}
