import { useMemo, useState } from 'react';
import { FileSearch, RefreshCw, Search } from 'lucide-react';
import DocumentCard from './DocumentCard';
import LoadingIndicator from './LoadingIndicator';

const STATUS_FILTERS = [
  { id: 'all', label: 'All' },
  { id: 'ready', label: 'Ready' },
  { id: 'processing', label: 'Processing' },
  { id: 'failed', label: 'Failed' },
];

export default function DocumentList({
  documents,
  localSizes,
  selectedDocumentId,
  onSelectDocument,
  onViewDocument,
  onSummarizeDocument,
  onDeleteDocument,
  deletingId,
  isLoading,
  error,
  onRefresh,
}) {
  const [searchQuery, setSearchQuery] = useState('');
  const [statusFilter, setStatusFilter] = useState('all');

  const filteredDocuments = useMemo(() => {
    const q = searchQuery.trim().toLowerCase();
    return documents.filter((doc) => {
      const matchesQuery = !q || doc.title.toLowerCase().includes(q);
      const matchesStatus =
        statusFilter === 'all'
          ? true
          : statusFilter === 'processing'
            ? doc.status === 'processing' || doc.status === 'uploaded'
            : doc.status === statusFilter;
      return matchesQuery && matchesStatus;
    });
  }, [documents, searchQuery, statusFilter]);

  return (
    <div className="flex flex-col gap-3">
      {/* Search + Filter Controls */}
      <div className="flex flex-col gap-2.5 sm:flex-row sm:items-center sm:justify-between">
        <div className="relative flex-1">
          <Search className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-[#53666A]" />
          <input
            type="search"
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            placeholder="Search documents..."
            aria-label="Search documents"
            className="w-full rounded-xl border border-[#DDE2DC] bg-white py-2 pl-9 pr-3 text-sm text-[#172326] placeholder:text-[#53666A]/70 focus:border-[#14343B] focus:outline-none focus:ring-2 focus:ring-[#14343B]/15"
          />
        </div>

        <button
          type="button"
          onClick={() => onRefresh()}
          title="Refresh documents"
          aria-label="Refresh documents"
          className="inline-flex items-center justify-center gap-1.5 rounded-xl border border-[#DDE2DC] bg-white px-3 py-2 text-xs font-medium text-[#53666A] hover:bg-[#FCEFC7]/70 hover:text-[#172326] focus:outline-none focus:ring-2 focus:ring-[#14343B]/20 transition cursor-pointer"
        >
          <RefreshCw className={`h-3.5 w-3.5 ${isLoading ? 'animate-spin' : ''}`} />
          <span>Refresh</span>
        </button>
      </div>

      {/* Status Filter Pills */}
      <div className="flex flex-wrap items-center gap-1.5">
        {STATUS_FILTERS.map((filter) => {
          const active = statusFilter === filter.id;
          return (
            <button
              key={filter.id}
              type="button"
              onClick={() => setStatusFilter(filter.id)}
              className={`rounded-lg px-2.5 py-1 text-xs font-medium transition cursor-pointer focus:outline-none focus:ring-2 focus:ring-[#14343B]/20 ${
                active
                  ? 'bg-[#F2B21B] text-[#172326] font-semibold'
                  : 'bg-white text-[#53666A] border border-[#DDE2DC] hover:bg-[#FCEFC7]/60 hover:text-[#172326]'
              }`}
            >
              {filter.label}
            </button>
          );
        })}
        <span className="ml-auto text-xs text-[#53666A]">
          {filteredDocuments.length} {filteredDocuments.length === 1 ? 'document' : 'documents'}
        </span>
      </div>

      {/* Document List Content */}
      {isLoading && documents.length === 0 ? (
        <div className="flex flex-col items-center justify-center rounded-2xl border border-[#DDE2DC] bg-white py-12">
          <LoadingIndicator label="Loading documents..." />
        </div>
      ) : error ? (
        <div
          role="alert"
          className="rounded-2xl border border-[#B91C1C]/30 bg-red-50/80 p-5 text-center"
        >
          <p className="text-sm font-medium text-[#B91C1C]">{error}</p>
          <button
            type="button"
            onClick={() => onRefresh()}
            className="mt-3 rounded-lg bg-white px-3.5 py-1.5 text-xs font-medium text-[#B91C1C] border border-[#B91C1C]/30 hover:bg-red-50 cursor-pointer"
          >
            Try again
          </button>
        </div>
      ) : filteredDocuments.length === 0 ? (
        <div className="flex flex-col items-center justify-center rounded-2xl border border-dashed border-[#DDE2DC] bg-white px-6 py-12 text-center">
          <div className="mb-3 flex h-10 w-10 items-center justify-center rounded-xl bg-[#FCEFC7] text-[#172326]">
            <FileSearch className="h-5 w-5" />
          </div>
          <p className="text-sm font-medium text-[#172326]">
            {documents.length === 0
              ? 'No documents uploaded yet'
              : 'No matching documents'}
          </p>
          <p className="mt-1 max-w-xs text-xs text-[#53666A]">
            {documents.length === 0
              ? 'Upload a PDF, TXT, or DOCX file above to build your AI knowledge base.'
              : 'Try clearing your search or changing the status filter.'}
          </p>
        </div>
      ) : (
        <div className="space-y-2.5">
          {filteredDocuments.map((doc) => (
            <DocumentCard
              key={doc.id}
              document={doc}
              fileSize={localSizes?.[doc.id]}
              isSelected={doc.id === selectedDocumentId}
              onSelect={onSelectDocument}
              onView={onViewDocument}
              onSummarize={onSummarizeDocument}
              onDelete={onDeleteDocument}
              isDeleting={deletingId === doc.id}
            />
          ))}
        </div>
      )}
    </div>
  );
}
