/**
 * StatCard Component
 * ===================
 * Reusable dashboard metric card with icon, value, label,
 * trend indicator, and glassmorphism styling.
 */

import { motion } from 'framer-motion'
import { TrendingUp, TrendingDown, Minus } from 'lucide-react'

export default function StatCard({ icon: Icon, label, value, trend, trendValue, color = 'blue', delay = 0 }) {
  // Color mappings for different card accents
  const colorMap = {
    blue: {
      iconBg: 'bg-accent-500/15',
      iconColor: 'text-accent-400',
      trendUp: 'text-emerald-400',
      glow: 'shadow-glow-blue',
    },
    purple: {
      iconBg: 'bg-purple-500/15',
      iconColor: 'text-purple-400',
      trendUp: 'text-emerald-400',
      glow: 'shadow-glow-purple',
    },
    green: {
      iconBg: 'bg-emerald-500/15',
      iconColor: 'text-emerald-400',
      trendUp: 'text-emerald-400',
      glow: '',
    },
    amber: {
      iconBg: 'bg-amber-500/15',
      iconColor: 'text-amber-400',
      trendUp: 'text-emerald-400',
      glow: '',
    },
  }

  const colors = colorMap[color] || colorMap.blue

  const TrendIcon = trend === 'up' ? TrendingUp : trend === 'down' ? TrendingDown : Minus

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.4, delay }}
      className="glass-card p-5 group"
    >
      <div className="flex items-start justify-between">
        {/* Icon */}
        <div className={`p-2.5 rounded-lg ${colors.iconBg}`}>
          <Icon className={`w-5 h-5 ${colors.iconColor}`} />
        </div>

        {/* Trend */}
        {trend && (
          <div
            className={`flex items-center gap-1 text-xs font-medium ${
              trend === 'up' ? 'text-emerald-400' : trend === 'down' ? 'text-rose-400' : 'text-dark-300'
            }`}
          >
            <TrendIcon className="w-3.5 h-3.5" />
            {trendValue && <span>{trendValue}</span>}
          </div>
        )}
      </div>

      {/* Value & Label */}
      <div className="mt-4">
        <p className="text-2xl font-bold text-white tracking-tight">{value}</p>
        <p className="text-sm text-dark-300 mt-1">{label}</p>
      </div>
    </motion.div>
  )
}
