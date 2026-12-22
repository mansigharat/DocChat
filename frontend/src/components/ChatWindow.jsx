import { useEffect, useMemo, useRef } from 'react';
import { Bot, CheckCircle2, Clock, FileText, RotateCcw, Sparkles } from 'lucide-react';
import ChatInput from './ChatInput';
import ChatMessage from './ChatMessage';
import LoadingIndicator from './LoadingIndicator';

const STARTER_PROMPTS = [
  'What are the main topics covered in this document?',
  'Summarize the key findings or conclusions.',
  'Are there any important dates, numbers, or action items?',
];

export default function ChatWindow({
  documents,
  selectedDocument,
  onSelectDocument,
  messages,
  onSendMessage,
  onNewConversation,
  isGenerating,
}) {
  const bottomRef = useRef(null);

  const documentsById = useMemo(() => {
    const map = {};
    for (const doc of documents) {
      map[doc.id] = doc;
    }
    return map;
  }, [documents]);

  const readyDocuments = useMemo(
    () => documents.filter((doc) => doc.status === 'ready'),
    [documents]
  );

  const isDocReady = selectedDocument?.status === 'ready';

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, isGenerating]);

  const placeholder = !selectedDocument
    ? 'Select a document from the Knowledge Base to start...'
    : !isDocReady
      ? `Waiting for "${selectedDocument.title}" to finish processing...`
      : `Ask a question about "${selectedDocument.title}"...`;

  return (
    <section
      aria-label="AI Assistant"
      className="flex h-full flex-col rounded-2xl border border-[#DDE2DC] bg-white shadow-xs overflow-hidden"
    >
      {/* Header */}
      <header className="flex flex-wrap items-center justify-between gap-2 border-b border-[#DDE2DC] px-5 py-3.5">
        <div className="flex items-center gap-2.5">
          <div className="flex h-8 w-8 items-center justify-center rounded-xl border border-[#DDE2DC] bg-[#FCEFC7] text-[#172326]">
            <Sparkles className="h-4 w-4" />
          </div>
          <div>
            <div className="flex items-center gap-2">
              <h2 className="text-sm font-semibold text-[#172326]">
                AI Assistant
              </h2>
              <span
                className={`inline-flex items-center gap-1 rounded-full border px-2 py-0.5 text-[11px] font-medium ${
                  isDocReady
                    ? 'border-[#15803D]/25 bg-green-50 text-[#15803D]'
                    : 'border-[#DDE2DC] bg-[#EEF0EA] text-[#53666A]'
                }`}
              >
                {isDocReady ? (
                  <CheckCircle2 className="h-3 w-3 text-[#15803D]" />
                ) : (
                  <Clock className="h-3 w-3 text-[#53666A]" />
                )}
                RAG Active
              </span>
            </div>
            <p className="text-xs text-[#53666A]">
              {selectedDocument
                ? `Context: ${selectedDocument.title}`
                : 'No document selected'}
            </p>
          </div>
        </div>

        <div className="flex items-center gap-2">
          {readyDocuments.length > 1 ? (
            <select
              aria-label="Select active document for AI Assistant"
              value={selectedDocument?.id ?? ''}
              onChange={(e) => onSelectDocument(Number(e.target.value))}
              className="max-w-[160px] truncate rounded-xl border border-[#DDE2DC] bg-[#F5F6F2] px-2.5 py-1.5 text-xs font-medium text-[#172326] focus:border-[#14343B] focus:outline-none focus:ring-2 focus:ring-[#14343B]/15"
            >
              {readyDocuments.map((doc) => (
                <option key={doc.id} value={doc.id}>
                  {doc.title}
                </option>
              ))}
            </select>
          ) : null}

          <button
            type="button"
            onClick={onNewConversation}
            disabled={!selectedDocument || messages.length === 0}
            title="New conversation"
            className="inline-flex items-center gap-1.5 rounded-xl border border-[#DDE2DC] bg-white px-2.5 py-1.5 text-xs font-medium text-[#53666A] hover:bg-[#FCEFC7]/70 hover:text-[#172326] focus:outline-none focus:ring-2 focus:ring-[#14343B]/20 disabled:opacity-40 disabled:cursor-not-allowed transition cursor-pointer"
          >
            <RotateCcw className="h-3.5 w-3.5" />
            <span className="hidden sm:inline">New conversation</span>
          </button>
        </div>
      </header>

      {/* Messages Area */}
      <div className="thin-scrollbar flex-1 overflow-y-auto px-5 py-5 space-y-4 bg-[#F5F6F2]/75">
        {messages.length === 0 ? (
          <div className="flex h-full min-h-[260px] flex-col items-center justify-center text-center px-4">
            <div className="mb-3 flex h-12 w-12 items-center justify-center rounded-2xl border border-[#DDE2DC] bg-[#FCEFC7] text-[#172326] shadow-2xs">
              <Bot className="h-6 w-6" />
            </div>
            <h3 className="text-base font-semibold text-[#172326]">
              {isDocReady
                ? `Ask anything about "${selectedDocument.title}"`
                : 'Your RAG Document Assistant'}
            </h3>
            <p className="mt-1.5 max-w-sm text-xs leading-relaxed text-[#53666A]">
              {isDocReady
                ? 'Answers are grounded directly in your uploaded document chunks with source references.'
                : selectedDocument
                  ? 'This document is still being processed. Once ready, you can ask questions here.'
                  : 'Upload or select a ready document from the Knowledge Base to begin asking questions.'}
            </p>

            {isDocReady ? (
              <div className="mt-5 flex flex-col gap-2 w-full max-w-sm">
                {STARTER_PROMPTS.map((prompt) => (
                  <button
                    key={prompt}
                    type="button"
                    onClick={() => onSendMessage(prompt)}
                    className="flex items-center gap-2.5 rounded-xl border border-[#DDE2DC] bg-white px-3.5 py-2.5 text-left text-xs font-medium text-[#172326] hover:border-[#14343B]/45 hover:bg-[#FCEFC7]/55 focus:outline-none focus:ring-2 focus:ring-[#14343B]/20 transition cursor-pointer"
                  >
                    <FileText className="h-3.5 w-3.5 shrink-0 text-[#14343B]" />
                    <span>{prompt}</span>
                  </button>
                ))}
              </div>
            ) : null}
          </div>
        ) : (
          <>
            {messages.map((msg) => (
              <ChatMessage
                key={msg.id}
                message={msg}
                documentsById={documentsById}
              />
            ))}

            {isGenerating ? (
              <div className="flex justify-start gap-2.5">
                <div className="flex h-7 w-7 shrink-0 items-center justify-center rounded-full border border-[#DDE2DC] bg-[#FCEFC7] text-[#172326]">
                  <Bot className="h-3.5 w-3.5" />
                </div>
                <div className="rounded-2xl rounded-tl-sm border border-[#DDE2DC] bg-[#EEF0EA] px-4 py-3 shadow-2xs">
                  <LoadingIndicator
                    variant="dots"
                    label="Retrieving chunks & generating answer..."
                  />
                </div>
              </div>
            ) : null}
          </>
        )}
        <div ref={bottomRef} />
      </div>

      {/* Input Footer */}
      <div className="border-t border-[#DDE2DC] bg-white p-3.5">
        <ChatInput
          onSend={onSendMessage}
          disabled={!isDocReady}
          isGenerating={isGenerating}
          placeholder={placeholder}
        />
      </div>
    </section>
  );
}
