import type { Theme } from "@mui/material/styles";

/**
 * Additional global styles applied on top of MUI CssBaseline.
 */
export function globalStyles(theme: Theme) {
  return {
    "*, *::before, *::after": {
      boxSizing: "border-box",
    },
    html: {
      scrollBehavior: "smooth",
    },
    body: {
      backgroundColor: theme.palette.background.default,
      color: theme.palette.text.primary,
    },
    "#root": {
      minHeight: "100vh",
    },
    a: {
      color: "inherit",
    },
    ":focus-visible": {
      outline: `2px solid ${theme.palette.primary.main}`,
      outlineOffset: 2,
    },
  };
}
