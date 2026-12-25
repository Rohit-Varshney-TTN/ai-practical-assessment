import { screen, waitFor } from "@testing-library/react";
import { createMemoryRouter, RouterProvider } from "react-router-dom";
import { describe, expect, it } from "vitest";

import { DashboardPage } from "@/pages/DashboardPage";
import { renderWithProviders } from "@/test/render";

describe("DashboardPage", () => {
  it("renders KPI cards after analytics load", async () => {
    const router = createMemoryRouter(
      [
        {
          path: "/",
          element: <DashboardPage />,
        },
      ],
      { initialEntries: ["/"] },
    );

    renderWithProviders(<RouterProvider router={router} />, { authenticated: true });

    await waitFor(() => {
      expect(screen.getByText("Total")).toBeInTheDocument();
    });

    expect(screen.getByText("2")).toBeInTheDocument();
    expect(screen.getByText("Ticket velocity")).toBeInTheDocument();
    expect(screen.getByText("Live triage queue")).toBeInTheDocument();
  });
});