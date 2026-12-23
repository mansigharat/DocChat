import { useState } from 'react';
import { ChevronDown, ChevronUp, FileText } from 'lucide-react';

export default function SourceReference({ sources, documentsById }) {
  const [expandedIndex, setExpandedIndex] = useState(null);

  if (!sources || sources.length === 0) {
    return null;
  }

  return (
    <div className="mt-3 border-t border-[#DDE2DC] pt-2.5">
      <p className="mb-2 text-[11px] font-medium uppercase tracking-wider text-[#53666A]">
        Sources ({sources.length})
      </p>

      <div className="space-y-1.5">
        {sources.map((source, idx) => {

          const docTitle =
            source.document_title ||
            documentsById?.[source.document_id]?.title ||
            `Document #${source.document_id}`;

          const isExpanded = expandedIndex === idx;

          const pageLabel =
            source.page_number != null
              ? `Page ${source.page_number}`
              : 'Page unavailable';

          return (
            <div
              key={`${source.document_id}-${source.page_number}-${idx}`}
              className="rounded-xl border border-[#DDE2DC] bg-white text-xs"
            >
              <button
                type="button"
                onClick={() =>
                  setExpandedIndex(isExpanded ? null : idx)
                }
                aria-expanded={isExpanded}
                className="flex w-full items-center justify-between gap-2 px-3 py-2 text-left hover:bg-[#FCEFC7]/50 rounded-xl focus:outline-none focus:ring-2 focus:ring-[#14343B]/20 transition cursor-pointer"
              >
                <div className="flex min-w-0 items-center gap-2">
                  <FileText className="h-3.5 w-3.5 shrink-0 text-[#14343B]" />

                  <span className="truncate font-medium text-[#172326]">
                    {docTitle}
                  </span>

                  <span className="shrink-0 rounded-md bg-[#FCEFC7] px-1.5 py-0.5 text-[10px] font-medium text-[#172326] border border-[#DDE2DC]">
                    {pageLabel}
                  </span>
                </div>

                {isExpanded ? (
                  <ChevronUp className="h-3.5 w-3.5 shrink-0 text-[#53666A]" />
                ) : (
                  <ChevronDown className="h-3.5 w-3.5 shrink-0 text-[#53666A]" />
                )}
              </button>

              {isExpanded && source.content ? (
                <div className="border-t border-[#DDE2DC] px-3 py-2.5 text-xs leading-relaxed text-[#53666A] whitespace-pre-wrap">
                  {source.content}
                </div>
              ) : null}
            </div>
          );
        })}
      </div>
    </div>
  );
}