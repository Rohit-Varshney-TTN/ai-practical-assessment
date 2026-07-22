import Alert from "@mui/material/Alert";
import TablePagination from "@mui/material/TablePagination";
import Button from "@mui/material/Button";
import { useCallback, useMemo, useState, type ChangeEvent } from "react";
import { Link as RouterLink, useSearchParams } from "react-router-dom";

import { PageHeader } from "@/components/common/PageHeader";
import { TicketFilters } from "@/components/tickets/TicketFilters";
import { TicketListErrorState } from "@/components/tickets/TicketListErrorState";
import { TicketTable } from "@/components/tickets/TicketTable";
import {
  orderingToSortState,
  sortStateToOrdering,
  type SortDirection,
} from "@/components/tables";
import { useDocumentTitle } from "@/hooks/useDocumentTitle";
import { useTickets } from "@/hooks/useTickets";
import { useUsers } from "@/hooks/useUsers";
import { paths } from "@/routes/paths";
import { exportTicketsCsv } from "@/services/tickets";
import type { TicketListParams, TicketOrderingField } from "@/types/ticket";
import { ApiError } from "@/utils/apiError";
import {
  clearTicketFilterParams,
  hasActiveTicketFilters,
  parseTicketListParams,
  ticketFiltersToQueryUpdates,
  triggerBrowserDownload,
} from "@/utils/ticketListParams";

export function TicketListPage() {
  useDocumentTitle("Tickets");
  const [searchParams, setSearchParams] = useSearchParams();
  const [exporting, setExporting] = useState(false);
  const [exportMessage, setExportMessage] = useState<{
    severity: "success" | "error";
    text: string;
  } | null>(null);

  const listParams = useMemo(
    () => parseTicketListParams(searchParams),
    [searchParams],
  );

  const { orderBy, order } = useMemo(
    () => orderingToSortState(listParams.ordering ?? "-created_at"),
    [listParams.ordering],
  );

  const { data, loading, error, reload } = useTickets(listParams);
  const { data: users, loading: usersLoading } = useUsers();

  const hasActiveFilters = hasActiveTicketFilters(listParams);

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

  const handleFiltersChange = useCallback(
    (
      updates: Partial<
        Pick<
          TicketListParams,
          "title" | "description" | "status" | "priority" | "assignedUser"
        >
      >,
    ) => {
      const nextFilters = {
        title: updates.title !== undefined ? updates.title : listParams.title,
        description:
          updates.description !== undefined ? updates.description : listParams.description,
        status: updates.status !== undefined ? updates.status : listParams.status,
        priority: updates.priority !== undefined ? updates.priority : listParams.priority,
        assignedUser:
          updates.assignedUser !== undefined
            ? updates.assignedUser
            : listParams.assignedUser,
      };

      updateParams({
        ...ticketFiltersToQueryUpdates(nextFilters),
        page: "1",
      });
    },
    [listParams, updateParams],
  );

  const handleClearFilters = useCallback(() => {
    updateParams({
      ...clearTicketFilterParams(),
      page: "1",
    });
  }, [updateParams]);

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

  const handleExport = async () => {
    setExporting(true);
    setExportMessage(null);

    try {
      const { blob, filename } = await exportTicketsCsv(listParams);
      triggerBrowserDownload(blob, filename);

      const csvText = await blob.text();
      const dataRowCount = Math.max(csvText.trim().split("\n").length - 1, 0);

      setExportMessage({
        severity: "success",
        text:
          dataRowCount > 0
            ? "Export complete."
            : "Export complete. No tickets matched the current filters.",
      });
    } catch (error) {
      const apiError =
        error instanceof ApiError
          ? error
          : new ApiError("Unable to export tickets.", {
              code: "UNKNOWN_ERROR",
              status: 0,
            });

      setExportMessage({
        severity: "error",
        text:
          apiError.status === 429
            ? "Too many export requests. Try again later."
            : apiError.message,
      });
    } finally {
      setExporting(false);
    }
  };

  const emptyDescription = hasActiveFilters
    ? "No tickets match your search or filters."
    : "There are no tickets to display yet.";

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

      <TicketFilters
        filters={{
          title: listParams.title,
          description: listParams.description,
          status: listParams.status,
          priority: listParams.priority,
          assignedUser: listParams.assignedUser,
        }}
        hasActiveFilters={hasActiveFilters}
        users={users}
        usersLoading={usersLoading}
        exporting={exporting}
        onFiltersChange={handleFiltersChange}
        onClearFilters={handleClearFilters}
        onExport={() => {
          void handleExport();
        }}
      />

      {exportMessage ? (
        <Alert
          severity={exportMessage.severity}
          onClose={() => setExportMessage(null)}
          sx={{ mb: 2 }}
        >
          {exportMessage.text}
        </Alert>
      ) : null}

      {error ? <TicketListErrorState error={error} onRetry={reload} /> : null}

      {!error ? (
        <>
          <TicketTable
            tickets={data?.results ?? []}
            loading={loading}
            orderBy={orderBy as TicketOrderingField}
            order={order}
            onSort={handleSort}
            emptyDescription={emptyDescription}
          />

          <TablePagination
            component="div"
            count={data?.count ?? 0}
            page={Math.max((listParams.page ?? 1) - 1, 0)}
            onPageChange={handlePageChange}
            rowsPerPage={listParams.pageSize ?? 25}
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
