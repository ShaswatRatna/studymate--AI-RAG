import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { BookOpen } from 'lucide-react'
import { api, setToken } from '../services/api'

export default function Register() {
  const navigate = useNavigate()
  const [name, setName] = useState('')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  async function handleSubmit(e) {
    e.preventDefault()
    setError('')
    setLoading(true)
    try {
      const data = await api.register(name, email, password)
      setToken(data.access_token)
      navigate('/chat')
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="min-h-screen bg-paper-50 dark:bg-ink-950 flex items-center justify-center px-4">
      <div className="w-full max-w-sm">
        <div className="flex items-center gap-2 mb-8 justify-center">
          <BookOpen className="text-highlight-500" size={28} strokeWidth={2.5} />
          <span className="font-display text-2xl font-semibold text-ink-900 dark:text-paper-50">
            StudyMate AI
          </span>
        </div>

        <div className="bg-white dark:bg-ink-900 border border-paper-200 dark:border-ink-700 rounded-2xl p-8 shadow-sm">
          <h1 className="font-display text-xl font-semibold text-ink-900 dark:text-paper-50 mb-1">
            Create your account
          </h1>
          <p className="text-sm text-ink-600 dark:text-paper-200/60 mb-6">
            Upload your notes and start asking questions in minutes.
          </p>

          <form onSubmit={handleSubmit} className="space-y-4">
            <div>
              <label className="block text-sm font-medium text-ink-700 dark:text-paper-200 mb-1.5">
                Full name
              </label>
              <input
                required
                value={name}
                onChange={(e) => setName(e.target.value)}
                className="w-full rounded-lg border border-paper-200 dark:border-ink-600 bg-paper-50 dark:bg-ink-800 px-3 py-2 text-sm text-ink-900 dark:text-paper-50 focus:ring-2 focus:ring-highlight-500 focus:border-highlight-500 outline-none"
                placeholder="Aizen"
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-ink-700 dark:text-paper-200 mb-1.5">
                Email
              </label>
              <input
                type="email"
                required
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                className="w-full rounded-lg border border-paper-200 dark:border-ink-600 bg-paper-50 dark:bg-ink-800 px-3 py-2 text-sm text-ink-900 dark:text-paper-50 focus:ring-2 focus:ring-highlight-500 focus:border-highlight-500 outline-none"
                placeholder="you@college.edu"
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-ink-700 dark:text-paper-200 mb-1.5">
                Password
              </label>
              <input
                type="password"
                required
                minLength={8}
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                className="w-full rounded-lg border border-paper-200 dark:border-ink-600 bg-paper-50 dark:bg-ink-800 px-3 py-2 text-sm text-ink-900 dark:text-paper-50 focus:ring-2 focus:ring-highlight-500 focus:border-highlight-500 outline-none"
                placeholder="At least 8 characters"
              />
            </div>

            {error && (
              <p className="text-sm text-red-600 dark:text-red-400" role="alert">
                {error}
              </p>
            )}

            <button
              type="submit"
              disabled={loading}
              className="w-full rounded-lg bg-ink-900 dark:bg-highlight-500 text-white dark:text-ink-950 font-medium py-2.5 text-sm hover:opacity-90 transition disabled:opacity-50"
            >
              {loading ? 'Creating account…' : 'Create account'}
            </button>
          </form>
        </div>

        <p className="text-center text-sm text-ink-600 dark:text-paper-200/60 mt-6">
          Already have an account?{' '}
          <Link to="/login" className="text-highlight-600 dark:text-highlight-400 font-medium hover:underline">
            Sign in
          </Link>
        </p>
      </div>
    </div>
  )
}
