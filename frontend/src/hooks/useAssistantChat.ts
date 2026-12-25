import { useCallback, useEffect, useId, useRef, useState } from "react";

import {
  deleteAssistantConversation,
  fetchAssistantHealth,
  getAssistantConversation,
  listAssistantConversations,
  sendAssistantMessage,
  submitAssistantConfirmation,
} from "@/services/assistant";
import type {
  AssistantConversationSummary,
  AssistantHealthStatus,
  AssistantPendingOperation,
  ChatUiMessage,
} from "@/types/assistant";
import { parseApiError } from "@/utils/apiError";
import { sanitizeAssistantContent } from "@/utils/assistantMessage";

const CONVERSATION_STORAGE_KEY = "sts.assistant.activeConversationId";

function readStoredConversationId(): string | null {
  try {
    return sessionStorage.getItem(CONVERSATION_STORAGE_KEY);
  } catch {
    return null;
  }
}

function persistConversationId(id: string | null): void {
  try {
    if (id) {
      sessionStorage.setItem(CONVERSATION_STORAGE_KEY, id);
    } else {
      sessionStorage.removeItem(CONVERSATION_STORAGE_KEY);
    }
  } catch {
    // ignore storage failures (private mode, etc.)
  }
}

function mapHistoryMessages(
  messages: Array<{ id: string; role: string; content: string }>,
): ChatUiMessage[] {
  return messages
    .filter((message) => message.role === "user" || message.role === "assistant")
    .map((message) => ({
      id: message.id,
      role: message.role as "user" | "assistant",
      content: sanitizeAssistantContent(message.content),
    }));
}

function makeId(prefix: string): string {
  return `${prefix}-${crypto.randomUUID()}`;
}

export type AssistantPanelLayout = "compact" | "maximized";

