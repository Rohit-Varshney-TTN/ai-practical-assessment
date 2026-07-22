import TableCell from "@mui/material/TableCell";
import TableRow from "@mui/material/TableRow";
import Typography from "@mui/material/Typography";

type TableEmptyStateProps = {
  colSpan: number;
  title: string;
  description?: string;
};

export function TableEmptyState({
  colSpan,
  title,
  description,
}: TableEmptyStateProps) {
  return (
    <TableRow>
      <TableCell colSpan={colSpan} sx={{ py: 6 }}>
        <Typography variant="subtitle1" align="center" gutterBottom>
          {title}
        </Typography>
        {description ? (
          <Typography variant="body2" color="text.secondary" align="center">
            {description}
          </Typography>
        ) : null}
      </TableCell>
    </TableRow>
  );
}
