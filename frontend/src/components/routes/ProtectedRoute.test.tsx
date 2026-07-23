import { screen, waitFor } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { Route, Routes } from "react-router-dom";

import { ProtectedRoute } from "@/components/routes/ProtectedRoute";
import { paths } from "@/routes/paths";
import { renderWithProviders } from "@/test/render";

function ProtectedContent() {
  return <div>Protected content</div>;
}

function renderProtectedRoute(authenticated = false) {
  return renderWithProviders(
    <Routes>
      <Route path={paths.login} element={<div>Login page</div>} />
      <Route element={<ProtectedRoute />}>
        <Route path={paths.tickets} element={<ProtectedContent />} />
      </Route>
    </Routes>,
    {
      route: paths.tickets,
      path: "*",
      authenticated,
    },
  );
}

describe("ProtectedRoute", () => {
  it("redirects unauthenticated users to the login page", async () => {
    renderProtectedRoute(false);

    await waitFor(() => {
      expect(screen.getByTestId("location-display")).toHaveTextContent(paths.login);
    });
    expect(screen.getByText("Login page")).toBeInTheDocument();
  });

  it("renders child routes for authenticated users", async () => {
    renderProtectedRoute(true);

    expect(await screen.findByText("Protected content")).toBeInTheDocument();
  });
});
