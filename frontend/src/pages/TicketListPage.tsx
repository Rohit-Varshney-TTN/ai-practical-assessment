import TablePagination from "@mui/material/TablePagination";
import Button from "@mui/material/Button";
import { useCallback, useMemo, type ChangeEvent } from "react";
import { Link as RouterLink, useSearchParams } from "react-router-dom";

import { PageHeader } from "@/components/common/PageHeader";
import { TicketListErrorState } from "@/components/tickets/TicketListErrorState";
import { TicketTable } from "@/components/tickets/TicketTable";
import {
  orderingToSortState,
  sortStateToOrdering,
  type SortDirection,
} from "@/components/tables";
import { useDocumentTitle } from "@/hooks/useDocumentTitle";
import { useTickets } from "@/hooks/useTickets";
import { paths } from "@/routes/paths";
import type { TicketOrderingField } from "@/types/ticket";

const DEFAULT_ORDERING = "-created_at";
const DEFAULT_PAGE_SIZE = 25;

function parsePositiveInt(value: string | null, fallback: number): number {
  const parsed = Number.parseInt(value ?? "", 10);
  return Number.isFinite(parsed) && parsed > 0 ? parsed : fallback;
}

export function TicketListPage() {
  useDocumentTitle("Tickets");
  const [searchParams, setSearchParams] = useSearchParams();

  const page = parsePositiveInt(searchParams.get("page"), 1);
  const pageSize = parsePositiveInt(searchParams.get("page_size"), DEFAULT_PAGE_SIZE);
  const ordering = searchParams.get("ordering") ?? DEFAULT_ORDERING;

  const { orderBy, order } = useMemo(
    () => orderingToSortState(ordering),
    [ordering],
  );

  const { data, loading, error, reload } = useTickets({
    page,
    pageSize,
    ordering,
  });

  const updateParams = useCallback(
    (updates: Record<string, string | null>) => {
      const nextParams = new URLSearchParams(searchParams);

      for (const [key, value] of Object.entries(updates)) {
        if (value === null || value === "") {
          nextParams.delete(key);
        } else {
          nextParams.set(key, value);
        }
      }

      setSearchParams(nextParams);
    },
    [searchParams, setSearchParams],
  );

  const handleSort = (field: TicketOrderingField) => {
    const isSameField = orderBy === field;
    const nextOrder: SortDirection =
      isSameField && order === "asc" ? "desc" : "asc";

    updateParams({
      ordering: sortStateToOrdering(field, nextOrder),
      page: "1",
    });
  };

  const handlePageChange = (_event: unknown, nextPage: number) => {
    updateParams({ page: String(nextPage + 1) });
  };

  const handleRowsPerPageChange = (event: ChangeEvent<HTMLInputElement>) => {
    updateParams({
      page_size: event.target.value,
      page: "1",
    });
  };

  return (
    <>
      <PageHeader
        title="Tickets"
        subtitle="Browse and manage support requests."
        action={
          <Button component={RouterLink} to={paths.ticketCreate} variant="contained">
            New ticket
          </Button>
        }
      />

      {error ? <TicketListErrorState error={error} onRetry={reload} /> : null}

      {!error ? (
        <>
          <TicketTable
            tickets={data?.results ?? []}
            loading={loading}
            orderBy={orderBy as TicketOrderingField}
            order={order}
            onSort={handleSort}
          />

          <TablePagination
            component="div"
            count={data?.count ?? 0}
            page={Math.max(page - 1, 0)}
            onPageChange={handlePageChange}
            rowsPerPage={pageSize}
            onRowsPerPageChange={handleRowsPerPageChange}
            rowsPerPageOptions={[10, 25, 50]}
            disabled={loading && !data}
            sx={{ mt: 1 }}
          />
        </>
      ) : null}
    </>
  );
}

export default TicketListPage;
