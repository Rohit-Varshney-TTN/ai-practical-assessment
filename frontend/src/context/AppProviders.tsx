import CssBaseline from "@mui/material/CssBaseline";
import { ThemeProvider } from "@mui/material/styles";
import type { ReactNode } from "react";

import { ThemeModeProvider, useThemeMode } from "@/context/ThemeModeContext";
import { darkTheme, lightTheme } from "@/theme/theme";

type AppProvidersProps = {
  children: ReactNode;
};

function ThemedApp({ children }: AppProvidersProps) {
  const { mode } = useThemeMode();

  return (
    <ThemeProvider theme={mode === "light" ? lightTheme : darkTheme}>
      <CssBaseline />
      {children}
    </ThemeProvider>
  );
}

export function AppProviders({ children }: AppProvidersProps) {
  return (
    <ThemeModeProvider>
      <ThemedApp>{children}</ThemedApp>
    </ThemeModeProvider>
  );
}
