/**
 * Header Component
 * =================
 * Top header bar with page title, breadcrumb, and status indicators.
 */

import { Wifi, WifiOff, Bell } from 'lucide-react'
import { useState, useEffect } from 'react'
import { healthCheck } from '../services/api'

export default function Header({ title, subtitle }) {
  const [isOnline, setIsOnline] = useState(false)

  // Check backend health on mount
  useEffect(() => {
    const checkHealth = async () => {
      try {
        await healthCheck()
        setIsOnline(true)
      } catch {
        setIsOnline(false)
      }
    }
    checkHealth()
    const interval = setInterval(checkHealth, 30000) // Check every 30s
    return () => clearInterval(interval)
  }, [])

  return (
    <header className="sticky top-0 z-40 flex items-center justify-between px-8 py-4 border-b border-white/[0.06] bg-dark-950/80 backdrop-blur-xl">
      {/* Left: Title & Subtitle */}
      <div>
        <h1 className="text-xl font-bold text-white tracking-tight">{title}</h1>
        {subtitle && (
          <p className="text-sm text-dark-300 mt-0.5">{subtitle}</p>
        )}
      </div>

      {/* Right: Status & Actions */}
      <div className="flex items-center gap-4">
        {/* Backend status indicator */}
        <div
          className={`flex items-center gap-2 px-3 py-1.5 rounded-full text-xs font-medium ${
            isOnline
              ? 'bg-emerald-500/10 text-emerald-400'
              : 'bg-rose-500/10 text-rose-400'
          }`}
        >
          {isOnline ? (
            <Wifi className="w-3.5 h-3.5" />
          ) : (
            <WifiOff className="w-3.5 h-3.5" />
          )}
          <span>{isOnline ? 'API Online' : 'API Offline'}</span>
        </div>

        {/* Notifications (placeholder) */}
        <button className="relative p-2 rounded-lg text-dark-300 hover:text-white hover:bg-white/[0.04] transition-colors">
          <Bell className="w-5 h-5" />
          <span className="absolute top-1.5 right-1.5 w-2 h-2 rounded-full bg-accent-500" />
        </button>

        {/* User avatar */}
        <div className="w-8 h-8 rounded-full bg-gradient-to-br from-accent-500 to-neon-purple flex items-center justify-center text-xs font-bold text-white">
          WP
        </div>
      </div>
    </header>
  )
}
