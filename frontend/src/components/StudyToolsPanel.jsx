import { useState } from 'react'
import { FileDown, HelpCircle, Layers, Loader2 } from 'lucide-react'
import { api } from '../services/api'

const TOOLS = [
  { key: 'summarize', label: 'Summarize', icon: FileDown },
  { key: 'quiz', label: 'Generate quiz', icon: HelpCircle },
  { key: 'flashcards', label: 'Flashcards', icon: Layers },
]

export default function StudyToolsPanel({ selectedIds }) {
  const [activeTool, setActiveTool] = useState(null)
  const [loading, setLoading] = useState(false)
  const [output, setOutput] = useState('')
  const [error, setError] = useState('')

  async function runTool(key) {
    if (selectedIds.length === 0) {
      setError('Select at least one document from the sidebar first.')
      return
    }
    setActiveTool(key)
    setLoading(true)
    setError('')
    setOutput('')
    try {
      let result
      if (key === 'summarize') result = await api.summarize(selectedIds, '')
      else if (key === 'quiz') result = await api.generateQuiz(selectedIds, '', 10)
      else result = await api.generateFlashcards(selectedIds, '', 10)
      setOutput(result.content)
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="border-t border-paper-200 dark:border-ink-700 bg-paper-50 dark:bg-ink-900">
      <div className="flex gap-2 px-4 py-3">
        {TOOLS.map(({ key, label, icon: Icon }) => (
          <button
            key={key}
            onClick={() => runTool(key)}
            className={`flex items-center gap-1.5 rounded-lg px-3 py-1.5 text-xs font-medium transition ${
              activeTool === key
                ? 'bg-highlight-500 text-ink-950'
                : 'bg-white dark:bg-ink-800 text-ink-700 dark:text-paper-200 border border-paper-200 dark:border-ink-600 hover:border-highlight-500/50'
            }`}
          >
            <Icon size={13} />
            {label}
          </button>
        ))}
      </div>

      {(loading || output || error) && (
        <div className="px-4 pb-4 max-h-56 overflow-y-auto scroll-thin">
          {loading && (
            <div className="flex items-center gap-2 text-sm text-ink-600 dark:text-paper-200/60">
              <Loader2 size={14} className="animate-spin" /> Generating…
            </div>
          )}
          {error && <p className="text-sm text-red-600 dark:text-red-400">{error}</p>}
          {output && (
            <pre className="text-sm text-ink-800 dark:text-paper-100 whitespace-pre-wrap font-sans bg-white dark:bg-ink-800 border border-paper-200 dark:border-ink-700 rounded-lg p-3">
              {output}
            </pre>
          )}
        </div>
      )}
    </div>
  )
}
