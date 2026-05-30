/**
 * CompetitorOverview Component
 * =============================
 * Displays a rich company profile card with all research data.
 */

import { motion } from 'framer-motion'
import {
  Building2,
  Globe,
  Users,
  Calendar,
  MapPin,
  Package,
  Target,
  TrendingUp,
  Sparkles,
  DollarSign,
} from 'lucide-react'

export default function CompetitorOverview({ profile }) {
  if (!profile) return null

  // Info items for the metadata grid
  const infoItems = [
    { icon: Building2, label: 'Industry', value: profile.industry },
    { icon: Calendar, label: 'Founded', value: profile.founded },
    { icon: MapPin, label: 'Headquarters', value: profile.headquarters },
    { icon: Users, label: 'Employees', value: profile.employee_count },
    { icon: TrendingUp, label: 'Funding', value: profile.funding_stage },
    { icon: DollarSign, label: 'Revenue', value: profile.revenue_estimate },
  ].filter((item) => item.value && item.value !== 'Unknown')

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.4 }}
      className="glass-card p-6 space-y-6"
    >
      {/* Company Header */}
      <div className="flex items-start gap-4">
        <div className="w-14 h-14 rounded-xl bg-gradient-to-br from-accent-500 to-neon-purple flex items-center justify-center text-xl font-bold text-white shadow-glow-blue flex-shrink-0">
          {profile.company_name?.charAt(0) || '?'}
        </div>
        <div className="flex-1 min-w-0">
          <h2 className="text-xl font-bold text-white truncate">
            {profile.company_name}
          </h2>
          {profile.website && (
            <a
              href={profile.website}
              target="_blank"
              rel="noopener noreferrer"
              className="flex items-center gap-1.5 text-sm text-accent-400 hover:text-accent-300 mt-1 transition-colors"
            >
              <Globe className="w-3.5 h-3.5" />
              <span className="truncate">{profile.website}</span>
            </a>
          )}
          {profile.industry && (
            <span className="inline-block mt-2 badge-blue">{profile.industry}</span>
          )}
        </div>
      </div>

      {/* Overview */}
      {profile.overview && (
        <div>
          <h3 className="text-xs font-semibold text-dark-300 uppercase tracking-widest mb-2">
            Overview
          </h3>
          <p className="text-sm text-dark-100 leading-relaxed">{profile.overview}</p>
        </div>
      )}

      {/* Metadata Grid */}
      {infoItems.length > 0 && (
        <div className="grid grid-cols-2 md:grid-cols-3 gap-3">
          {infoItems.map((item, i) => (
            <div
              key={i}
              className="flex items-center gap-2.5 p-3 rounded-lg bg-white/[0.02] border border-white/[0.04]"
            >
              <item.icon className="w-4 h-4 text-dark-300 flex-shrink-0" />
              <div className="min-w-0">
                <p className="text-[10px] text-dark-400 uppercase tracking-wider">{item.label}</p>
                <p className="text-sm text-white font-medium truncate">{item.value}</p>
              </div>
            </div>
          ))}
        </div>
      )}

      {/* Market Position */}
      {profile.market_position && (
        <div>
          <h3 className="text-xs font-semibold text-dark-300 uppercase tracking-widest mb-2">
            Market Position
          </h3>
          <p className="text-sm text-dark-100 leading-relaxed">{profile.market_position}</p>
        </div>
      )}

      {/* Products */}
      {profile.main_products?.length > 0 && (
        <div>
          <h3 className="text-xs font-semibold text-dark-300 uppercase tracking-widest mb-2 flex items-center gap-1.5">
            <Package className="w-3.5 h-3.5" /> Products & Services
          </h3>
          <div className="flex flex-wrap gap-2">
            {profile.main_products.map((product, i) => (
              <span key={i} className="badge-purple">{product}</span>
            ))}
          </div>
        </div>
      )}

      {/* Target Customers */}
      {profile.target_customers?.length > 0 && (
        <div>
          <h3 className="text-xs font-semibold text-dark-300 uppercase tracking-widest mb-2 flex items-center gap-1.5">
            <Target className="w-3.5 h-3.5" /> Target Customers
          </h3>
          <div className="flex flex-wrap gap-2">
            {profile.target_customers.map((customer, i) => (
              <span key={i} className="badge-blue">{customer}</span>
            ))}
          </div>
        </div>
      )}

      {/* Key Differentiators */}
      {profile.key_differentiators?.length > 0 && (
        <div>
          <h3 className="text-xs font-semibold text-dark-300 uppercase tracking-widest mb-2 flex items-center gap-1.5">
            <Sparkles className="w-3.5 h-3.5" /> Key Differentiators
          </h3>
          <ul className="space-y-1.5">
            {profile.key_differentiators.map((diff, i) => (
              <li key={i} className="flex items-start gap-2 text-sm text-dark-100">
                <span className="w-1.5 h-1.5 rounded-full bg-accent-400 mt-1.5 flex-shrink-0" />
                <span>{diff}</span>
              </li>
            ))}
          </ul>
        </div>
      )}

      {/* Recent Activities */}
      {profile.recent_activities?.length > 0 && (
        <div>
          <h3 className="text-xs font-semibold text-dark-300 uppercase tracking-widest mb-2">
            Recent Activities
          </h3>
          <ul className="space-y-1.5">
            {profile.recent_activities.map((activity, i) => (
              <li key={i} className="flex items-start gap-2 text-sm text-dark-100">
                <span className="w-1.5 h-1.5 rounded-full bg-neon-green mt-1.5 flex-shrink-0" />
                <span>{activity}</span>
              </li>
            ))}
          </ul>
        </div>
      )}
    </motion.div>
  )
}
