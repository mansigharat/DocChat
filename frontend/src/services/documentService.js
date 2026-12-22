import api from './api';

const MAX_PAGES_TO_FETCH = 50;

/**
 * Fetch all documents for the authenticated user.
 * Handles DRF PageNumberPagination (including PAGE_SIZE = 1) transparently
 * by following pages until `next` is null or MAX_PAGES_TO_FETCH is reached.
 */
export async function getDocuments(params = {}) {
  const allResults = [];
  let page = 1;
  let totalCount = 0;

  while (page <= MAX_PAGES_TO_FETCH) {
    const response = await api.get('/api/documents/', {
      params: { ...params, page },
    });
    const data = response.data;

    if (Array.isArray(data)) {
      return { results: data, count: data.length };
    }

    const pageResults = Array.isArray(data.results) ? data.results : [];
    allResults.push(...pageResults);
    totalCount = data.count ?? allResults.length;

    if (!data.next || pageResults.length === 0) {
      break;
    }
    page += 1;
  }

  return { results: allResults, count: totalCount };
}

export async function getDocument(id) {
  const response = await api.get(`/api/documents/${id}/`);
  return response.data;
}

export async function uploadDocument({ title, file, onUploadProgress }) {
  const formData = new FormData();
  formData.append('title', title);
  formData.append('file', file);

  const response = await api.post('/api/documents/', formData, {
    headers: {
      'Content-Type': 'multipart/form-data',
    },
    onUploadProgress,
  });
  return response.data;
}

export async function deleteDocument(id) {
  await api.delete(`/api/documents/${id}/`);
}

export async function startDocumentSummary(id) {
  const response = await api.post(`/api/documents/${id}/summarize/`);
  return response.data;
}

export async function getDocumentSummary(id) {
  const response = await api.get(`/api/documents/${id}/summarize/`);
  return response.data;
}

export async function askDocumentQuestion(id, { question, top_k = 3 }) {
  const response = await api.post(`/api/documents/${id}/ask/`, {
    question,
    top_k,
  });
  return response.data;
}
