import { screen, waitFor } from "@testing-library/react";
import { delay, http, HttpResponse } from "msw";
import { describe, expect, it, vi } from "vitest";

import TicketListPage from "@/pages/TicketListPage";
import { exportTicketsCsv } from "@/services/tickets";
import { makeTicket, paginate } from "@/test/factories";
import { apiUrl, errorBody } from "@/test/handlers";
import { renderWithProviders } from "@/test/render";
import { server } from "@/test/server";
import { ApiError } from "@/utils/apiError";

// The CSV export uses an XHR `blob` response type, which the MSW/jsdom XHR
// bridge cannot serialise. Mock only that service function; every other call
// still flows through the real service + MSW stack.
vi.mock("@/services/tickets", async (importOriginal) => {
  const actual = await importOriginal<typeof import("@/services/tickets")>();
  return { ...actual, exportTicketsCsv: vi.fn() };
});

const ticketsUrl = apiUrl("/api/v1/tickets/");

function renderPage(route = "/tickets") {
  return renderWithProviders(<TicketListPage />, {
    route,
    path: "/tickets",
    authenticated: true,
  });
}

describe("TicketListPage", () => {
  it("renders tickets returned by the API", async () => {
    renderPage();

    expect(await screen.findByText("Login page returns 500")).toBeInTheDocument();
    expect(screen.getByText("Dashboard chart is empty")).toBeInTheDocument();
    expect(screen.getByRole("link", { name: "New ticket" })).toBeInTheDocument();
  });

  it("shows a loading indicator before tickets resolve", async () => {
    server.use(
      http.get(ticketsUrl, async () => {
        await delay(50);
        return HttpResponse.json(paginate([makeTicket()]));
      }),
    );

    const { container } = renderPage();

    expect(container.querySelector('[aria-busy="true"]')).not.toBeNull();
    await screen.findByText("Login page returns 500");
    await waitFor(() =>
      expect(container.querySelector('[aria-busy="true"]')).toBeNull(),
    );
  });

  it("narrows the list when My tickets is selected", async () => {
    const { user } = renderPage();

    await screen.findByText("Login page returns 500");
    expect(screen.getByText("Dashboard chart is empty")).toBeInTheDocument();

    await user.click(screen.getByRole("button", { name: "My tickets" }));

    await waitFor(() =>
      expect(screen.getByTestId("location-display")).toHaveTextContent("scope=mine"),
    );
    await waitFor(() =>
      expect(screen.queryByText("Dashboard chart is empty")).not.toBeInTheDocument(),
    );
    expect(screen.getByText(/Ticket queue · My tickets/i)).toBeInTheDocument();
  });

  it("shows the default empty state when there are no tickets", async () => {
    server.use(http.get(ticketsUrl, () => HttpResponse.json(paginate([]))));

    renderPage();

    expect(await screen.findByText("No tickets found")).toBeInTheDocument();
    expect(
      screen.getByText("There are no tickets to display yet."),
    ).toBeInTheDocument();
  });

  it("shows a scope-specific empty state for My tickets with no results", async () => {
    server.use(http.get(ticketsUrl, () => HttpResponse.json(paginate([]))));

    renderPage("/tickets?scope=mine");

    expect(await screen.findByText("You have not created any tickets yet.")).toBeInTheDocument();
  });

  it("shows a filter-specific empty state when filters are active", async () => {
    server.use(http.get(ticketsUrl, () => HttpResponse.json(paginate([]))));

    renderPage("/tickets?status=open");

    expect(
      await screen.findByText("No tickets match your search or filters."),
    ).toBeInTheDocument();
  });

  it("renders an error state with a retry that recovers", async () => {
    server.use(
      http.get(ticketsUrl, () =>
        HttpResponse.json(errorBody("SERVER_ERROR", "Boom."), { status: 500 }),
      ),
    );

    const { user } = renderPage();

    expect(await screen.findByText("Unable to load tickets")).toBeInTheDocument();

    server.use(http.get(ticketsUrl, () => HttpResponse.json(paginate([makeTicket()]))));
    await user.click(screen.getByRole("button", { name: "Retry" }));

    expect(await screen.findByText("Login page returns 500")).toBeInTheDocument();
  });

  it("moves to the next page and reflects it in the URL", async () => {
    server.use(
      http.get(ticketsUrl, () =>
        HttpResponse.json(paginate([makeTicket()], { count: 40, next: "next-url" })),
      ),
    );

    const { user } = renderPage();

    await screen.findByText("Login page returns 500");
    await user.click(screen.getByRole("button", { name: /go to next page/i }));

    await waitFor(() =>
      expect(screen.getByTestId("location-display")).toHaveTextContent("page=2"),
    );
  });

  it("exports the current results and reports success", async () => {
    vi.mocked(exportTicketsCsv).mockResolvedValue({
      blob: new Blob(["id,title\nticket-1,Login page returns 500\n"], { type: "text/csv" }),
      filename: "my-tickets.csv",
    });

    const { user } = renderPage();

    await screen.findByText("Login page returns 500");
    await user.click(screen.getByRole("button", { name: "Export CSV" }));

    expect(await screen.findByText("Export complete.")).toBeInTheDocument();
    expect(exportTicketsCsv).toHaveBeenCalledTimes(1);
  });

  it("reports a friendly message when export is rate limited", async () => {
    vi.mocked(exportTicketsCsv).mockRejectedValue(
      new ApiError("Too many requests.", { code: "THROTTLED", status: 429 }),
    );

    const { user } = renderPage();

    await screen.findByText("Login page returns 500");
    await user.click(screen.getByRole("button", { name: "Export CSV" }));

    expect(
      await screen.findByText("Too many export requests. Try again later."),
    ).toBeInTheDocument();
  });
});
