import { ThemeProvider } from "@mui/material/styles";
import { render, type RenderOptions } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import type { ReactElement } from "react";
import { MemoryRouter, Route, Routes, useLocation } from "react-router-dom";

import { AuthProvider } from "@/context/AuthContext";
import { setTokens } from "@/services/auth/tokenStorage";
import { lightTheme } from "@/theme";
import { testTokens } from "@/test/handlers";

/** Surfaces the current location so tests can assert navigation side effects. */
function LocationDisplay() {
  const location = useLocation();
  return (
    <div data-testid="location-display">
      {location.pathname}
      {location.search}
    </div>
  );
}

type RenderWithProvidersOptions = {
  /** Initial history entry (path + optional query string). */
  route?: string;
  /** Route pattern the UI is mounted at (enables `useParams`). */
  path?: string;
  /** Optional router location state (e.g. a one-time page notice). */
  state?: unknown;
  /** Seed JWT tokens before rendering. */
  authenticated?: boolean;
  renderOptions?: Omit<RenderOptions, "wrapper">;
};

/**
 * Render a UI under the app's real providers: MUI theme + a routing context.
 *
 * A `userEvent` instance is returned pre-configured so interaction tests do not
 * repeat setup, and a hidden location display enables navigation assertions.
 */
export function renderWithProviders(
  ui: ReactElement,
  {
    route = "/",
    path = "*",
    state,
    authenticated = false,
    renderOptions,
  }: RenderWithProvidersOptions = {},
) {
  if (authenticated) {
    setTokens({ access: testTokens.access, refresh: testTokens.refresh });
  }

  const user = userEvent.setup();
  const [pathname, search] = route.split("?");
  const initialEntry =
    state === undefined
      ? route
      : { pathname, search: search ? `?${search}` : "", state };

  const result = render(
    <ThemeProvider theme={lightTheme}>
      <AuthProvider>
        <MemoryRouter initialEntries={[initialEntry]}>
          <Routes>
            <Route path={path} element={ui} />
          </Routes>
          <LocationDisplay />
        </MemoryRouter>
      </AuthProvider>
    </ThemeProvider>,
    renderOptions,
  );

  return { user, ...result };
}
