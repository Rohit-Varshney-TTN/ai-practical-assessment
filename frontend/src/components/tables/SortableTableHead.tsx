import TableCell from "@mui/material/TableCell";
import TableHead from "@mui/material/TableHead";
import TableRow from "@mui/material/TableRow";
import TableSortLabel from "@mui/material/TableSortLabel";

export type SortDirection = "asc" | "desc";

export type SortableColumn<TField extends string> = {
  id: TField;
  label: string;
  sortable?: boolean;
  align?: "left" | "right" | "center";
  width?: string | number;
};

type SortableTableHeadProps<TField extends string> = {
  columns: SortableColumn<TField>[];
  orderBy: TField;
  order: SortDirection;
  onSort: (field: TField) => void;
};

function toOrderingValue<TField extends string>(
  field: TField,
  order: SortDirection,
): string {
  return order === "desc" ? `-${field}` : field;
}

export function orderingToSortState(
  ordering: string,
): { orderBy: string; order: SortDirection } {
  const isDesc = ordering.startsWith("-");
  const orderBy = isDesc ? ordering.slice(1) : ordering;
  return {
    orderBy,
    order: isDesc ? "desc" : "asc",
  };
}

export function sortStateToOrdering(
  orderBy: string,
  order: SortDirection,
): string {
  return toOrderingValue(orderBy, order);
}

export function SortableTableHead<TField extends string>({
  columns,
  orderBy,
  order,
  onSort,
}: SortableTableHeadProps<TField>) {
  return (
    <TableHead>
      <TableRow>
        {columns.map((column) => (
          <TableCell
            key={column.id}
            align={column.align ?? "left"}
            sx={{ width: column.width }}
          >
            {column.sortable ? (
              <TableSortLabel
                active={orderBy === column.id}
                direction={orderBy === column.id ? order : "asc"}
                onClick={() => onSort(column.id)}
              >
                {column.label}
              </TableSortLabel>
            ) : (
              column.label
            )}
          </TableCell>
        ))}
      </TableRow>
    </TableHead>
  );
}
