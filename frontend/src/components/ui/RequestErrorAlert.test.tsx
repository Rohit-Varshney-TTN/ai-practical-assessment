import { screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

import { RequestErrorAlert } from "@/components/ui/RequestErrorAlert";
import { renderWithProviders } from "@/test/render";
import { ApiError } from "@/utils/apiError";

describe("RequestErrorAlert", () => {
  it("renders as an alert with the error code and message", () => {
    const error = new ApiError("Server exploded.", { code: "SERVER_ERROR", status: 500 });
    renderWithProviders(<RequestErrorAlert error={error} onRetry={vi.fn()} />);

    const alert = screen.getByRole("alert");
    expect(alert).toHaveTextContent("Something went wrong");
    expect(alert).toHaveTextContent("Server exploded.");
    expect(alert).toHaveTextContent("Code: SERVER_ERROR");
  });

  it("shows an auth-specific title and message for 401 responses", () => {
    const error = new ApiError("Unauthorized", { code: "NOT_AUTHENTICATED", status: 401 });
    renderWithProviders(<RequestErrorAlert error={error} onRetry={vi.fn()} />);

    expect(screen.getByText("Authentication required")).toBeInTheDocument();
    expect(screen.getByText(/session has expired/i)).toBeInTheDocument();
  });

  it("prefers explicit title and message overrides", () => {
    const error = new ApiError("raw", { code: "NOT_FOUND", status: 404 });
    renderWithProviders(
      <RequestErrorAlert
        error={error}
        onRetry={vi.fn()}
        title="Ticket not found"
        message="It may have been removed."
      />,
    );

    expect(screen.getByText("Ticket not found")).toBeInTheDocument();
    expect(screen.getByText("It may have been removed.")).toBeInTheDocument();
  });

  it("invokes onRetry when the retry button is pressed", async () => {
    const onRetry = vi.fn();
    const error = new ApiError("Network error", { code: "NETWORK_ERROR", status: 0 });
    const { user } = renderWithProviders(
      <RequestErrorAlert error={error} onRetry={onRetry} />,
    );

    await user.click(screen.getByRole("button", { name: "Retry" }));

    expect(onRetry).toHaveBeenCalledTimes(1);
  });
});
