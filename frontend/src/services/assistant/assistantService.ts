import { httpClient } from "@/services/httpClient";
import { apiPaths } from "@/services/api/constants";
import type {
  AssistantChatResponse,
  AssistantConversationDetail,
  AssistantConversationSummary,
  AssistantHealthStatus,
} from "@/types/assistant";
import { appEnv } from "@/utils/env";

const ASSISTANT_TIMEOUT_MS = Math.max(appEnv.apiTimeoutMs, 60_000);

export async function fetchAssistantHealth(): Promise<AssistantHealthStatus> {
  const response = await httpClient.get<AssistantHealthStatus>(apiPaths.assistant.health);
  return response.data;
}

export type SendChatPayload = {
  message: string;
  conversationId?: string | null;
};

export async function sendAssistantMessage(
  payload: SendChatPayload,
): Promise<AssistantChatResponse> {
  const response = await httpClient.post<AssistantChatResponse>(
    apiPaths.assistant.chat,
    {
      message: payload.message,
      conversation_id: payload.conversationId ?? undefined,
    },
    { timeout: ASSISTANT_TIMEOUT_MS },
  );
  return response.data;
}

export async function listAssistantConversations(): Promise<AssistantConversationSummary[]> {
  const response = await httpClient.get<AssistantConversationSummary[]>(
    apiPaths.assistant.conversations,
  );
  return response.data;
}

export async function getAssistantConversation(
  conversationId: string,
): Promise<AssistantConversationDetail> {
  const response = await httpClient.get<AssistantConversationDetail>(
    apiPaths.assistant.conversation(conversationId),
  );
  return response.data;
}

export async function deleteAssistantConversation(conversationId: string): Promise<void> {
  await httpClient.delete(apiPaths.assistant.conversation(conversationId));
}

export async function submitAssistantConfirmation(
  conversationId: string,
  decision: "approve" | "reject",
): Promise<AssistantChatResponse> {
  const response = await httpClient.post<AssistantChatResponse>(
    apiPaths.assistant.confirmation(conversationId),
    { decision },
    { timeout: ASSISTANT_TIMEOUT_MS },
  );
  return response.data;
}