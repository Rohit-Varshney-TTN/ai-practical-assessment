import { screen, waitFor } from "@testing-library/react";
import { describe, expect, it } from "vitest";

import LoginPage from "@/pages/LoginPage";
import { paths } from "@/routes/paths";
import { renderWithProviders } from "@/test/render";

describe("LoginPage", () => {
  it("renders the sign-in form", () => {
    renderWithProviders(<LoginPage />, { route: paths.login, path: paths.login });

    expect(screen.getByText(/sign in with your company account/i)).toBeInTheDocument();
    expect(screen.getByLabelText("Email")).toBeInTheDocument();
    expect(screen.getByLabelText("Password")).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Sign in" })).toBeInTheDocument();
  });

  it("signs in and redirects to the ticket list", async () => {
    const { user } = renderWithProviders(<LoginPage />, {
      route: paths.login,
      path: paths.login,
    });

    await user.type(screen.getByLabelText("Email"), "alice@company.com");
    await user.type(screen.getByLabelText("Password"), "ChangeMe123!");
    await user.click(screen.getByRole("button", { name: "Sign in" }));

    await waitFor(() => {
      expect(screen.getByTestId("location-display")).toHaveTextContent(paths.tickets);
    });
  });

  it("shows a validation error for invalid credentials", async () => {
    const { user } = renderWithProviders(<LoginPage />, {
      route: paths.login,
      path: paths.login,
    });

    await user.type(screen.getByLabelText("Email"), "alice@company.com");
    await user.type(screen.getByLabelText("Password"), "wrong-password");
    await user.click(screen.getByRole("button", { name: "Sign in" }));

    expect(await screen.findByRole("alert")).toHaveTextContent(/invalid email or password/i);
  });
});
