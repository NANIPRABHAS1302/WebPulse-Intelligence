/**
 * WebPulse Intelligence — Main App Component
 * =============================================
 * Root layout with persistent sidebar and client-side routing.
 * Routes: / (Dashboard), /search (Competitor Search), /reports (Reports)
 */

import { Routes, Route } from 'react-router-dom'
import Sidebar from './components/Sidebar'
import Dashboard from './pages/Dashboard'
import CompetitorSearch from './pages/CompetitorSearch'
import Reports from './pages/Reports'

export default function App() {
  return (
    <div className="flex min-h-screen bg-dark-950 bg-grid">
      {/* Persistent Sidebar */}
      <Sidebar />

      {/* Main Content Area — offset by sidebar width */}
      <div className="flex-1 ml-[260px] min-h-screen">
        <Routes>
          <Route path="/" element={<Dashboard />} />
          <Route path="/search" element={<CompetitorSearch />} />
          <Route path="/reports" element={<Reports />} />
        </Routes>
      </div>
    </div>
  )
}
