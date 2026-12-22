import { useRef, useState } from 'react';
import { SlidersHorizontal } from 'lucide-react';
import ChatWindow from '../components/ChatWindow';
import ConfirmDeleteModal from '../components/ConfirmDeleteModal';
import DocumentDetailModal from '../components/DocumentDetailModal';
import DocumentList from '../components/DocumentList';
import DocumentUpload from '../components/DocumentUpload';
import { useAuth } from '../context/AuthContext';
import { useChat } from '../hooks/useChat';
import { useDocuments } from '../hooks/useDocuments';
import DashboardLayout from '../layouts/DashboardLayout';

export default function DashboardPage() {
  const { user, logout } = useAuth();
  const {
    documents,
    localSizes,
    selectedDocument,
    selectedDocumentId,
    setSelectedDocumentId,
    isLoading,
    error,
    fetchDocuments,
    refreshSingleDocument,
    upload,
    remove,
    summarize,
  } = useDocuments();

  const {
    getMessagesForDocument,
    sendMessage,
    clearConversation,
    isGenerating,
  } = useChat();

  const [activeNav, setActiveNav] = useState('knowledge-base');
  const [isSidebarOpen, setIsSidebarOpen] = useState(false);
  const [mobileTab, setMobileTab] = useState('documents');
  const [topK, setTopK] = useState(3);

  // Modal state
  const detailDialogRef = useRef(null);
  const deleteDialogRef = useRef(null);
  const [modalDocument, setModalDocument] = useState(null);
  const [modalInitialTab, setModalInitialTab] = useState('overview');
  const [deleteTarget, setDeleteTarget] = useState(null);
  const [deletingId, setDeletingId] = useState(null);

  function handleSelectDocument(id) {
    setSelectedDocumentId(id);
  }

  function handleViewDocument(doc) {
    setModalDocument(doc);
    setModalInitialTab('overview');
    detailDialogRef.current?.showModal();
  }

  function handleSummarizeDocument(doc) {
    setModalDocument(doc);
    setModalInitialTab('summary');
    detailDialogRef.current?.showModal();
  }

  function handleRequestDelete(doc) {
    setDeleteTarget(doc);
    deleteDialogRef.current?.showModal();
  }

  async function handleConfirmDelete() {
    if (!deleteTarget) return;
    setDeletingId(deleteTarget.id);
    try {
      await remove(deleteTarget.id);
      deleteDialogRef.current?.close();
      setDeleteTarget(null);
    } finally {
      setDeletingId(null);
    }
  }

  function handleNavChange(navId) {
    setActiveNav(navId);
    setMobileTab('documents');
  }

  const activeMessages = getMessagesForDocument(selectedDocumentId);

  const middlePanel =
    activeNav === 'settings' ? (
      <section
        aria-label="Settings"
        className="flex h-full flex-col rounded-2xl border border-[#DDE2DC] bg-white p-5 shadow-xs overflow-y-auto thin-scrollbar"
      >
        <div className="mb-5">
          <h1 className="text-lg font-semibold tracking-tight text-[#172326]">
            Settings
          </h1>
          <p className="mt-1 text-xs text-[#53666A]">
            Manage your workspace preferences and RAG retrieval parameters.
          </p>
        </div>

        <div className="space-y-4">
          <div className="rounded-xl border border-[#DDE2DC] bg-[#F5F6F2] p-4">
            <h2 className="text-xs font-semibold uppercase tracking-wide text-[#53666A]">
              Account
            </h2>
            <dl className="mt-3 space-y-2 text-sm">
              <div className="flex justify-between">
                <dt className="text-[#53666A]">Username</dt>
                <dd className="font-medium text-[#172326]">
                  {user?.username || '—'}
                </dd>
              </div>
              {user?.email ? (
                <div className="flex justify-between">
                  <dt className="text-[#53666A]">Email</dt>
                  <dd className="font-medium text-[#172326]">{user.email}</dd>
                </div>
              ) : null}
            </dl>
          </div>

          <div className="rounded-xl border border-[#DDE2DC] bg-white p-4">
            <div className="flex items-center gap-2 mb-2">
              <SlidersHorizontal className="h-4 w-4 text-[#14343B]" />
              <h2 className="text-sm font-medium text-[#172326]">
                RAG Retrieval Chunks (top_k)
              </h2>
            </div>
            <p className="text-xs text-[#53666A] mb-3">
              Number of document chunks retrieved per question (1 to 10).
            </p>
            <div className="flex items-center gap-3">
              <input
                type="range"
                min={1}
                max={10}
                value={topK}
                onChange={(e) => setTopK(Number(e.target.value))}
                className="flex-1 accent-[#F2B21B]"
              />
              <span className="w-8 text-center rounded-lg border border-[#DDE2DC] bg-[#FCEFC7] py-1 text-xs font-semibold text-[#172326]">
                {topK}
              </span>
            </div>
          </div>
        </div>
      </section>
    ) : (
      <section
        aria-label="Knowledge Base"
        className="flex h-full flex-col rounded-2xl border border-[#DDE2DC] bg-white shadow-xs overflow-hidden"
      >
        {/* Header */}
        <div className="border-b border-[#DDE2DC] px-5 py-4">
          <h1 className="text-lg font-semibold tracking-tight text-[#172326]">
            {activeNav === 'documents' ? 'My Documents' : 'Knowledge Base'}
          </h1>
          <p className="mt-0.5 text-xs text-[#53666A]">
            Manage your documents and build your AI knowledge base.
          </p>
        </div>

        {/* Scrollable Content */}
        <div className="thin-scrollbar flex-1 overflow-y-auto p-4 sm:p-5 space-y-5 bg-[#F5F6F2]/75">
          {activeNav !== 'documents' ? (
            <DocumentUpload onUpload={upload} />
          ) : null}

          <DocumentList
            documents={documents}
            localSizes={localSizes}
            selectedDocumentId={selectedDocumentId}
            onSelectDocument={handleSelectDocument}
            onViewDocument={handleViewDocument}
            onSummarizeDocument={handleSummarizeDocument}
            onDeleteDocument={handleRequestDelete}
            deletingId={deletingId}
            isLoading={isLoading}
            error={error}
            onRefresh={fetchDocuments}
          />
        </div>
      </section>
    );

  const rightPanel = (
    <ChatWindow
      documents={documents}
      selectedDocument={selectedDocument}
      onSelectDocument={handleSelectDocument}
      messages={activeMessages}
      onSendMessage={(question) =>
        sendMessage(selectedDocumentId, question, topK)
      }
      onNewConversation={() => clearConversation(selectedDocumentId)}
      isGenerating={isGenerating}
    />
  );

  // Keep modalDocument in sync with latest polled document state
  const currentModalDoc = modalDocument
    ? documents.find((d) => d.id === modalDocument.id) || modalDocument
    : null;

  return (
    <>
      <DashboardLayout
        activeNav={activeNav}
        onSelectNav={handleNavChange}
        user={user}
        onLogout={logout}
        isSidebarOpen={isSidebarOpen}
        onOpenSidebar={() => setIsSidebarOpen(true)}
        onCloseSidebar={() => setIsSidebarOpen(false)}
        mobileTab={mobileTab}
        onChangeMobileTab={setMobileTab}
        middlePanel={middlePanel}
        rightPanel={rightPanel}
      />

      <DocumentDetailModal
        dialogRef={detailDialogRef}
        document={currentModalDoc}
        initialTab={modalInitialTab}
        onClose={() => setModalDocument(null)}
        onStartSummary={summarize}
        onDocumentUpdated={refreshSingleDocument}
      />

      <ConfirmDeleteModal
        dialogRef={deleteDialogRef}
        document={deleteTarget}
        isDeleting={Boolean(deletingId)}
        onConfirm={handleConfirmDelete}
        onCancel={() => setDeleteTarget(null)}
      />
    </>
  );
}
