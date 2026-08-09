import { useEffect, useRef, useState } from 'react'
import { Send, Loader2 } from 'lucide-react'
import Sidebar from '../components/Sidebar'
import MessageBubble from '../components/MessageBubble'
import StudyToolsPanel from '../components/StudyToolsPanel'
import { api } from '../services/api'

const DIFFICULTIES = ['beginner', 'intermediate', 'advanced']

export default function Chat() {
  const [documents, setDocuments] = useState([])
  const [selectedIds, setSelectedIds] = useState([])
  const [messages, setMessages] = useState([])
  const [input, setInput] = useState('')
  const [asking, setAsking] = useState(false)
  const [uploading, setUploading] = useState(false)
  const [difficulty, setDifficulty] = useState('intermediate')
  const [userName, setUserName] = useState('')
  const [darkMode, setDarkMode] = useState(true)
  const bottomRef = useRef(null)

  useEffect(() => {
    document.documentElement.classList.toggle('dark', darkMode)
  }, [darkMode])

  useEffect(() => {
    api.me().then((u) => setUserName(u.name)).catch(() => {})
    refreshDocuments()
  }, [])

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  async function refreshDocuments() {
    try {
      const docs = await api.listDocuments()
      setDocuments(docs)
    } catch {
      // Non-fatal — sidebar just shows empty until the user retries.
    }
  }

  function toggleSelect(id) {
    setSelectedIds((prev) => (prev.includes(id) ? prev.filter((x) => x !== id) : [...prev, id]))
  }

  async function handleUpload(file) {
    setUploading(true)
    try {
      await api.uploadDocument(file)
      await refreshDocuments()
    } catch (err) {
      setMessages((prev) => [
        ...prev,
        { role: 'assistant', content: `Couldn't process "${file.name}": ${err.message}` },
      ])
    } finally {
      setUploading(false)
    }
  }

  async function handleAsk(e) {
    e.preventDefault()
    const question = input.trim()
    if (!question || asking) return

    setMessages((prev) => [...prev, { role: 'user', content: question }])
    setInput('')
    setAsking(true)

    try {
      const result = await api.askQuestion(
        question,
        selectedIds.length > 0 ? selectedIds : null,
        difficulty
      )
      setMessages((prev) => [
        ...prev,
        { role: 'assistant', content: result.answer, sources: result.sources },
      ])
    } catch (err) {
      setMessages((prev) => [...prev, { role: 'assistant', content: `Error: ${err.message}` }])
    } finally {
      setAsking(false)
    }
  }

  return (
    <div className="flex h-screen bg-paper-100 dark:bg-ink-950">
      <Sidebar
        documents={documents}
        selectedIds={selectedIds}
        onToggleSelect={toggleSelect}
        onUpload={handleUpload}
        uploading={uploading}
        darkMode={darkMode}
        onToggleDark={() => setDarkMode((d) => !d)}
        userName={userName}
      />

      <div className="flex-1 flex flex-col">
        <header className="flex items-center justify-between px-6 py-3 border-b border-paper-200 dark:border-ink-700 bg-white dark:bg-ink-900">
          <div>
            <h1 className="font-display text-lg font-semibold text-ink-900 dark:text-paper-50">
              Ask your notes
            </h1>
            <p className="text-xs text-ink-600 dark:text-paper-200/60">
              {selectedIds.length > 0
                ? `Answering from ${selectedIds.length} selected document${selectedIds.length > 1 ? 's' : ''}`
                : 'Answering from all your uploaded documents'}
            </p>
          </div>
          <div className="flex items-center gap-1 bg-paper-100 dark:bg-ink-800 rounded-lg p-1">
            {DIFFICULTIES.map((d) => (
              <button
                key={d}
                onClick={() => setDifficulty(d)}
                className={`px-2.5 py-1 rounded-md text-xs font-medium capitalize transition ${
                  difficulty === d
                    ? 'bg-highlight-500 text-ink-950'
                    : 'text-ink-600 dark:text-paper-200/60 hover:text-ink-900 dark:hover:text-paper-50'
                }`}
              >
                {d}
              </button>
            ))}
          </div>
        </header>

        <div className="flex-1 overflow-y-auto scroll-thin px-6 py-6 space-y-4">
          {messages.length === 0 && (
            <div className="h-full flex items-center justify-center">
              <p className="text-sm text-ink-600 dark:text-paper-200/50 text-center max-w-sm">
                Upload a document from the sidebar, then ask anything — every answer comes
                with a citation pointing back to the exact page it came from.
              </p>
            </div>
          )}
          {messages.map((m, i) => (
            <MessageBubble key={i} role={m.role} content={m.content} sources={m.sources} />
          ))}
          {asking && (
            <div className="flex items-center gap-2 text-sm text-ink-600 dark:text-paper-200/60 pl-11">
              <Loader2 size={14} className="animate-spin" /> Thinking…
            </div>
          )}
          <div ref={bottomRef} />
        </div>

        <StudyToolsPanel selectedIds={selectedIds} />

        <form
          onSubmit={handleAsk}
          className="flex items-center gap-2 px-6 py-4 border-t border-paper-200 dark:border-ink-700 bg-white dark:bg-ink-900"
        >
          <input
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder="Ask a question about your notes…"
            className="flex-1 rounded-full border border-paper-200 dark:border-ink-600 bg-paper-50 dark:bg-ink-800 px-4 py-2.5 text-sm text-ink-900 dark:text-paper-50 focus:ring-2 focus:ring-highlight-500 focus:border-highlight-500 outline-none"
          />
          <button
            type="submit"
            disabled={asking || !input.trim()}
            aria-label="Send question"
            className="flex-shrink-0 w-10 h-10 rounded-full bg-highlight-500 text-ink-950 flex items-center justify-center hover:opacity-90 transition disabled:opacity-40"
          >
            <Send size={16} />
          </button>
        </form>
      </div>
    </div>
  )
}
