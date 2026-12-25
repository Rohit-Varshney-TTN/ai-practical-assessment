import { alpha, createTheme, type PaletteMode, type ThemeOptions } from "@mui/material/styles";

const fontFamily = [
  '"Plus Jakarta Sans"',
  '"Segoe UI"',
  "Roboto",
  '"Helvetica Neue"',
  "Arial",
  "sans-serif",
].join(",");

function sharedTypography(): ThemeOptions["typography"] {
  return {
    fontFamily,
    h4: {
      fontWeight: 800,
      letterSpacing: "-0.02em",
      lineHeight: 1.2,
    },
    h5: {
      fontWeight: 700,
      letterSpacing: "-0.01em",
    },
    h6: {
      fontWeight: 700,
      letterSpacing: "-0.01em",
    },
    subtitle1: {
      fontWeight: 600,
    },
    subtitle2: {
      fontWeight: 600,
    },
    button: {
      textTransform: "none",
      fontWeight: 600,
      letterSpacing: "0.01em",
    },
    overline: {
      fontWeight: 700,
      letterSpacing: "0.08em",
    },
  };
}

function buildPalette(mode: PaletteMode): ThemeOptions["palette"] {
  if (mode === "light") {
    return {
      mode: "light",
      primary: {
        main: "#1565c0",
        light: "#42a5f5",
        dark: "#0d47a1",
        contrastText: "#ffffff",
      },
      secondary: {
        main: "#00897b",
        light: "#4db6ac",
        dark: "#00695c",
        contrastText: "#ffffff",
      },
      success: {
        main: "#2e7d32",
      },
      warning: {
        main: "#ed6c02",
      },
      error: {
        main: "#d32f2f",
      },
      info: {
        main: "#0288d1",
      },
      background: {
        default: "#eef2f7",
        paper: "#ffffff",
      },
      text: {
        primary: "#0f172a",
        secondary: "#475569",
      },
      divider: alpha("#64748b", 0.18),
    };
  }

  return {
    mode: "dark",
    primary: {
      main: "#1d4ed8",
      light: "#3b82f6",
      dark: "#1e3a8a",
      contrastText: "#ffffff",
    },
    secondary: {
      main: "#14b8a6",
      light: "#2dd4bf",
      dark: "#0f766e",
      contrastText: "#0f172a",
    },
    success: {
      main: "#4ade80",
    },
    warning: {
      main: "#fb923c",
    },
    error: {
      main: "#f87171",
    },
    info: {
      main: "#38bdf8",
    },
    background: {
      default: "#0b1120",
      paper: "#141c2e",
    },
    text: {
      primary: "#e8edf7",
      secondary: "#94a3b8",
    },
    divider: alpha("#94a3b8", 0.16),
  };
}

