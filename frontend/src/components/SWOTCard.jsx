/**
 * SWOTCard Component
 * ===================
 * 4-quadrant SWOT analysis display with color-coded sections,
 * animated entrance, and expandable items.
 */

import { motion } from 'framer-motion'
import { Shield, AlertTriangle, Lightbulb, Flame } from 'lucide-react'

// SWOT quadrant configuration
const quadrants = [
  {
    key: 'strengths',
    label: 'Strengths',
    icon: Shield,
    color: 'emerald',
    bgClass: 'bg-emerald-500/10 border-emerald-500/20',
    iconClass: 'text-emerald-400',
    badgeClass: 'bg-emerald-500/15 text-emerald-400',
    dotClass: 'bg-emerald-400',
  },
  {
    key: 'weaknesses',
    label: 'Weaknesses',
    icon: AlertTriangle,
    color: 'rose',
    bgClass: 'bg-rose-500/10 border-rose-500/20',
    iconClass: 'text-rose-400',
    badgeClass: 'bg-rose-500/15 text-rose-400',
    dotClass: 'bg-rose-400',
  },
  {
    key: 'opportunities',
    label: 'Opportunities',
    icon: Lightbulb,
    color: 'blue',
    bgClass: 'bg-accent-500/10 border-accent-500/20',
    iconClass: 'text-accent-400',
    badgeClass: 'bg-accent-500/15 text-accent-400',
    dotClass: 'bg-accent-400',
  },
  {
    key: 'threats',
    label: 'Threats',
    icon: Flame,
    color: 'amber',
    bgClass: 'bg-amber-500/10 border-amber-500/20',
    iconClass: 'text-amber-400',
    badgeClass: 'bg-amber-500/15 text-amber-400',
    dotClass: 'bg-amber-400',
  },
]

export default function SWOTCard({ swot }) {
  if (!swot) return null

  return (
    <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
      {quadrants.map((q, idx) => {
        const items = swot[q.key] || []
        return (
          <motion.div
            key={q.key}
            initial={{ opacity: 0, scale: 0.95 }}
            animate={{ opacity: 1, scale: 1 }}
            transition={{ duration: 0.3, delay: idx * 0.1 }}
            className={`rounded-xl border p-5 ${q.bgClass}`}
          >
            {/* Header */}
            <div className="flex items-center gap-2.5 mb-4">
              <div className={`p-1.5 rounded-lg ${q.badgeClass}`}>
                <q.icon className={`w-4 h-4 ${q.iconClass}`} />
              </div>
              <h3 className="text-sm font-semibold text-white">{q.label}</h3>
              <span className={`ml-auto text-xs font-medium px-2 py-0.5 rounded-full ${q.badgeClass}`}>
                {items.length}
              </span>
            </div>

            {/* Items */}
            <ul className="space-y-2.5">
              {items.map((item, i) => (
                <li key={i} className="flex items-start gap-2.5 text-sm">
                  <span className={`w-1.5 h-1.5 rounded-full mt-1.5 flex-shrink-0 ${q.dotClass}`} />
                  <span className="text-dark-100 leading-relaxed">{item}</span>
                </li>
              ))}
              {items.length === 0 && (
                <li className="text-sm text-dark-400 italic">No data available</li>
              )}
            </ul>
          </motion.div>
        )
      })}
    </div>
  )
}
