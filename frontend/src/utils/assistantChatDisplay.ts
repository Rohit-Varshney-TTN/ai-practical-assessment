import type { AssistantPendingOperation, ChatUiMessage } from "@/types/assistant";

/** Server-side turns recorded when using Approve/Reject buttons (not typed by the user). */
const SYNTHETIC_CONFIRMATION_USER_MESSAGES = new Set([
  "yes, i confirm this operation.",
  "no, cancel this operation.",
]);

export function isSyntheticConfirmationUserMessage(content: string): boolean {
  return SYNTHETIC_CONFIRMATION_USER_MESSAGES.has(content.trim().toLowerCase());
}

const CONFIRM_FOOTER_MARKER = "reply **yes** to confirm";

export function compactConfirmationAssistantMessage(content: string): string {
  const lower = content.toLowerCase();
  const markerIndex = lower.indexOf(CONFIRM_FOOTER_MARKER);
  if (markerIndex === -1) {
    return content;
  }
  const summary = content.slice(0, markerIndex).trim();
  return summary || "Review the confirmation below and choose Approve or Reject.";
}

/**
 * Messages for the thread: hide API-only user lines and shorten duplicate confirm text when the pending card is shown.
 */
export function prepareAssistantThreadMessages(
  messages: ChatUiMessage[],
  pendingOperation: AssistantPendingOperation | null,
): ChatUiMessage[] {
  const filtered = messages.filter(
    (message) =>
      !(message.role === "user" && isSyntheticConfirmationUserMessage(message.content)),
  );

  if (!pendingOperation) {
    return filtered;
  }

  let lastAssistantIndex = -1;
  for (let index = filtered.length - 1; index >= 0; index -= 1) {
    if (filtered[index].role === "assistant") {
      lastAssistantIndex = index;
      break;
    }
  }
  if (lastAssistantIndex === -1) {
    return filtered;
  }

  return filtered.map((message, index) => {
    if (index !== lastAssistantIndex) {
      return message;
    }
    return {
      ...message,
      content: compactConfirmationAssistantMessage(message.content),
    };
  });
}