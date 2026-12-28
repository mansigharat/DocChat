import { useEffect, useRef, useState } from 'react';
import api from '../services/api';
import { AlertCircle, CheckCircle2, FileUp, UploadCloud, X } from 'lucide-react';
import {
  extractErrorMessage,
  formatFileSize,
  getDefaultTitleFromFilename,
} from '../utils/formatters';
import LoadingIndicator from './LoadingIndicator';

const ALLOWED_EXTENSIONS = ['.pdf', '.txt', '.docx'];
const MAX_FILE_SIZE = 10 * 1024 * 1024; // 10 MB

export default function DocumentUpload({ onUpload }) {
  const inputRef = useRef(null);
  const [isDragging, setIsDragging] = useState(false);
  const [selectedFile, setSelectedFile] = useState(null);
  const [title, setTitle] = useState('');
  const [uploadProgress, setUploadProgress] = useState(0);
  const [isUploading, setIsUploading] = useState(false);
  const [error, setError] = useState('');
  const [successMessage, setSuccessMessage] = useState('');
  const [offline, setOffline] = useState(false);

  useEffect(() => {
    api
      .get('/api/worker-status/')
      .then((res) => setOffline(!res.data.online))
      .catch(() => { }); // the backend still blocks uploads
  }, []);

  function validateFile(file) {
    if (!file) return 'Please select a file.';
    const lowerName = file.name.toLowerCase();
    const hasValidExt = ALLOWED_EXTENSIONS.some((ext) => lowerName.endsWith(ext));
    if (!hasValidExt) {
      return 'Unsupported file type. Please upload PDF, TXT, or DOCX.';
    }
    if (file.size > MAX_FILE_SIZE) {
      return 'File size cannot exceed 10 MB.';
    }
    return null;
  }

  function handleFileSelected(file) {
    if (offline) return;
    setError('');
    setSuccessMessage('');
    const validationError = validateFile(file);
    if (validationError) {
      setError(validationError);
      return;
    }
    setSelectedFile(file);
    setTitle(getDefaultTitleFromFilename(file.name));
  }

  function handleDrop(e) {
    e.preventDefault();
    setIsDragging(false);
    const file = e.dataTransfer?.files?.[0];
    if (file) {
      handleFileSelected(file);
    }
  }

  function handleReset() {
    setSelectedFile(null);
    setTitle('');
    setUploadProgress(0);
    setError('');
    if (inputRef.current) {
      inputRef.current.value = '';
    }
  }

  async function handleSubmit(e) {
    e.preventDefault();
    if (!selectedFile) return;

    const trimmedTitle = title.trim();
    if (!trimmedTitle) {
      setError('Please enter a document title.');
      return;
    }

    setError('');
    setSuccessMessage('');
    setIsUploading(true);
    setUploadProgress(0);

    try {
      await onUpload({
        title: trimmedTitle,
        file: selectedFile,
        onUploadProgress: (progressEvent) => {
          if (progressEvent.total) {
            const pct = Math.round((progressEvent.loaded * 100) / progressEvent.total);
            setUploadProgress(pct);
          }
        },
      });
      setSuccessMessage(`"${trimmedTitle}" uploaded and queued for processing.`);
      handleReset();
    } catch (err) {
      setError(extractErrorMessage(err, 'Upload failed. Please try again.'));
    } finally {
      setIsUploading(false);
    }
  }

  return (
    <div className="rounded-2xl border border-[#DDE2DC] bg-white p-4 shadow-2xs">
      {offline ? (
        <p role="status" className="mb-3 rounded-xl border border-[#DDE2DC] bg-[#F5F6F2] px-3 py-2.5 text-xs text-[#172326]">
          ⏸️ Uploads are offline on this free demo. You can still chat with processed documents.
        </p>
      ) : null}
      <div
        role="button"
        style={offline ? { opacity: 0.5, pointerEvents: 'none' } : undefined}
        tabIndex={0}
        onClick={() => !isUploading && inputRef.current?.click()}
        onKeyDown={(e) => {
          if ((e.key === 'Enter' || e.key === ' ') && !isUploading) {
            e.preventDefault();
            inputRef.current?.click();
          }
        }}
        onDragOver={(e) => {
          e.preventDefault();
          setIsDragging(true);
        }}
        onDragLeave={(e) => {
          e.preventDefault();
          setIsDragging(false);
        }}
        onDrop={handleDrop}
        className={`group flex flex-col items-center justify-center rounded-xl border-2 border-dashed px-4 py-7 text-center transition cursor-pointer focus:outline-none focus:ring-2 focus:ring-[#14343B]/25 ${isDragging
            ? 'border-[#14343B] bg-[#FCEFC7]'
            : 'border-[#DDE2DC] bg-[#FCEFC7]/45 hover:border-[#14343B]/60 hover:bg-[#FCEFC7]/75'
          }`}
      >
        <input
          ref={inputRef}
          type="file"
          accept=".pdf,.txt,.docx,application/pdf,text/plain,application/vnd.openxmlformats-officedocument.wordprocessingml.document"
          className="hidden"
          onChange={(e) => {
            const file = e.target.files?.[0];
            if (file) handleFileSelected(file);
          }}
        />

        <div className="mb-3 flex h-11 w-11 items-center justify-center rounded-xl border border-[#DDE2DC] bg-[#FCEFC7] text-[#172326] shadow-2xs group-hover:border-[#14343B]/40 group-hover:scale-105 transition">
          <UploadCloud className="h-5 w-5" />
        </div>

        <p className="text-sm font-medium text-[#172326]">
          Drag and drop your document here, or{' '}
          <span className="text-[#14343B] underline underline-offset-2 font-semibold">
            browse
          </span>
        </p>
        <p className="mt-1 text-xs text-[#53666A]">
          Supports PDF, TXT, DOCX · Max size 10 MB
        </p>
      </div>

      {selectedFile ? (
        <form
          onSubmit={handleSubmit}
          className="mt-3.5 rounded-xl border border-[#DDE2DC] bg-[#F5F6F2] p-3.5 space-y-3"
        >
          <div className="flex items-center justify-between gap-2">
            <div className="flex min-w-0 items-center gap-2.5">
              <FileUp className="h-4 w-4 shrink-0 text-[#14343B]" />
              <span className="truncate text-xs font-medium text-[#172326]">
                {selectedFile.name}
              </span>
              <span className="shrink-0 text-xs text-[#53666A]">
                ({formatFileSize(selectedFile.size)})
              </span>
            </div>
            {!isUploading ? (
              <button
                type="button"
                onClick={handleReset}
                aria-label="Remove selected file"
                className="rounded-lg p-1 text-[#53666A] hover:bg-[#DDE2DC]/70 hover:text-[#172326] focus:outline-none focus:ring-2 focus:ring-[#14343B]/25"
              >
                <X className="h-3.5 w-3.5" />
              </button>
            ) : null}
          </div>

          <div className="flex flex-col gap-2 sm:flex-row sm:items-center">
            <label htmlFor="doc-upload-title" className="sr-only">
              Document title
            </label>
            <input
              id="doc-upload-title"
              type="text"
              value={title}
              onChange={(e) => setTitle(e.target.value)}
              disabled={isUploading}
              placeholder="Document title"
              className="flex-1 rounded-lg border border-[#DDE2DC] bg-white px-3 py-2 text-sm text-[#172326] placeholder:text-[#53666A]/70 focus:border-[#14343B] focus:outline-none focus:ring-2 focus:ring-[#14343B]/15"
            />
            <button
              type="submit"
              disabled={isUploading}
              className="inline-flex items-center justify-center gap-2 rounded-lg bg-[#F2B21B] px-4 py-2 text-sm font-semibold text-[#172326] hover:bg-[#DC9F0F] focus:outline-none focus:ring-2 focus:ring-[#14343B]/25 disabled:bg-[#DDE2DC] disabled:text-[#53666A] disabled:cursor-not-allowed transition cursor-pointer"
            >
              {isUploading ? (
                <>
                  <LoadingIndicator size="sm" />
                  <span>{uploadProgress}%</span>
                </>
              ) : (
                <span>Upload</span>
              )}
            </button>
          </div>

          {isUploading ? (
            <div className="h-1.5 w-full overflow-hidden rounded-full bg-[#DDE2DC]">
              <div
                className="h-full rounded-full bg-[#F2B21B] transition-all duration-200"
                style={{ width: `${uploadProgress}%` }}
              />
            </div>
          ) : null}
        </form>
      ) : null}

      {error ? (
        <div
          role="alert"
          className="mt-3 flex items-start gap-2 rounded-xl border border-[#B91C1C]/30 bg-red-50/80 px-3 py-2.5 text-xs text-[#B91C1C]"
        >
          <AlertCircle className="h-4 w-4 shrink-0 mt-0.5" />
          <span>{error}</span>
        </div>
      ) : null}

      {successMessage ? (
        <div
          role="status"
          className="mt-3 flex items-start gap-2 rounded-xl border border-[#15803D]/30 bg-green-50/80 px-3 py-2.5 text-xs text-[#15803D]"
        >
          <CheckCircle2 className="h-4 w-4 shrink-0 mt-0.5" />
          <span>{successMessage}</span>
        </div>
      ) : null}
    </div>
  );
}
