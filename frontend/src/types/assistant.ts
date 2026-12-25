export type AssistantHealthStatus = {
  enabled: boolean;
  knowledge_base_configured: boolean;
  vector_db_path_configured: boolean;
  llm_provider: string;
  llm_model: string;
};

export type AssistantMessageRole = "user" | "assistant" | "system";

export type AssistantCitation = {
  source: string;
  section: string;
};

export type AssistantPendingOperation = {
  tool_name: string;
  summary: string | null;
  status: string;
};

export type AssistantOperationOutcome = {
  status: string;
  tool_name?: string | null;
  ticket?: Record<string, unknown> | null;
};

export type AssistantChatResponse = {
  conversation_id: string;
  response: string;
  intent?: string | null;
  execution_outcomes?: string[];
  error_state?: string | null;
  citations?: AssistantCitation[];
  pending_operation?: AssistantPendingOperation | null;
  operation_outcome?: AssistantOperationOutcome | null;
};

export type AssistantConversationSummary = {
  id: string;
  title: string;
  status: string;
  updated_at: string;
  created_at: string;
  has_pending_operation: boolean;
  pending_operation?: AssistantPendingOperation | null;
};

export type AssistantConversationMessage = {
  id: string;
  role: AssistantMessageRole;
  content: string;
  created_at: string;
  referenced_ticket_ids: string[];
};

export type AssistantConversationDetail = AssistantConversationSummary & {
  messages: AssistantConversationMessage[];
};

export type ChatUiMessage = {
  id: string;
  role: "user" | "assistant";
  content: string;
  citations?: AssistantCitation[];
  pendingOperation?: AssistantPendingOperation | null;
  operationOutcome?: AssistantOperationOutcome | null;
  error?: string | null;
};