import { useRef, useState } from 'react'
import { Upload, Loader2 } from 'lucide-react'

export default function FileUpload({ onUpload, uploading }) {
  const inputRef = useRef(null)
  const [dragOver, setDragOver] = useState(false)

  function handleFiles(files) {
    const file = files?.[0]
    if (file) onUpload(file)
  }

  return (
    <div
      onDragOver={(e) => {
        e.preventDefault()
        setDragOver(true)
      }}
      onDragLeave={() => setDragOver(false)}
      onDrop={(e) => {
        e.preventDefault()
        setDragOver(false)
        handleFiles(e.dataTransfer.files)
      }}
      onClick={() => inputRef.current?.click()}
      role="button"
      tabIndex={0}
      onKeyDown={(e) => e.key === 'Enter' && inputRef.current?.click()}
      className={`cursor-pointer rounded-xl border-2 border-dashed p-4 text-center transition ${
        dragOver
          ? 'border-highlight-500 bg-highlight-500/10'
          : 'border-paper-200 dark:border-ink-600 hover:border-highlight-500/50'
      }`}
    >
      <input
        ref={inputRef}
        type="file"
        accept=".pdf,.docx,.txt"
        className="hidden"
        onChange={(e) => handleFiles(e.target.files)}
      />
      {uploading ? (
        <Loader2 size={20} className="mx-auto mb-1.5 animate-spin text-highlight-500" />
      ) : (
        <Upload size={20} className="mx-auto mb-1.5 text-ink-600 dark:text-paper-200/60" />
      )}
      <p className="text-xs text-ink-600 dark:text-paper-200/60">
        {uploading ? 'Processing…' : 'Drop a PDF, DOCX, or TXT — or click to browse'}
      </p>
    </div>
  )
}
