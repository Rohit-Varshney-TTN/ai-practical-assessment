import { screen, waitFor } from "@testing-library/react";
import { http, HttpResponse } from "msw";
import { describe, expect, it } from "vitest";

import { AssistantChatWidget } from "@/components/assistant/AssistantChatPanel";
import { AssistantChatProvider } from "@/context/AssistantChatContext";
import { apiUrl } from "@/test/handlers";
import { renderWithProviders } from "@/test/render";
import { server } from "@/test/server";

const defaultAssistantHealth = {
  enabled: true,
  knowledge_base_configured: true,
  vector_db_path_configured: true,
  llm_provider: "stub",
  llm_model: "stub",
};

describe("AssistantChatWidget", () => {
  it("opens the panel and sends a message", async () => {
    server.use(
      http.get(apiUrl("/api/v1/assistant/health/"), () =>
        HttpResponse.json(defaultAssistantHealth),
      ),
      http.get(apiUrl("/api/v1/assistant/conversations/"), () => HttpResponse.json([])),
      http.post(apiUrl("/api/v1/assistant/chat/"), async () =>
        HttpResponse.json({
          conversation_id: "11111111-1111-1111-1111-111111111111",
          response: "Here is the SLA policy.",
          citations: [{ source: "sla.md", section: "SLA" }],
        }),
      ),
    );

    const { user } = renderWithProviders(
      <AssistantChatProvider>
        <AssistantChatWidget />
      </AssistantChatProvider>,
      { authenticated: true },
    );

    const openButton = screen.queryByRole("button", { name: /open support assistant/i });
    if (openButton) {
      await user.click(openButton);
    }

    await waitFor(() => {
      expect(screen.queryByText(/connecting/i)).not.toBeInTheDocument();
    });

    const input = await screen.findByPlaceholderText(/ask about policies or your tickets/i);
    await user.type(input, "What is the SLA policy?");

    const sendButton = screen.getByRole("button", { name: /send message/i });
    await waitFor(() => {
      expect(sendButton).toBeEnabled();
    });
    await user.click(sendButton);

    await waitFor(() => {
      expect(screen.getByText("Here is the SLA policy.")).toBeInTheDocument();
    });
  });
});