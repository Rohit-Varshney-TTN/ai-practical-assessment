import type { Theme } from "@mui/material/styles";

/**
 * Additional global styles applied on top of MUI CssBaseline.
 */
export function globalStyles(theme: Theme) {
  return {
    html: {
      scrollBehavior: "smooth",
    },
    "#root": {
      minHeight: "100vh",
    },
    a: {
      color: "inherit",
      textDecorationColor: theme.palette.mode === "light" ? "rgba(21, 101, 192, 0.4)" : "rgba(59, 130, 246, 0.45)",
    },
    ":focus-visible": {
      outline: `2px solid ${theme.palette.primary.main}`,
      outlineOffset: 3,
      borderRadius: 4,
    },
    "::selection": {
      backgroundColor:
        theme.palette.mode === "light"
          ? "rgba(21, 101, 192, 0.22)"
          : "rgba(59, 130, 246, 0.35)",
      color: theme.palette.text.primary,
    },
  };
}