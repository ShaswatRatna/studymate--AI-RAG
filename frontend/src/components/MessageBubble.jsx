import { BookOpen, User } from 'lucide-react'
import SourceCitation from './SourceCitation'

export default function MessageBubble({ role, content, sources }) {
  const isUser = role === 'user'

  return (
    <div className={`flex gap-3 ${isUser ? 'justify-end' : 'justify-start'}`}>
      {!isUser && (
        <div className="flex-shrink-0 w-8 h-8 rounded-full bg-highlight-500 flex items-center justify-center">
          <BookOpen size={16} className="text-ink-950" strokeWidth={2.5} />
        </div>
      )}

      <div className={`max-w-[75%] ${isUser ? 'order-1' : ''}`}>
        <div
          className={`rounded-2xl px-4 py-3 text-sm leading-relaxed whitespace-pre-wrap ${
            isUser
              ? 'bg-ink-900 dark:bg-highlight-500 text-white dark:text-ink-950'
              : 'bg-white dark:bg-ink-800 text-ink-900 dark:text-paper-100 border border-paper-200 dark:border-ink-700'
          }`}
        >
          {content}
        </div>

        {sources && sources.length > 0 && (
          <div className="flex flex-wrap gap-1.5 mt-2">
            {sources.map((s, i) => (
              <SourceCitation key={i} source={s} />
            ))}
          </div>
        )}
      </div>

      {isUser && (
        <div className="flex-shrink-0 w-8 h-8 rounded-full bg-ink-700 dark:bg-ink-700 flex items-center justify-center order-2">
          <User size={16} className="text-paper-100" strokeWidth={2.5} />
        </div>
      )}
    </div>
  )
}
