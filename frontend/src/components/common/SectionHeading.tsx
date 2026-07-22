import Typography from "@mui/material/Typography";
import type { ReactNode } from "react";

type SectionHeadingProps = {
  children: ReactNode;
  id?: string;
};

export function SectionHeading({ children, id }: SectionHeadingProps) {
  return (
    <Typography variant="h6" component="h2" id={id} gutterBottom>
      {children}
    </Typography>
  );
}
