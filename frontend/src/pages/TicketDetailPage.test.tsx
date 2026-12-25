import { screen } from "@testing-library/react";
import { delay, http, HttpResponse } from "msw";
import { describe, expect, it } from "vitest";

import TicketDetailPage from "@/pages/TicketDetailPage";
import { makeTicketDetail } from "@/test/factories";
import { apiUrl, errorBody } from "@/test/handlers";
import { renderWithProviders } from "@/test/render";
import { server } from "@/test/server";

const detailUrl = apiUrl("/api/v1/tickets/:ticketId/");

function renderPage(options: Parameters<typeof renderWithProviders>[1] = {}) {
  return renderWithProviders(<TicketDetailPage />, {
    route: "/tickets/ticket-1",
    path: "/tickets/:ticketId",
    authenticated: true,
    ...options,
  });
}

describe("TicketDetailPage", () => {
  it("shows a skeleton before the ticket resolves", async () => {
    server.use(
      http.get(detailUrl, async ({ params }) => {
        await delay(50);
        return HttpResponse.json(makeTicketDetail({ id: String(params.ticketId) }));
      }),
    );

    renderPage();

    expect(screen.queryByText("Login page returns 500")).not.toBeInTheDocument();
    expect(await screen.findByText("Login page returns 500")).toBeInTheDocument();
  });

  it("renders ticket details, an edit action and the comments section", async () => {
    renderPage();

    expect(await screen.findByRole("heading", { name: "Login page returns 500" })).toBeInTheDocument();
    expect(screen.getByText("Ticket #ticket-1")).toBeInTheDocument();
    expect(screen.getByRole("link", { name: /edit/i })).toBeInTheDocument();
    expect(screen.getByRole("heading", { name: "Comments" })).toBeInTheDocument();
    expect(await screen.findByText("No comments yet")).toBeInTheDocument();
  });

  it("updates ticket status from the workflow panel", async () => {
    const { user } = renderPage();

    await screen.findByRole("heading", { name: "Login page returns 500" });
    await user.click(screen.getByRole("button", { name: "Start progress" }));

    expect(await screen.findByText("Status updated to In Progress.")).toBeInTheDocument();
    expect(screen.queryByRole("button", { name: "Start progress" })).not.toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Mark resolved" })).toBeInTheDocument();
  });

  it("hides the edit action for tickets in a terminal state", async () => {
    server.use(
      http.get(detailUrl, ({ params }) =>
        HttpResponse.json(makeTicketDetail({ id: String(params.ticketId), status: "closed" })),
      ),
    );

    renderPage();

    await screen.findByRole("heading", { name: "Login page returns 500" });
    expect(screen.queryByRole("link", { name: /edit/i })).not.toBeInTheDocument();
  });

  it("shows a not-found error for a missing ticket", async () => {
    server.use(
      http.get(detailUrl, () =>
        HttpResponse.json(errorBody("NOT_FOUND", "Not found."), { status: 404 }),
      ),
    );

    renderPage();

    expect(await screen.findByText("Ticket not found")).toBeInTheDocument();
  });

  it("recovers from a load error via retry", async () => {
    server.use(
      http.get(detailUrl, () =>
        HttpResponse.json(errorBody("SERVER_ERROR", "Boom."), { status: 500 }),
      ),
    );

    const { user } = renderPage();

    expect(await screen.findByText("Unable to load ticket")).toBeInTheDocument();

    server.use(
      http.get(detailUrl, ({ params }) =>
        HttpResponse.json(makeTicketDetail({ id: String(params.ticketId) })),
      ),
    );
    await user.click(screen.getByRole("button", { name: "Retry" }));

    expect(await screen.findByRole("heading", { name: "Login page returns 500" })).toBeInTheDocument();
  });

  it("displays and dismisses a one-time success notice", async () => {
    const { user } = renderPage({
      state: {
        pageNotice: { severity: "success", message: "Ticket created successfully." },
      },
    });

    const notice = await screen.findByText("Ticket created successfully.");
    expect(notice).toBeInTheDocument();

    await user.click(screen.getByRole("button", { name: /close/i }));
    expect(screen.queryByText("Ticket created successfully.")).not.toBeInTheDocument();
  });
});
