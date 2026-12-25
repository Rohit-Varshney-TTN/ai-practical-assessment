import { createContext, useContext, type ReactNode } from "react";

import { useAssistantChatState } from "@/hooks/useAssistantChat";

type AssistantChatContextValue = ReturnType<typeof useAssistantChatState>;

const AssistantChatContext = createContext<AssistantChatContextValue | null>(null);

export function AssistantChatProvider({ children }: { children: ReactNode }) {
  const value = useAssistantChatState();
  return <AssistantChatContext.Provider value={value}>{children}</AssistantChatContext.Provider>;
}

export function useAssistantChat(): AssistantChatContextValue {
  const context = useContext(AssistantChatContext);
  if (context === null) {
    throw new Error("useAssistantChat must be used within AssistantChatProvider");
  }
  return context;
}