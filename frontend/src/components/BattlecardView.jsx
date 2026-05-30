/**
 * BattlecardView Component
 * =========================
 * Displays a sales battlecard with formatted sections,
 * objection handling Q&A, and talking points.
 */

import { motion } from 'framer-motion'
import {
  Swords,
  ThumbsUp,
  ThumbsDown,
  Trophy,
  XCircle,
  MessageSquare,
  DollarSign,
  Users,
  Zap,
} from 'lucide-react'

export default function BattlecardView({ battlecard }) {
  if (!battlecard) return null

  const sections = [
    {
      icon: Zap,
      title: 'Elevator Pitch',
      content: battlecard.elevator_pitch,
      type: 'text',
      color: 'accent',
    },
    {
      icon: ThumbsUp,
      title: 'Their Strengths',
      content: battlecard.strengths_vs_us,
      type: 'list',
      color: 'emerald',
    },
    {
      icon: ThumbsDown,
      title: 'Their Weaknesses',
      content: battlecard.weaknesses_vs_us,
      type: 'list',
      color: 'rose',
    },
    {
      icon: Trophy,
      title: 'Win Themes',
      content: battlecard.win_themes,
      type: 'list',
      color: 'amber',
    },
    {
      icon: XCircle,
      title: 'Common Loss Reasons',
      content: battlecard.loss_reasons,
      type: 'list',
      color: 'rose',
    },
    {
      icon: Swords,
      title: 'Talking Points',
      content: battlecard.talking_points,
      type: 'list',
      color: 'purple',
    },
    {
      icon: DollarSign,
      title: 'Pricing Intelligence',
      content: battlecard.pricing_intel,
      type: 'text',
      color: 'accent',
    },
    {
      icon: Users,
      title: 'Target Personas',
      content: battlecard.target_personas,
      type: 'list',
      color: 'accent',
    },
  ]

  const colorMap = {
    accent: { dot: 'bg-accent-400', badge: 'badge-blue' },
    emerald: { dot: 'bg-emerald-400', badge: 'badge-green' },
    rose: { dot: 'bg-rose-400', badge: 'badge-rose' },
    amber: { dot: 'bg-amber-400', badge: 'badge-amber' },
    purple: { dot: 'bg-purple-400', badge: 'badge-purple' },
  }

  return (
    <div className="space-y-4">
      {/* Battlecard Title */}
      <div className="flex items-center gap-3 mb-2">
        <div className="p-2 rounded-lg bg-accent-500/15">
          <Swords className="w-5 h-5 text-accent-400" />
        </div>
        <div>
          <h3 className="text-lg font-bold text-white">Sales Battlecard</h3>
          <p className="text-xs text-dark-300">{battlecard.company_name}</p>
        </div>
      </div>

      {/* Sections Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        {sections.map((section, idx) => {
          const hasContent =
            section.type === 'list'
              ? section.content?.length > 0
              : section.content
          if (!hasContent) return null

          const colors = colorMap[section.color] || colorMap.accent

          return (
            <motion.div
              key={idx}
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: idx * 0.05 }}
              className="glass-card p-4"
            >
              <div className="flex items-center gap-2 mb-3">
                <section.icon className="w-4 h-4 text-dark-300" />
                <h4 className="text-sm font-semibold text-white">{section.title}</h4>
              </div>

              {section.type === 'text' ? (
                <p className="text-sm text-dark-100 leading-relaxed">{section.content}</p>
              ) : (
                <ul className="space-y-2">
                  {section.content.map((item, i) => (
                    <li key={i} className="flex items-start gap-2 text-sm text-dark-100">
                      <span className={`w-1.5 h-1.5 rounded-full mt-1.5 flex-shrink-0 ${colors.dot}`} />
                      <span>{item}</span>
                    </li>
                  ))}
                </ul>
              )}
            </motion.div>
          )
        })}
      </div>

      {/* Objection Handling — special section */}
      {battlecard.objection_handling?.length > 0 && (
        <motion.div
          initial={{ opacity: 0, y: 10 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.4 }}
          className="glass-card p-5"
        >
          <div className="flex items-center gap-2 mb-4">
            <MessageSquare className="w-4 h-4 text-accent-400" />
            <h4 className="text-sm font-semibold text-white">Objection Handling</h4>
            <span className="badge-blue ml-auto">{battlecard.objection_handling.length}</span>
          </div>

          <div className="space-y-4">
            {battlecard.objection_handling.map((obj, i) => (
              <div key={i} className="rounded-lg bg-white/[0.02] border border-white/[0.04] p-4 space-y-2">
                <div className="flex items-start gap-2">
                  <span className="badge-rose flex-shrink-0 mt-0.5">Objection</span>
                  <p className="text-sm text-dark-100">{obj.objection}</p>
                </div>
                <div className="flex items-start gap-2">
                  <span className="badge-green flex-shrink-0 mt-0.5">Response</span>
                  <p className="text-sm text-dark-100">{obj.response}</p>
                </div>
              </div>
            ))}
          </div>
        </motion.div>
      )}
    </div>
  )
}
