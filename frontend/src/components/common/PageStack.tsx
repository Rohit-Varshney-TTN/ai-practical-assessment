import Stack, { type StackProps } from "@mui/material/Stack";
import type { ReactNode } from "react";

type PageStackProps = {
  children: ReactNode;
} & StackProps;

/**
 * Consistent vertical rhythm for full-page layouts.
 */
export function PageStack({ children, spacing = 3, ...stackProps }: PageStackProps) {
  return (
    <Stack spacing={spacing} {...stackProps}>
      {children}
    </Stack>
  );
}
