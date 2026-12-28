import { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import {
  deleteDocument,
  getDocument,
  getDocuments,
  startDocumentSummary,
  uploadDocument,
} from '../services/documentService';
import { extractErrorMessage } from '../utils/formatters';

export function useDocuments() {
  const [documents, setDocuments] = useState([]);
  const [selectedDocumentId, setSelectedDocumentId] = useState(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState('');
  const [localSizes, setLocalSizes] = useState({});
  const pollingRef = useRef(null);

  const fetchDocuments = useCallback(async ({ silent = false } = {}) => {
    if (!silent) {
      setIsLoading(true);
      setError('');
    }

    try {
      const { results } = await getDocuments();
      setDocuments(results);
      setSelectedDocumentId((prev) => {
        if (prev && results.some((doc) => doc.id === prev)) {
          return prev;
        }
        const firstReady = results.find((doc) => doc.status === 'ready');
        return firstReady?.id ?? results[0]?.id ?? null;
      });
    } catch (err) {
      if (!silent) {
        setError(extractErrorMessage(err, 'Failed to load documents.'));
      }
    } finally {
      if (!silent) {
        setIsLoading(false);
      }
    }
  }, []);

  useEffect(() => {
    fetchDocuments();
  }, [fetchDocuments]);

  const hasActiveProcessing = useMemo(
    () =>
      documents.some(
        (doc) =>
          doc.status === 'uploaded' ||
          doc.status === 'processing' ||
          doc.summary_status === 'processing'
      ),
    [documents]
  );

  useEffect(() => {
    if (!hasActiveProcessing) {
      if (pollingRef.current) {
        clearInterval(pollingRef.current);
        pollingRef.current = null;
      }
      return;
    }

    let attempts = 0;
    pollingRef.current = setInterval(() => {
      attempts += 1;
      if (attempts >= 24) clearInterval(pollingRef.current); // stop after 2 min
      fetchDocuments({ silent: true });
    }, 5000);

    return () => {
      if (pollingRef.current) {
        clearInterval(pollingRef.current);
        pollingRef.current = null;
      }
    };
  }, [hasActiveProcessing, fetchDocuments]);

  const upload = useCallback(async ({ title, file, onUploadProgress }) => {
    const created = await uploadDocument({ title, file, onUploadProgress });
    if (file?.size != null) {
      setLocalSizes((prev) => ({ ...prev, [created.id]: file.size }));
    }
    setDocuments((prev) => [created, ...prev]);
    setSelectedDocumentId(created.id);
    return created;
  }, []);

  const remove = useCallback(async (id) => {
    await deleteDocument(id);
    setDocuments((prev) => {
      const next = prev.filter((doc) => doc.id !== id);
      setSelectedDocumentId((currentSelected) => {
        if (currentSelected !== id) return currentSelected;
        const firstReady = next.find((d) => d.status === 'ready');
        return firstReady?.id ?? next[0]?.id ?? null;
      });
      return next;
    });
  }, []);

  const refreshSingleDocument = useCallback(async (id) => {
    const updated = await getDocument(id);
    setDocuments((prev) =>
      prev.map((doc) => (doc.id === id ? updated : doc))
    );
    return updated;
  }, []);

  const summarize = useCallback(
    async (id) => {
      const response = await startDocumentSummary(id);
      setDocuments((prev) =>
        prev.map((doc) =>
          doc.id === id
            ? { ...doc, summary_status: 'processing', summary_error: '' }
            : doc
        )
      );
      return response;
    },
    []
  );

  const selectedDocument = useMemo(
    () => documents.find((doc) => doc.id === selectedDocumentId) || null,
    [documents, selectedDocumentId]
  );

  return {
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
  };
}
