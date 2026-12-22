import { useEffect, useState } from 'react';
import {
  AlertCircle,
  FileText,
  RefreshCw,
  Sparkles,
  X,
} from 'lucide-react';
import { getDocumentSummary } from '../services/documentService';
import {
  extractErrorMessage,
  formatDate,
  getFileType,
} from '../utils/formatters';
import LoadingIndicator from './LoadingIndicator';

export default function DocumentDetailModal({
  dialogRef,
  document,
  initialTab = 'overview',
  onClose,
  onStartSummary,
  onDocumentUpdated,
}) {
  const [activeTab, setActiveTab] = useState(initialTab);
  const [summaryData, setSummaryData] = useState(null);
  const [isTriggering, setIsTriggering] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    setActiveTab(initialTab);
  }, [initialTab, document?.id]);

  useEffect(() => {
    if (!document) {
      setSummaryData(null);
      setError('');
      return;
    }
    setSummaryData({
      summary: document.summary,
      summary_status: document.summary_status,
      summary_error: document.summary_error,
    });
    setError('');
  }, [document]);

  // Poll summary endpoint while summary_status is processing
  useEffect(() => {
    if (!document || summaryData?.summary_status !== 'processing') {
      return;
    }

    const timer = setInterval(async () => {
      try {
        const latest = await getDocumentSummary(document.id);
        setSummaryData(latest);
        if (latest.summary_status !== 'processing') {
          onDocumentUpdated?.(document.id);
        }
      } catch {
        // Ignore transient polling errors
      }
    }, 3000);

    return () => clearInterval(timer);
  }, [document, summaryData?.summary_status, onDocumentUpdated]);

  // Light-dismiss fallback for browsers without <dialog closedby="any">
  useEffect(() => {
    const dialog = dialogRef.current;
    if (!dialog) return;

    if (!('closedBy' in HTMLDialogElement.prototype)) {
      const handleClick = (event) => {
        if (event.target !== dialog) return;
        const rect = dialog.getBoundingClientRect();
        const inside =
          rect.top <= event.clientY &&
          event.clientY <= rect.top + rect.height &&
          rect.left <= event.clientX &&
          event.clientX <= rect.left + rect.width;
        if (!inside) {
          dialog.close();
        }
      };
      dialog.addEventListener('click', handleClick);
      return () => dialog.removeEventListener('click', handleClick);
    }
  }, [dialogRef]);

  async function handleGenerateSummary() {
    if (!document) return;
    setError('');
    setIsTriggering(true);
    try {
      await onStartSummary(document.id);
      setSummaryData((prev) => ({
        ...prev,
        summary_status: 'processing',
        summary_error: '',
      }));
    } catch (err) {
      setError(extractErrorMessage(err, 'Failed to start summarization.'));
    } finally {
      setIsTriggering(false);
    }
  }

  async function handleRefreshSummary() {
    if (!document) return;
    setError('');
    try {
      const latest = await getDocumentSummary(document.id);
      setSummaryData(latest);
    } catch (err) {
      setError(extractErrorMessage(err, 'Failed to refresh summary.'));
    }
  }

  const parsedSummary = summaryData?.summary;
  const hasSummaryContent =
    parsedSummary &&
    typeof parsedSummary === 'object' &&
    Boolean(parsedSummary.summary);

  return (
    <dialog
      ref={dialogRef}
      closedby="any"
      aria-labelledby="doc-detail-title"
      onClose={onClose}
      className="m-auto w-full max-w-2xl rounded-2xl border border-[#DDE2DC] bg-white p-0 text-[#172326] shadow-lg"
    >
      {document ? (
        <div className="flex max-h-[85vh] flex-col">
          {/* Modal Header */}
          <div className="flex items-start justify-between gap-4 border-b border-[#DDE2DC] px-6 py-4">
            <div className="flex min-w-0 items-center gap-3">
              <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl border border-[#DDE2DC] bg-[#FCEFC7] text-[#172326]">
                <FileText className="h-5 w-5" />
              </div>
              <div className="min-w-0">
                <h1
                  id="doc-detail-title"
                  className="truncate text-base font-semibold text-[#172326]"
                >
                  {document.title}
                </h1>
                <p className="mt-0.5 text-xs text-[#53666A]">
                  {getFileType(document.file)} · Uploaded {formatDate(document.created_at)} · Status:{' '}
                  <span className="capitalize font-medium text-[#172326]">
                    {document.status}
                  </span>
                </p>
              </div>
            </div>

            <button
              type="button"
              onClick={() => dialogRef.current?.close()}
              aria-label="Close document details"
              className="rounded-lg p-1.5 text-[#53666A] hover:bg-[#FCEFC7] hover:text-[#172326] focus:outline-none focus:ring-2 focus:ring-[#14343B]/20 transition cursor-pointer"
            >
              <X className="h-4 w-4" />
            </button>
          </div>

          {/* Tabs */}
          <div className="flex items-center gap-1 border-b border-[#DDE2DC] px-6 py-2 bg-[#F5F6F2]">
            <button
              type="button"
              onClick={() => setActiveTab('overview')}
              className={`rounded-lg px-3 py-1.5 text-xs font-medium transition cursor-pointer focus:outline-none focus:ring-2 focus:ring-[#14343B]/20 ${
                activeTab === 'overview'
                  ? 'bg-[#F2B21B] text-[#172326] font-semibold'
                  : 'text-[#53666A] hover:text-[#172326]'
              }`}
            >
              Extracted Text
            </button>
            <button
              type="button"
              onClick={() => setActiveTab('summary')}
              className={`inline-flex items-center gap-1.5 rounded-lg px-3 py-1.5 text-xs font-medium transition cursor-pointer focus:outline-none focus:ring-2 focus:ring-[#14343B]/20 ${
                activeTab === 'summary'
                  ? 'bg-[#F2B21B] text-[#172326] font-semibold'
                  : 'text-[#53666A] hover:text-[#172326]'
              }`}
            >
              <Sparkles className="h-3.5 w-3.5 text-[#172326]" />
              <span>AI Summary</span>
            </button>
          </div>

          {/* Body */}
          <div className="thin-scrollbar flex-1 overflow-y-auto px-6 py-5">
            {activeTab === 'overview' ? (
              <div>
                {document.extracted_text ? (
                  <pre className="whitespace-pre-wrap rounded-xl border border-[#DDE2DC] bg-[#F5F6F2] p-4 font-sans text-xs leading-relaxed text-[#172326]">
                    {document.extracted_text}
                  </pre>
                ) : (
                  <div className="rounded-xl border border-dashed border-[#DDE2DC] p-8 text-center text-sm text-[#53666A]">
                    {document.status === 'ready'
                      ? 'No extracted text available for this document.'
                      : 'Text will appear here once document processing completes.'}
                  </div>
                )}
              </div>
            ) : (
              <div className="space-y-4">
                {error ? (
                  <div
                    role="alert"
                    className="flex items-start gap-2 rounded-xl border border-[#B91C1C]/30 bg-red-50/80 px-3.5 py-2.5 text-xs text-[#B91C1C]"
                  >
                    <AlertCircle className="h-4 w-4 shrink-0 mt-0.5" />
                    <span>{error}</span>
                  </div>
                ) : null}

                <div className="flex flex-wrap items-center justify-between gap-2">
                  <div className="text-xs text-[#53666A]">
                    Summary status:{' '}
                    <span className="font-medium capitalize text-[#172326]">
                      {summaryData?.summary_status || 'pending'}
                    </span>
                  </div>

                  <div className="flex items-center gap-2">
                    <button
                      type="button"
                      onClick={handleRefreshSummary}
                      className="inline-flex items-center gap-1.5 rounded-lg border border-[#DDE2DC] bg-white px-2.5 py-1.5 text-xs font-medium text-[#53666A] hover:bg-[#FCEFC7]/70 hover:text-[#172326] focus:outline-none focus:ring-2 focus:ring-[#14343B]/20 cursor-pointer"
                    >
                      <RefreshCw className="h-3.5 w-3.5" />
                      <span>Refresh</span>
                    </button>

                    <button
                      type="button"
                      onClick={handleGenerateSummary}
                      disabled={
                        isTriggering ||
                        summaryData?.summary_status === 'processing' ||
                        document.status !== 'ready'
                      }
                      className="inline-flex items-center gap-1.5 rounded-lg bg-[#F2B21B] px-3 py-1.5 text-xs font-semibold text-[#172326] hover:bg-[#DC9F0F] focus:outline-none focus:ring-2 focus:ring-[#14343B]/25 disabled:bg-[#DDE2DC] disabled:text-[#53666A] disabled:cursor-not-allowed cursor-pointer"
                    >
                      <Sparkles className="h-3.5 w-3.5" />
                      <span>
                        {summaryData?.summary_status === 'processing'
                          ? 'Summarizing...'
                          : hasSummaryContent
                            ? 'Regenerate Summary'
                            : 'Generate Summary'}
                      </span>
                    </button>
                  </div>
                </div>

                {summaryData?.summary_status === 'processing' ? (
                  <div className="flex flex-col items-center justify-center rounded-xl border border-[#C2410C]/25 bg-orange-50/70 py-10">
                    <LoadingIndicator label="Generating structured AI summary..." />
                  </div>
                ) : summaryData?.summary_status === 'failed' ? (
                  <div className="rounded-xl border border-[#B91C1C]/30 bg-red-50/70 p-4 text-xs text-[#B91C1C]">
                    {summaryData.summary_error || 'Summarization failed.'}
                  </div>
                ) : hasSummaryContent ? (
                  <div className="space-y-4">
                    <div className="rounded-xl border border-[#DDE2DC] bg-[#F5F6F2] p-4">
                      <h2 className="text-xs font-semibold uppercase tracking-wide text-[#53666A] mb-2">
                        Overview
                      </h2>
                      <p className="text-sm leading-relaxed text-[#172326]">
                        {parsedSummary.summary}
                      </p>
                    </div>

                    {Array.isArray(parsedSummary.key_points) &&
                    parsedSummary.key_points.length > 0 ? (
                      <div className="rounded-xl border border-[#DDE2DC] bg-white p-4">
                        <h2 className="text-xs font-semibold uppercase tracking-wide text-[#53666A] mb-2.5">
                          Key Points
                        </h2>
                        <ul className="space-y-2 text-sm text-[#172326] list-disc pl-4">
                          {parsedSummary.key_points.map((point, i) => (
                            <li key={i}>{point}</li>
                          ))}
                        </ul>
                      </div>
                    ) : null}

                    {Array.isArray(parsedSummary.topics) &&
                    parsedSummary.topics.length > 0 ? (
                      <div>
                        <h2 className="text-xs font-semibold uppercase tracking-wide text-[#53666A] mb-2">
                          Topics
                        </h2>
                        <div className="flex flex-wrap gap-1.5">
                          {parsedSummary.topics.map((topic, i) => (
                            <span
                              key={i}
                              className="rounded-full border border-[#DDE2DC] bg-[#FCEFC7] px-2.5 py-1 text-xs font-medium text-[#172326]"
                            >
                              {topic}
                            </span>
                          ))}
                        </div>
                      </div>
                    ) : null}
                  </div>
                ) : (
                  <div className="rounded-xl border border-dashed border-[#DDE2DC] p-8 text-center text-sm text-[#53666A]">
                    No summary generated yet. Click &ldquo;Generate Summary&rdquo; to analyze this document.
                  </div>
                )}
              </div>
            )}
          </div>
        </div>
      ) : null}
    </dialog>
  );
}
