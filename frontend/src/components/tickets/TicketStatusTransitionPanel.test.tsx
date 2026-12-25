import { screen, waitFor } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

import { TicketStatusTransitionPanel } from "@/components/tickets/TicketStatusTransitionPanel";
import { renderWithProviders } from "@/test/render";

describe("TicketStatusTransitionPanel", () => {
  it("shows allowed actions for an open ticket", () => {
    renderWithProviders(
      <TicketStatusTransitionPanel
        ticketId="ticket-1"
        status="open"
        onTransitioned={vi.fn()}
      />,
      { authenticated: true },
    );

    expect(screen.getByRole("button", { name: "Start progress" })).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Cancel ticket" })).toBeInTheDocument();
  });

  it("transitions status on action and notifies parent", async () => {
    const onTransitioned = vi.fn();
    const { user } = renderWithProviders(
      <TicketStatusTransitionPanel
        ticketId="ticket-1"
        status="open"
        onTransitioned={onTransitioned}
      />,
      { authenticated: true },
    );

    await user.click(screen.getByRole("button", { name: "Start progress" }));

    await waitFor(() => expect(onTransitioned).toHaveBeenCalledWith("in_progress"));
  });

  it("requires confirmation before cancelling a ticket", async () => {
    const onTransitioned = vi.fn();
    const { user } = renderWithProviders(
      <TicketStatusTransitionPanel
        ticketId="ticket-1"
        status="open"
        onTransitioned={onTransitioned}
      />,
      { authenticated: true },
    );

    await user.click(screen.getByRole("button", { name: "Cancel ticket" }));
    expect(screen.getByRole("dialog", { name: "Cancel this ticket?" })).toBeInTheDocument();

    await user.click(screen.getByRole("button", { name: "Cancel ticket" }));

    await waitFor(() => expect(onTransitioned).toHaveBeenCalledWith("cancelled"));
  });
});