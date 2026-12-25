import Box from "@mui/material/Box";
import Table from "@mui/material/Table";
import TableContainer from "@mui/material/TableContainer";
import type { ReactNode } from "react";

type DataTableProps = {
  children: ReactNode;
  "aria-label": string;
};

/**
 * Responsive table wrapper with horizontal scroll on narrow viewports.
 */
export function DataTable({ children, "aria-label": ariaLabel }: DataTableProps) {
  return (
    <TableContainer
      component={Box}
      sx={{
        border: 1,
        borderColor: "divider",
        borderRadius: 1.5,
        overflowX: "auto",
        bgcolor: "background.paper",
      }}
    >
      <Table aria-label={ariaLabel} sx={{ minWidth: 720 }}>
        {children}
      </Table>
    </TableContainer>
  );
}
