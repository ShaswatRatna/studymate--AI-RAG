import { FileText } from 'lucide-react'

/**
 * The signature visual element of the whole app: a citation styled like a
 * highlighter tab sticking off the side of an answer — because the entire
 * product's value proposition is "this came from YOUR notes, page N",
 * not just another chat bubble.
 */
export default function SourceCitation({ source }) {
  return (
    <div className="inline-flex items-center gap-1.5 rounded-md bg-highlight-500/15 border border-highlight-500/30 px-2.5 py-1 text-xs text-highlight-600 dark:text-highlight-400 font-medium">
      <FileText size={12} strokeWidth={2.5} />
      <span className="truncate max-w-[160px]">{source.filename}</span>
      {source.page != null && <span className="opacity-70">· p.{source.page}</span>}
    </div>
  )
}
