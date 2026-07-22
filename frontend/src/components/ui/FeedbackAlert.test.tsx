import { screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

import { FeedbackAlert } from "@/components/ui/FeedbackAlert";
import { renderWithProviders } from "@/test/render";

describe("FeedbackAlert", () => {
  it("renders the message inside a polite live region", () => {
    renderWithProviders(<FeedbackAlert severity="success" message="Saved." />);

    const alert = screen.getByRole("status");
    expect(alert).toHaveTextContent("Saved.");
    expect(alert).toHaveAttribute("aria-live", "polite");
  });

  it("renders an optional title", () => {
    renderWithProviders(
      <FeedbackAlert severity="info" title="Heads up" message="Details here." />,
    );

    expect(screen.getByText("Heads up")).toBeInTheDocument();
    expect(screen.getByText("Details here.")).toBeInTheDocument();
  });

  it("invokes onClose when the dismiss button is clicked", async () => {
    const onClose = vi.fn();
    const { user } = renderWithProviders(
      <FeedbackAlert severity="warning" message="Careful." onClose={onClose} />,
    );

    await user.click(screen.getByRole("button", { name: /close/i }));

    expect(onClose).toHaveBeenCalledTimes(1);
  });

  it("omits the dismiss button when no onClose is provided", () => {
    renderWithProviders(<FeedbackAlert severity="error" message="Boom." />);

    expect(screen.queryByRole("button", { name: /close/i })).not.toBeInTheDocument();
  });
});
