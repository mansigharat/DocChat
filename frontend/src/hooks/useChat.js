import { useCallback, useState } from 'react';
import { askDocumentQuestion } from '../services/documentService';
import { extractErrorMessage } from '../utils/formatters';

export function useChat() {
  const [conversations, setConversations] = useState({});
  const [isGenerating, setIsGenerating] = useState(false);

  const getMessagesForDocument = useCallback(
    (documentId) => {
      if (!documentId) return [];
      return conversations[documentId] || [];
    },
    [conversations]
  );

  const sendMessage = useCallback(async (documentId, question, topK = 3) => {
    const trimmed = question.trim();
    if (!documentId || !trimmed) return;

    const userMessage = {
      id: `user-${Date.now()}`,
      role: 'user',
      content: trimmed,
      createdAt: new Date().toISOString(),
    };

    setConversations((prev) => ({
      ...prev,
      [documentId]: [...(prev[documentId] || []), userMessage],
    }));

    setIsGenerating(true);

    try {
      const data = await askDocumentQuestion(documentId, {
        question: trimmed,
        top_k: topK,
      });

      const assistantMessage = {
        id: `assistant-${Date.now()}`,
        role: 'assistant',
        content: data.answer,
        sources: Array.isArray(data.sources) ? data.sources : [],
        createdAt: new Date().toISOString(),
      };

      setConversations((prev) => ({
        ...prev,
        [documentId]: [...(prev[documentId] || []), assistantMessage],
      }));
    } catch (err) {
      const errorMessage = {
        id: `error-${Date.now()}`,
        role: 'assistant',
        isError: true,
        content: extractErrorMessage(
          err,
          'Unable to generate an answer. Please try again.'
        ),
        sources: [],
        createdAt: new Date().toISOString(),
      };

      setConversations((prev) => ({
        ...prev,
        [documentId]: [...(prev[documentId] || []), errorMessage],
      }));
    } finally {
      setIsGenerating(false);
    }
  }, []);

  const clearConversation = useCallback((documentId) => {
    if (!documentId) return;
    setConversations((prev) => ({
      ...prev,
      [documentId]: [],
    }));
  }, []);

  return {
    getMessagesForDocument,
    sendMessage,
    clearConversation,
    isGenerating,
  };
}
