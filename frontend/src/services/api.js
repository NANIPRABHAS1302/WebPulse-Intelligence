/**
 * WebPulse Intelligence — API Service
 * =====================================
 * Axios-based HTTP client for communicating with the FastAPI backend.
 * All API calls are centralized here for consistency.
 */

import axios from 'axios'

// Base API URL — uses Vite proxy in development, direct URL in production
const API_BASE_URL = import.meta.env.VITE_API_URL || '/api'

// Create a pre-configured Axios instance
const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 120000, // 2 minutes — AI generation can take time
  headers: {
    'Content-Type': 'application/json',
  },
})

// Response interceptor for error handling
api.interceptors.response.use(
  (response) => response,
  (error) => {
    const message =
      error.response?.data?.detail ||
      error.response?.data?.message ||
      error.message ||
      'An unexpected error occurred'

    console.error('[API Error]', message)
    return Promise.reject({ message, status: error.response?.status })
  }
)

/**
 * Search for a competitor company.
 * Triggers the full research pipeline (Bright Data → Research Agent).
 *
 * @param {string} company - Company name to search.
 * @returns {Promise<object>} CompetitorSearchResponse
 */
export const searchCompetitor = async (company) => {
  const response = await api.post('/search', { company })
  return response.data
}

/**
 * Analyze a competitor (requires prior search).
 * Runs Analysis Agent + Recommendation Agent.
 *
 * @param {string} company - Company name to analyze.
 * @returns {Promise<object>} Analysis + Recommendations
 */
export const analyzeCompetitor = async (company) => {
  const response = await api.post('/analyze', { company })
  return response.data
}

/**
 * Generate reports for a competitor (requires prior search + analyze).
 * Runs Reporting Agent for battlecard + intelligence report + executive summary.
 *
 * @param {string} company - Company name.
 * @returns {Promise<object>} ReportResponse
 */
export const generateReport = async (company) => {
  const response = await api.post('/report', { company })
  return response.data
}

/**
 * Get the list of recently analyzed companies.
 *
 * @returns {Promise<object>} History list
 */
export const getHistory = async () => {
  const response = await api.get('/reports/history')
  return response.data
}

/**
 * Get cached report data for a company.
 *
 * @param {string} company - Company name.
 * @returns {Promise<object>} Cached data
 */
export const getCachedReport = async (company) => {
  const response = await api.get(`/reports/${encodeURIComponent(company)}`)
  return response.data
}

/**
 * Health check — verify backend is running.
 *
 * @returns {Promise<object>} Health status
 */
export const healthCheck = async () => {
  const response = await api.get('/')
  return response.data
}

export default api
