import CssBaseline from "@mui/material/CssBaseline";
import GlobalStyles from "@mui/material/GlobalStyles";
import { ThemeProvider } from "@mui/material/styles";
import type { ReactNode } from "react";

import { AuthProvider } from "@/context/AuthContext";
import { ThemeModeProvider, useThemeMode } from "@/context/ThemeModeContext";
import { darkTheme, globalStyles, lightTheme } from "@/theme";

type AppProvidersProps = {
  children: ReactNode;
};

function ThemedApp({ children }: AppProvidersProps) {
  const { mode } = useThemeMode();
  const theme = mode === "light" ? lightTheme : darkTheme;

  return (
    <ThemeProvider theme={theme}>
      <CssBaseline />
      <GlobalStyles styles={globalStyles(theme)} />
      {children}
    </ThemeProvider>
  );
}

export function AppProviders({ children }: AppProvidersProps) {
  return (
    <ThemeModeProvider>
      <AuthProvider>
        <ThemedApp>{children}</ThemedApp>
      </AuthProvider>
    </ThemeModeProvider>
  );
}