function buildComponents(mode: PaletteMode): ThemeOptions["components"] {
  const isLight = mode === "light";
  const paperBg = isLight ? alpha("#ffffff", 0.82) : alpha("#141c2e", 0.86);
  const outlineBorder = isLight ? alpha("#64748b", 0.22) : alpha("#94a3b8", 0.2);

  return {
    MuiCssBaseline: {
      styleOverrides: (theme) => ({
        body: {
          backgroundColor: theme.palette.background.default,
          backgroundImage: isLight
            ? `radial-gradient(ellipse 120% 80% at 0% -20%, ${alpha(theme.palette.primary.main, 0.09)}, transparent 55%),
               radial-gradient(ellipse 90% 60% at 100% 0%, ${alpha(theme.palette.secondary.main, 0.08)}, transparent 50%),
               linear-gradient(180deg, #eef2f7 0%, #e8eef6 100%)`
            : `radial-gradient(ellipse 100% 70% at 0% -10%, ${alpha("#3b82f6", 0.14)}, transparent 50%),
               radial-gradient(ellipse 80% 50% at 100% 10%, ${alpha("#14b8a6", 0.1)}, transparent 45%),
               linear-gradient(180deg, #0b1120 0%, #0a0f1a 100%)`,
          backgroundAttachment: "fixed",
        },
      }),
    },
    MuiButton: {
      defaultProps: {
        disableElevation: true,
      },
      styleOverrides: {
        root: {
          borderRadius: 10,
          paddingInline: 16,
        },
        containedPrimary: ({ theme }) => ({
          boxShadow: `0 8px 20px ${alpha(theme.palette.primary.main, 0.28)}`,
          "&:hover": {
            boxShadow: `0 10px 24px ${alpha(theme.palette.primary.main, 0.34)}`,
          },
        }),
        outlined: {
          borderWidth: 1.5,
          "&:hover": {
            borderWidth: 1.5,
          },
        },
      },
    },
    MuiPaper: {
      defaultProps: {
        elevation: 0,
      },
      styleOverrides: {
        root: {
          backgroundImage: "none",
        },
        outlined: {
          borderColor: outlineBorder,
        },
      },
    },
    MuiAppBar: {
      styleOverrides: {
        colorDefault: {
          backgroundColor: paperBg,
          backdropFilter: "blur(12px)",
          borderBottom: `1px solid ${outlineBorder}`,
        },
      },
    },
    MuiDrawer: {
      styleOverrides: {
        paper: {
          backgroundImage: "none",
        },
      },
    },
    MuiChip: {
      styleOverrides: {
        root: {
          fontWeight: 600,
        },
        outlined: {
          borderWidth: 1.5,
        },
      },
    },
    MuiTableCell: {
      styleOverrides: {
        head: {
          fontWeight: 700,
          fontSize: "0.72rem",
          letterSpacing: "0.06em",
          textTransform: "uppercase",
          color: isLight ? "#64748b" : "#94a3b8",
          backgroundColor: isLight ? alpha("#f8fafc", 0.9) : alpha("#0f172a", 0.55),
        },
      },
    },
    MuiToggleButton: {
      styleOverrides: {
        root: {
          textTransform: "none",
          fontWeight: 600,
          borderColor: outlineBorder,
          "&.Mui-selected": {
            fontWeight: 700,
          },
        },
      },
    },
    MuiTextField: {
      defaultProps: {
        variant: "outlined",
      },
    },
    MuiOutlinedInput: {
      styleOverrides: {
        root: {
          borderRadius: 10,
          backgroundColor: isLight ? alpha("#ffffff", 0.9) : alpha("#0f172a", 0.35),
          "&:hover .MuiOutlinedInput-notchedOutline": {
            borderColor: isLight ? alpha("#1565c0", 0.45) : alpha("#3b82f6", 0.5),
          },
        },
        notchedOutline: {
          borderColor: outlineBorder,
        },
      },
    },
    MuiAlert: {
      styleOverrides: {
        root: {
          borderRadius: 12,
        },
      },
    },
    MuiMenu: {
      styleOverrides: {
        paper: {
          borderRadius: 12,
          border: `1px solid ${outlineBorder}`,
          marginTop: 6,
        },
      },
    },
    MuiAvatar: {
      styleOverrides: {
        root: {
          fontWeight: 700,
        },
      },
    },
  };
}

function createAppTheme(mode: PaletteMode) {
  return createTheme({
    palette: buildPalette(mode),
    typography: sharedTypography(),
    shape: {
      borderRadius: 12,
    },
    shadows: [
      "none",
      isLightShadow(mode, 0.04),
      isLightShadow(mode, 0.06),
      isLightShadow(mode, 0.08),
      isLightShadow(mode, 0.1),
      isLightShadow(mode, 0.12),
      ...Array(19).fill(isLightShadow(mode, 0.14)),
    ] as ThemeOptions["shadows"],
    components: buildComponents(mode),
  });
}

function isLightShadow(mode: PaletteMode, opacity: number): string {
  const color = mode === "light" ? `15, 23, 42` : `0, 0, 0`;
  return `0 6px 20px rgba(${color}, ${opacity})`;
}

export const lightTheme = createAppTheme("light");
export const darkTheme = createAppTheme("dark");