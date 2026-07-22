import FileDownloadOutlinedIcon from "@mui/icons-material/FileDownloadOutlined";
import Box from "@mui/material/Box";
import Button from "@mui/material/Button";
import FormControl from "@mui/material/FormControl";
import InputLabel from "@mui/material/InputLabel";
import MenuItem from "@mui/material/MenuItem";
import Select from "@mui/material/Select";
import Stack from "@mui/material/Stack";
import TextField from "@mui/material/TextField";
import { useEffect, useState } from "react";

import { ContentCard } from "@/components/common/ContentCard";
import {
  TICKET_FILTER_PRIORITIES,
  TICKET_SEARCH_DEBOUNCE_MS,
  TICKET_STATUSES,
} from "@/constants/tickets";
import { useDebouncedValue } from "@/hooks/useDebouncedValue";
import type { TicketListParams } from "@/types/ticket";
import type { UserSummary } from "@/types/user";
import { formatUserName } from "@/utils/format";

type TicketFiltersProps = {
  filters: Pick<
    TicketListParams,
    "title" | "description" | "status" | "priority" | "assignedUser"
  >;
  hasActiveFilters: boolean;
  users: UserSummary[];
  usersLoading: boolean;
  exporting: boolean;
  onFiltersChange: (
    updates: Partial<
      Pick<
        TicketListParams,
        "title" | "description" | "status" | "priority" | "assignedUser"
      >
    >,
  ) => void;
  onClearFilters: () => void;
  onExport: () => void;
};

export function TicketFilters({
  filters,
  hasActiveFilters,
  users,
  usersLoading,
  exporting,
  onFiltersChange,
  onClearFilters,
  onExport,
}: TicketFiltersProps) {
  const [titleInput, setTitleInput] = useState(filters.title ?? "");
  const [descriptionInput, setDescriptionInput] = useState(filters.description ?? "");
  const debouncedTitle = useDebouncedValue(titleInput, TICKET_SEARCH_DEBOUNCE_MS);
  const debouncedDescription = useDebouncedValue(
    descriptionInput,
    TICKET_SEARCH_DEBOUNCE_MS,
  );

  useEffect(() => {
    setTitleInput(filters.title ?? "");
  }, [filters.title]);

  useEffect(() => {
    setDescriptionInput(filters.description ?? "");
  }, [filters.description]);

  useEffect(() => {
    if (debouncedTitle !== (filters.title ?? "")) {
      onFiltersChange({ title: debouncedTitle || undefined });
    }
  }, [debouncedTitle, filters.title, onFiltersChange]);

  useEffect(() => {
    if (debouncedDescription !== (filters.description ?? "")) {
      onFiltersChange({ description: debouncedDescription || undefined });
    }
  }, [debouncedDescription, filters.description, onFiltersChange]);

  return (
    <ContentCard sx={{ p: { xs: 2, md: 2.5 }, mb: 3 }}>
      <Stack spacing={2}>
        <Box
          sx={{
            display: "grid",
            gap: 2,
            gridTemplateColumns: {
              xs: "1fr",
              md: "repeat(2, minmax(0, 1fr))",
              lg: "repeat(3, minmax(0, 1fr))",
            },
          }}
        >
          <TextField
            label="Search by title"
            placeholder="Search by title..."
            value={titleInput}
            onChange={(event) => setTitleInput(event.target.value)}
            fullWidth
            size="small"
          />

          <TextField
            label="Search by description"
            placeholder="Search by description..."
            value={descriptionInput}
            onChange={(event) => setDescriptionInput(event.target.value)}
            fullWidth
            size="small"
          />

          <FormControl fullWidth size="small">
            <InputLabel id="ticket-status-filter-label">Status</InputLabel>
            <Select
              labelId="ticket-status-filter-label"
              label="Status"
              value={filters.status ?? ""}
              onChange={(event) =>
                onFiltersChange({
                  status: event.target.value
                    ? (event.target.value as TicketListParams["status"])
                    : undefined,
                })
              }
            >
              <MenuItem value="">All statuses</MenuItem>
              {TICKET_STATUSES.map((status) => (
                <MenuItem key={status.value} value={status.value}>
                  {status.label}
                </MenuItem>
              ))}
            </Select>
          </FormControl>

          <FormControl fullWidth size="small">
            <InputLabel id="ticket-priority-filter-label">Priority</InputLabel>
            <Select
              labelId="ticket-priority-filter-label"
              label="Priority"
              value={filters.priority ?? ""}
              onChange={(event) =>
                onFiltersChange({
                  priority: event.target.value
                    ? (event.target.value as TicketListParams["priority"])
                    : undefined,
                })
              }
            >
              <MenuItem value="">All priorities</MenuItem>
              {TICKET_FILTER_PRIORITIES.map((priority) => (
                <MenuItem key={priority.value} value={priority.value}>
                  {priority.label}
                </MenuItem>
              ))}
            </Select>
          </FormControl>

          <FormControl fullWidth size="small" disabled={usersLoading}>
            <InputLabel id="ticket-assignee-filter-label">Assignee</InputLabel>
            <Select
              labelId="ticket-assignee-filter-label"
              label="Assignee"
              value={filters.assignedUser ?? ""}
              onChange={(event) =>
                onFiltersChange({
                  assignedUser: event.target.value || undefined,
                })
              }
            >
              <MenuItem value="">All assignees</MenuItem>
              {users.map((user) => (
                <MenuItem key={user.id} value={user.id}>
                  {formatUserName(user)}
                </MenuItem>
              ))}
            </Select>
          </FormControl>
        </Box>

        <Stack
          direction={{ xs: "column", sm: "row" }}
          spacing={1.5}
          sx={{ justifyContent: "flex-end" }}
        >
          <Button
            variant="outlined"
            onClick={onClearFilters}
            disabled={!hasActiveFilters}
          >
            Clear filters
          </Button>
          <Button
            variant="outlined"
            startIcon={<FileDownloadOutlinedIcon />}
            onClick={onExport}
            disabled={exporting}
          >
            {exporting ? "Exporting..." : "Export CSV"}
          </Button>
        </Stack>
      </Stack>
    </ContentCard>
  );
}
