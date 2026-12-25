import { describe, expect, it } from "vitest";

import type { ChatUiMessage } from "@/types/assistant";

import {
  compactConfirmationAssistantMessage,
  isSyntheticConfirmationUserMessage,
  prepareAssistantThreadMessages,
} from "./assistantChatDisplay";

describe("assistantChatDisplay", () => {
  it("detects synthetic confirmation user lines", () => {
    expect(isSyntheticConfirmationUserMessage("No, cancel this operation.")).toBe(true);
    expect(isSyntheticConfirmationUserMessage("Create a ticket")).toBe(false);
  });

  it("strips duplicate yes/no footer when pending card is active", () => {
    const messages: ChatUiMessage[] = [
      { id: "1", role: "user", content: "Create a ticket" },
      {
        id: "2",
        role: "assistant",
        content: "Create ticket\n\nReply **yes** to confirm or **no** to cancel.",
      },
    ];
    const pending = { summary: "Create ticket", status: "awaiting_confirmation" };
    const prepared = prepareAssistantThreadMessages(messages, pending);
    expect(prepared[1].content).toBe("Create ticket");
    expect(prepared[1].content).not.toMatch(/reply \*\*yes\*\*/i);
  });

  it("compactConfirmationAssistantMessage keeps summary only", () => {
    expect(
      compactConfirmationAssistantMessage("Summary line\n\nReply **yes** to confirm or **no** to cancel."),
    ).toBe("Summary line");
  });
});