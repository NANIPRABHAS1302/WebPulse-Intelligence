/**
 * Sidebar Component
 * ==================
 * Persistent navigation sidebar with glassmorphism styling,
 * active state indicators, and the WebPulse Intelligence branding.
 */

import { NavLink } from 'react-router-dom'
import { motion } from 'framer-motion'
import {
  LayoutDashboard,
  Search,
  FileBarChart,
  Zap,
  Settings,
  HelpCircle,
} from 'lucide-react'

// Navigation items configuration
const navItems = [
  { to: '/', icon: LayoutDashboard, label: 'Dashboard' },
  { to: '/search', icon: Search, label: 'Competitor Search' },
  { to: '/reports', icon: FileBarChart, label: 'Reports' },
]

const bottomItems = [
  { to: '#', icon: HelpCircle, label: 'Help & Docs' },
  { to: '#', icon: Settings, label: 'Settings' },
]

export default function Sidebar() {
  return (
    <aside className="fixed left-0 top-0 bottom-0 w-[260px] z-50 flex flex-col border-r border-white/[0.06] bg-dark-950/90 backdrop-blur-xl">
      {/* ---- Logo / Branding ---- */}
      <div className="px-6 py-6 border-b border-white/[0.06]">
        <div className="flex items-center gap-3">
          <div className="w-9 h-9 rounded-lg bg-gradient-to-br from-accent-500 to-neon-blue flex items-center justify-center shadow-glow-blue">
            <Zap className="w-5 h-5 text-white" />
          </div>
          <div>
            <h1 className="text-sm font-bold text-white tracking-tight leading-none">
              WebPulse
            </h1>
            <p className="text-[10px] font-medium text-accent-400 tracking-widest uppercase mt-0.5">
              Intelligence
            </p>
          </div>
        </div>
      </div>

      {/* ---- Main Navigation ---- */}
      <nav className="flex-1 px-3 py-4 space-y-1 overflow-y-auto">
        <p className="px-3 mb-2 text-[10px] font-semibold text-dark-300 uppercase tracking-widest">
          Main Menu
        </p>
        {navItems.map((item) => (
          <NavLink
            key={item.to}
            to={item.to}
            end={item.to === '/'}
            className={({ isActive }) =>
              `group flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium transition-all duration-200 ${
                isActive
                  ? 'bg-accent-600/15 text-accent-400 shadow-sm'
                  : 'text-dark-200 hover:bg-white/[0.04] hover:text-white'
              }`
            }
          >
            {({ isActive }) => (
              <>
                {/* Active indicator bar */}
                {isActive && (
                  <motion.div
                    layoutId="sidebar-active"
                    className="absolute left-0 w-[3px] h-8 rounded-r-full bg-accent-500"
                    transition={{ type: 'spring', stiffness: 300, damping: 30 }}
                  />
                )}
                <item.icon
                  className={`w-[18px] h-[18px] flex-shrink-0 transition-colors ${
                    isActive ? 'text-accent-400' : 'text-dark-300 group-hover:text-white'
                  }`}
                />
                <span>{item.label}</span>
              </>
            )}
          </NavLink>
        ))}
      </nav>

      {/* ---- Bottom Section ---- */}
      <div className="px-3 py-4 border-t border-white/[0.06] space-y-1">
        {bottomItems.map((item) => (
          <a
            key={item.label}
            href={item.to}
            className="flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium text-dark-300 hover:bg-white/[0.04] hover:text-white transition-all duration-200"
          >
            <item.icon className="w-[18px] h-[18px] flex-shrink-0" />
            <span>{item.label}</span>
          </a>
        ))}
      </div>

      {/* ---- Version Badge ---- */}
      <div className="px-6 py-3 border-t border-white/[0.06]">
        <p className="text-[10px] text-dark-400">
          v1.0.0 · Powered by Gemini AI
        </p>
      </div>
    </aside>
  )
}