export function useAssistantChatState() {
  const baseId = useId();
  const [open, setOpen] = useState(false);
  const [panelLayout, setPanelLayout] = useState<AssistantPanelLayout>("compact");
  const [conversationId, setConversationId] = useState<string | null>(null);
  const [messages, setMessages] = useState<ChatUiMessage[]>([]);
  const [pendingOperation, setPendingOperation] = useState<AssistantPendingOperation | null>(
    null,
  );
  const [conversations, setConversations] = useState<AssistantConversationSummary[]>([]);
  const [conversationTitle, setConversationTitle] = useState<string | null>(null);
  const [health, setHealth] = useState<AssistantHealthStatus | null>(null);
  const [loading, setLoading] = useState(false);
  const [confirmLoading, setConfirmLoading] = useState(false);
  const [bootstrapping, setBootstrapping] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const inFlightRef = useRef(false);
  const confirmInFlightRef = useRef(false);
  const bootstrappedRef = useRef(false);

  const syncConversationFromServer = useCallback(async (id: string) => {
    const detail = await getAssistantConversation(id);
    setConversationId(detail.id);
    persistConversationId(detail.id);
    setMessages(mapHistoryMessages(detail.messages));
    setConversationTitle(detail.title || "Conversation");
    setPendingOperation(detail.pending_operation ?? null);
  }, []);

  useEffect(() => {
    if (typeof window !== "undefined" && window.matchMedia("(min-width: 1200px)").matches) {
      setOpen(true);
    }
  }, []);

  const refreshConversations = useCallback(async () => {
    const items = await listAssistantConversations();
    setConversations(items);
    return items;
  }, []);

  const loadConversation = useCallback(async (id: string) => {
    setLoading(true);
    setError(null);
    try {
      const detail = await getAssistantConversation(id);
      setConversationId(detail.id);
      persistConversationId(detail.id);
      setMessages(mapHistoryMessages(detail.messages));
      setConversationTitle(detail.title || "Conversation");
      setPendingOperation(detail.pending_operation ?? null);
    } catch (err) {
      setError(parseApiError(err).message || "Failed to load conversation.");
      persistConversationId(null);
    } finally {
      setLoading(false);
    }
  }, []);

  const bootstrap = useCallback(async (force = false) => {
    if (bootstrappedRef.current && !force) {
      return;
    }
    bootstrappedRef.current = true;
    setBootstrapping(true);
    setError(null);
    try {
      const healthStatus = await fetchAssistantHealth();
      setHealth(healthStatus);
      await refreshConversations().catch(() => []);

    } catch (err) {
      setError(parseApiError(err).message || "Could not reach the assistant.");
    } finally {
      setBootstrapping(false);
    }
  }, [refreshConversations]);

  const startNewConversation = useCallback(() => {
    setConversationId(null);
    persistConversationId(null);
    setConversationTitle(null);
    setMessages([]);
    setPendingOperation(null);
    setError(null);
  }, []);

  const removeConversation = useCallback(
    async (id: string) => {
      setError(null);
      try {
        await deleteAssistantConversation(id);
        setConversations((current) => current.filter((item) => item.id !== id));
        if (conversationId === id) {
          startNewConversation();
        }
      } catch (err) {
        setError(parseApiError(err).message || "Could not delete the conversation.");
      }
    },
    [conversationId, startNewConversation],
  );

  const sendMessage = useCallback(
    async (text: string) => {
      const trimmed = text.trim();
      if (!trimmed || inFlightRef.current) {
        return;
      }

      if (health && !health.enabled) {
        setError("The assistant is not enabled on this server.");
        return;
      }

      inFlightRef.current = true;
      setLoading(true);
      setError(null);

      const optimisticId = makeId(`${baseId}-user`);
      setMessages((current) => [
        ...current,
        { id: optimisticId, role: "user", content: trimmed },
      ]);

      try {
        const result = await sendAssistantMessage({
          message: trimmed,
          conversationId,
        });
        await syncConversationFromServer(result.conversation_id);
        const refreshed = await refreshConversations();
        const summary = refreshed.find((item) => item.id === result.conversation_id);
        if (summary?.title) {
          setConversationTitle(summary.title);
        }
      } catch (err) {
        setError(parseApiError(err).message || "The assistant is temporarily unavailable.");
        setMessages((current) => current.filter((message) => message.id !== optimisticId));
      } finally {
        setLoading(false);
        inFlightRef.current = false;
      }
    },
    [baseId, conversationId, health, refreshConversations, syncConversationFromServer],
  );

  const resolvePending = useCallback(
    async (decision: "approve" | "reject") => {
      if (!conversationId || confirmLoading || confirmInFlightRef.current) {
        return;
      }
      confirmInFlightRef.current = true;
      setConfirmLoading(true);
      setError(null);
      try {
        await submitAssistantConfirmation(conversationId, decision);
        await syncConversationFromServer(conversationId);
        void refreshConversations();
      } catch (err) {
        setError(parseApiError(err).message || "Could not update the pending operation.");
      } finally {
        setConfirmLoading(false);
        confirmInFlightRef.current = false;
      }
    },
    [confirmLoading, conversationId, refreshConversations, syncConversationFromServer],
  );

  const assistantReady =
    health?.enabled === true && health.knowledge_base_configured && health.vector_db_path_configured;

  const minimizePanel = useCallback(() => {
    setOpen(false);
    setPanelLayout("compact");
  }, []);

  const closePanel = useCallback(() => {
    minimizePanel();
  }, [minimizePanel]);

  const openPanel = useCallback(() => {
    setOpen(true);
  }, []);

  const toggleMaximizePanel = useCallback(() => {
    setPanelLayout((current) => (current === "maximized" ? "compact" : "maximized"));
    setOpen(true);
  }, []);

  const maximized = panelLayout === "maximized";

  return {
    open,
    setOpen,
    panelLayout,
    setPanelLayout,
    maximized,
    minimizePanel,
    closePanel,
    openPanel,
    toggleMaximizePanel,
    conversationId,
    conversationTitle,
    messages,
    pendingOperation,
    conversations,
    health,
    assistantReady,
    loading,
    confirmLoading,
    bootstrapping,
    error,
    sendMessage,
    resolvePending,
    loadConversation,
    startNewConversation,
    removeConversation,
    refreshConversations,
    bootstrap,
    clearError: () => setError(null),
  };
}