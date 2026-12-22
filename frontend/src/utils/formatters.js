/**
 * Format an ISO date string into a concise human-readable date.
 */
export function formatDate(dateString) {
  if (!dateString) return '—';
  const date = new Date(dateString);
  if (Number.isNaN(date.getTime())) return '—';
  return new Intl.DateTimeFormat('en-US', {
    month: 'short',
    day: 'numeric',
    year: 'numeric',
  }).format(date);
}

/**
 * Format a byte count into KB or MB.
 */
export function formatFileSize(bytes) {
  if (bytes == null || Number.isNaN(Number(bytes))) return null;
  const num = Number(bytes);
  if (num < 1024) return `${num} B`;
  if (num < 1024 * 1024) return `${(num / 1024).toFixed(1)} KB`;
  return `${(num / (1024 * 1024)).toFixed(2)} MB`;
}

/**
 * Derive file type label (PDF, TXT, DOCX) from a file URL or filename.
 */
export function getFileType(filePathOrName) {
  if (!filePathOrName) return 'FILE';
  const clean = filePathOrName.split('?')[0].split('#')[0];
  const ext = clean.split('.').pop()?.toLowerCase();
  if (ext === 'pdf') return 'PDF';
  if (ext === 'txt') return 'TXT';
  if (ext === 'docx') return 'DOCX';
  return ext ? ext.toUpperCase() : 'FILE';
}

/**
 * Strip file extension for default document title.
 */
export function getDefaultTitleFromFilename(filename) {
  if (!filename) return 'Untitled Document';
  return filename.replace(/\.[^/.]+$/, '').trim() || filename;
}

/**
 * Extract a user-friendly error message from an Axios / DRF error response.
 */
export function extractErrorMessage(error, fallback = 'Something went wrong. Please try again.') {
  if (!error) return fallback;
  const data = error.response?.data;

  if (!data) {
    return error.message || fallback;
  }

  if (typeof data === 'string') {
    return data;
  }

  if (data.detail) return String(data.detail);
  if (data.error) return String(data.error);
  if (data.message) return String(data.message);

  // Handle DRF field-level validation errors: { field: ["msg1", ...] }
  const firstKey = Object.keys(data)[0];
  if (firstKey) {
    const val = data[firstKey];
    if (Array.isArray(val) && val.length > 0) {
      return `${firstKey === 'non_field_errors' ? '' : `${firstKey}: `}${val[0]}`;
    }
    if (typeof val === 'string') {
      return val;
    }
  }

  return fallback;
}
