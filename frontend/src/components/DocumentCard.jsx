import {
  CheckCircle2,
  Clock,
  Eye,
  FileText,
  Loader2,
  Sparkles,
  Trash2,
  XCircle,
} from 'lucide-react';
import { formatDate, formatFileSize, getFileType } from '../utils/formatters';

const STATUS_STYLES = {
  uploaded: {
    label: 'Uploaded',
    Icon: Clock,
    iconClass: 'text-[#53666A]',
    badge: 'bg-[#EEF0EA] text-[#53666A] border-[#DDE2DC]',
  },
  processing: {
    label: 'Processing',
    Icon: Loader2,
    iconClass: 'text-[#C2410C] animate-spin',
    badge: 'bg-orange-50 text-[#C2410C] border-[#C2410C]/25',
  },
  ready: {
    label: 'Ready',
    Icon: CheckCircle2,
    iconClass: 'text-[#15803D]',
    badge: 'bg-green-50 text-[#15803D] border-[#15803D]/25',
  },
  failed: {
    label: 'Failed',
    Icon: XCircle,
    iconClass: 'text-[#B91C1C]',
    badge: 'bg-red-50 text-[#B91C1C] border-[#B91C1C]/25',
  },
};

export default function DocumentCard({
  document,
  fileSize,
  isSelected,
  onSelect,
  onView,
  onSummarize,
  onDelete,
  isDeleting,
}) {
  const fileType = getFileType(document.file);
  const statusInfo = STATUS_STYLES[document.status] || STATUS_STYLES.uploaded;
  const StatusIcon = statusInfo.Icon;
  const formattedSize = formatFileSize(fileSize ?? document.file_size);

  return (
    <div
      onClick={() => onSelect(document.id)}
      role="button"
      tabIndex={0}
      onKeyDown={(e) => {
        if (e.key === 'Enter' || e.key === ' ') {
          e.preventDefault();
          onSelect(document.id);
        }
      }}
      className={`group rounded-xl border p-3.5 transition cursor-pointer focus:outline-none focus:ring-2 focus:ring-[#14343B]/25 ${
        isSelected
          ? 'border-[#14343B] bg-[#FCEFC7]/55 shadow-2xs'
          : 'border-[#DDE2DC] bg-white hover:border-[#14343B]/40 hover:bg-[#F5F6F2]'
      }`}
    >
      <div className="flex items-start justify-between gap-3">
        {/* Left: icon + title + metadata */}
        <div className="flex min-w-0 flex-1 items-start gap-3">
          <div
            className={`mt-0.5 flex h-9 w-9 shrink-0 items-center justify-center rounded-lg border text-xs font-semibold ${
              isSelected
                ? 'border-[#14343B]/25 bg-[#FCEFC7] text-[#172326]'
                : 'border-[#DDE2DC] bg-[#FCEFC7]/60 text-[#172326]'
            }`}
          >
            <FileText className="h-4 w-4" />
          </div>

          <div className="min-w-0 flex-1">
            <div className="flex items-center gap-2">
              <h3 className="truncate text-sm font-medium text-[#172326]">
                {document.title}
              </h3>
              <span className="shrink-0 rounded-md border border-[#DDE2DC] bg-[#FCEFC7] px-1.5 py-0.5 text-[10px] font-semibold text-[#172326]">
                {fileType}
              </span>
            </div>

            <div className="mt-1.5 flex flex-wrap items-center gap-x-2.5 gap-y-1 text-xs text-[#53666A]">
              <span
                className={`inline-flex items-center gap-1 rounded-full border px-2 py-0.5 text-[11px] font-medium ${statusInfo.badge}`}
              >
                <StatusIcon className={`h-3 w-3 ${statusInfo.iconClass}`} />
                {statusInfo.label}
              </span>
              <span>{formatDate(document.created_at)}</span>
              {formattedSize ? <span>· {formattedSize}</span> : null}
            </div>
          </div>
        </div>

        {/* Right: action buttons */}
        <div
          className="flex shrink-0 items-center gap-1"
          onClick={(e) => e.stopPropagation()}
        >
          <button
            type="button"
            onClick={() => onView(document)}
            title="View document details"
            aria-label={`View ${document.title}`}
            className="rounded-lg p-1.5 text-[#53666A] hover:bg-[#FCEFC7] hover:text-[#172326] focus:outline-none focus:ring-2 focus:ring-[#14343B]/20 transition cursor-pointer"
          >
            <Eye className="h-4 w-4" />
          </button>

          <button
            type="button"
            onClick={() => onSummarize(document)}
            title="Summarize document"
            aria-label={`Summarize ${document.title}`}
            disabled={document.status !== 'ready'}
            className="rounded-lg p-1.5 text-[#53666A] hover:bg-[#FCEFC7] hover:text-[#172326] disabled:opacity-35 disabled:hover:bg-transparent disabled:hover:text-[#53666A] disabled:cursor-not-allowed focus:outline-none focus:ring-2 focus:ring-[#14343B]/20 transition cursor-pointer"
          >
            <Sparkles className="h-4 w-4" />
          </button>

          <button
            type="button"
            onClick={() => onDelete(document)}
            title="Delete document"
            aria-label={`Delete ${document.title}`}
            disabled={isDeleting}
            className="rounded-lg p-1.5 text-[#53666A] hover:bg-red-50 hover:text-[#B91C1C] disabled:opacity-40 disabled:cursor-not-allowed focus:outline-none focus:ring-2 focus:ring-[#B91C1C]/25 transition cursor-pointer"
          >
            <Trash2 className="h-4 w-4" />
          </button>
        </div>
      </div>
    </div>
  );
}
