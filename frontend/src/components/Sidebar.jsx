import { BookOpen, Moon, Sun, LogOut, FileText, CheckCircle2, XCircle, Loader2 } from 'lucide-react'
import FileUpload from './FileUpload'
import { setToken } from '../services/api'
import { useNavigate } from 'react-router-dom'

const STATUS_ICON = {
  ready: <CheckCircle2 size={14} className="text-emerald-500" />,
  processing: <Loader2 size={14} className="text-highlight-500 animate-spin" />,
  failed: <XCircle size={14} className="text-red-500" />,
}

export default function Sidebar({
  documents,
  selectedIds,
  onToggleSelect,
  onUpload,
  uploading,
  darkMode,
  onToggleDark,
  userName,
}) {
  const navigate = useNavigate()

  function handleLogout() {
    setToken(null)
    navigate('/login')
  }

  return (
    <aside className="w-72 flex-shrink-0 h-screen bg-ink-950 dark:bg-ink-950 border-r border-ink-700 flex flex-col">
      <div className="p-4 border-b border-ink-700 flex items-center gap-2">
        <BookOpen className="text-highlight-500" size={22} strokeWidth={2.5} />
        <span className="font-display text-lg font-semibold text-paper-50">StudyMate AI</span>
      </div>

      <div className="p-4 border-b border-ink-700">
        <FileUpload onUpload={onUpload} uploading={uploading} />
      </div>

      <div className="flex-1 overflow-y-auto scroll-thin px-3 py-3">
        <p className="text-xs font-medium text-paper-200/50 uppercase tracking-wide px-1 mb-2">
          Your documents
        </p>
        {documents.length === 0 && (
          <p className="text-sm text-paper-200/40 px-1 py-4 text-center">
            No documents yet. Upload your first set of notes to start asking questions.
          </p>
        )}
        <div className="space-y-1">
          {documents.map((doc) => {
            const selected = selectedIds.includes(doc.id)
            return (
              <button
                key={doc.id}
                onClick={() => onToggleSelect(doc.id)}
                disabled={doc.status !== 'ready'}
                className={`w-full flex items-center gap-2 rounded-lg px-2.5 py-2 text-left text-sm transition ${
                  selected
                    ? 'bg-highlight-500/15 text-highlight-400 border border-highlight-500/40'
                    : 'text-paper-100 hover:bg-ink-800 border border-transparent'
                } disabled:opacity-50 disabled:cursor-not-allowed`}
              >
                <FileText size={15} className="flex-shrink-0" />
                <span className="truncate flex-1">{doc.filename}</span>
                {STATUS_ICON[doc.status]}
              </button>
            )
          })}
        </div>
        {selectedIds.length > 0 && (
          <p className="text-xs text-paper-200/50 px-1 mt-3">
            Asking within {selectedIds.length} selected document{selectedIds.length > 1 ? 's' : ''}. Tap again to deselect.
          </p>
        )}
      </div>

      <div className="p-3 border-t border-ink-700 flex items-center justify-between">
        <span className="text-sm text-paper-200/70 truncate">{userName}</span>
        <div className="flex items-center gap-1">
          <button
            onClick={onToggleDark}
            aria-label="Toggle dark mode"
            className="p-2 rounded-lg text-paper-200/70 hover:bg-ink-800 transition"
          >
            {darkMode ? <Sun size={16} /> : <Moon size={16} />}
          </button>
          <button
            onClick={handleLogout}
            aria-label="Log out"
            className="p-2 rounded-lg text-paper-200/70 hover:bg-ink-800 transition"
          >
            <LogOut size={16} />
          </button>
        </div>
      </div>
    </aside>
  )
}
